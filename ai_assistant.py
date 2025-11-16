"""
Retail AI Assistant - Natural Language to SQL
Powered by GPT-4o-mini for intelligent query generation
Uses OpenAI API v1.0.0+
"""

import sqlite3
import pandas as pd
from datetime import datetime
import os
import json


class RetailAIAssistant:
    def __init__(self, db_path='retail_analytics.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.query_history = []

        # Get schema information
        self.schema_info = self._get_schema_info()

    def _get_schema_info(self):
        """Extract database schema for context"""
        cursor = self.conn.cursor()

        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        schema = {}
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            schema[table_name] = [
                {'name': col[1], 'type': col[2], 'notnull': col[3], 'pk': col[5]}
                for col in columns
            ]

        return schema

    def _get_schema_description(self):
        """Generate human-readable schema description"""
        schema_desc = "# Database Schema:\n\n"

        important_tables = {
            'stores': 'Store locations and details',
            'products': 'Product catalog with pricing and inventory parameters',
            'vendors': 'Supplier information',
            'vendor_performance': 'Vendor metrics (on-time delivery, quality, fill rate)',
            'customers': 'Customer master data with RFM segmentation',
            'transactions': 'Point of sale transactions',
            'transaction_items': 'Line items for each transaction',
            'inventory': 'Current inventory levels by product and store',
            'stockout_events': 'Stockout incidents with lost revenue',
            'overstock_events': 'Overstock situations with carrying costs',
            'loyalty_cards': 'Customer loyalty program data',
            'promotions': 'Active and past promotions'
        }

        for table_name, description in important_tables.items():
            if table_name in self.schema_info:
                schema_desc += f"\n## {table_name}\n"
                schema_desc += f"**Description**: {description}\n"
                schema_desc += "**Columns**:\n"

                for col in self.schema_info[table_name]:
                    pk_marker = " (PRIMARY KEY)" if col['pk'] else ""
                    schema_desc += f"  - {col['name']} ({col['type']}){pk_marker}\n"

        return schema_desc

    def speech_to_text(self, audio_file):
        """Convert speech to text using OpenAI Whisper"""
        try:
            from openai import OpenAI
            api_key = os.getenv('OPENAI_API_KEY')

            if not api_key:
                return "Error: OpenAI API key required for voice input"

            client = OpenAI(api_key=api_key)

            # Whisper API expects the file to have a name
            # audio_file from st.audio_input is a BytesIO-like object
            audio_file.name = "recording.wav"

            # Call Whisper API
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"  # Can be removed to auto-detect
            )

            return transcript.text

        except Exception as e:
            print(f"Speech-to-text error: {e}")
            return f"Error: {str(e)}"

    def process_query(self, natural_language_query):
        """Process natural language query and return results"""
        try:
            # Check if OpenAI API is available
            try:
                from openai import OpenAI
                api_key = os.getenv('OPENAI_API_KEY')

                if not api_key:
                    # Fallback to rule-based system
                    return self._rule_based_query(natural_language_query)

                # Use GPT-4o-mini for SQL generation
                sql_query = self._generate_sql_with_gpt(natural_language_query, api_key)

            except ImportError:
                # Fallback to rule-based system if OpenAI not installed
                return self._rule_based_query(natural_language_query)
            except Exception as openai_error:
                # If OpenAI fails, fallback to rule-based system
                print(f"OpenAI API error: {openai_error}")
                return self._rule_based_query(natural_language_query)

            # Execute the generated SQL
            result_df = pd.read_sql(sql_query, self.conn)

            # Generate insights
            insights = self._generate_insights(result_df, natural_language_query)

            # Log query
            self.query_history.append({
                'query': natural_language_query,
                'sql': sql_query,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'success': True
            })

            return {
                'success': True,
                'sql': sql_query,
                'data': result_df,
                'insights': insights
            }

        except Exception as e:
            self.query_history.append({
                'query': natural_language_query,
                'sql': None,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'success': False,
                'error': str(e)
            })

            return {
                'success': False,
                'error': str(e),
                'sql': None,
                'data': None
            }

    def _generate_sql_with_gpt(self, nl_query, api_key):
        """Generate SQL using GPT-4o-mini with new OpenAI API"""
        from openai import OpenAI

        # Initialize OpenAI client with new API
        client = OpenAI(api_key=api_key)

        schema_context = self._get_schema_description()

        system_prompt = f"""You are a SQL expert for a retail analytics database. 

{schema_context}

Generate ONLY the SQL query without any explanation or markdown formatting.
The SQL should be valid SQLite syntax.
Always use proper JOINs when accessing multiple tables.
Use meaningful aliases and format the SQL for readability.
For date comparisons, use date() function or string comparison in YYYY-MM-DD format.
Limit results to 100 rows unless specifically asked for more.
"""

        user_prompt = f"Generate SQL for: {nl_query}"

        # Use new API syntax
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using GPT-4o-mini
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )

        sql = response.choices[0].message.content.strip()

        # Clean up the SQL (remove markdown code blocks if present)
        sql = sql.replace('```sql', '').replace('```', '').strip()

        return sql

    def _rule_based_query(self, nl_query):
        """Fallback rule-based query system"""
        query_lower = nl_query.lower()

        # Pattern matching for common queries
        if 'total sales' in query_lower or 'sales revenue' in query_lower:
            days = self._extract_days(query_lower)
            sql = f"""
            SELECT 
                SUM(total_amount) as total_sales,
                COUNT(*) as transaction_count,
                AVG(total_amount) as average_basket_value
            FROM transactions
            WHERE transaction_date >= date('now', '-{days} days')
            """

        elif 'top products' in query_lower or 'best selling' in query_lower:
            limit = self._extract_limit(query_lower)
            sql = f"""
            SELECT 
                p.product_name,
                p.category,
                SUM(ti.quantity) as total_quantity,
                SUM(ti.line_total) as total_revenue,
                COUNT(DISTINCT ti.transaction_id) as transaction_count
            FROM transaction_items ti
            JOIN products p ON ti.product_id = p.product_id
            GROUP BY p.product_id, p.product_name, p.category
            ORDER BY total_revenue DESC
            LIMIT {limit}
            """

        elif 'stockout' in query_lower or 'out of stock' in query_lower:
            sql = """
            SELECT 
                s.store_name,
                p.product_name,
                p.category,
                se.stockout_date,
                se.stockout_duration_days,
                se.estimated_lost_revenue,
                se.root_cause,
                se.status
            FROM stockout_events se
            JOIN stores s ON se.store_id = s.store_id
            JOIN products p ON se.product_id = p.product_id
            WHERE se.status = 'Active'
            ORDER BY se.estimated_lost_revenue DESC
            LIMIT 50
            """

        elif 'vendor performance' in query_lower or 'supplier performance' in query_lower:
            sql = """
            SELECT 
                v.vendor_name,
                v.vendor_type,
                vp.on_time_delivery_rate,
                vp.quality_defect_rate,
                vp.fill_rate,
                vp.performance_score,
                vp.status
            FROM vendors v
            JOIN vendor_performance vp ON v.vendor_id = vp.vendor_id
            WHERE vp.measurement_date = (SELECT MAX(measurement_date) FROM vendor_performance WHERE vendor_id = v.vendor_id)
            ORDER BY vp.performance_score DESC
            """

        elif 'top customers' in query_lower or 'best customers' in query_lower:
            limit = self._extract_limit(query_lower)
            sql = f"""
            SELECT 
                customer_code,
                first_name || ' ' || last_name as customer_name,
                customer_segment,
                total_purchases,
                total_spend,
                average_basket_value,
                lifetime_value
            FROM customers
            ORDER BY total_spend DESC
            LIMIT {limit}
            """

        elif 'sales by category' in query_lower or 'category sales' in query_lower:
            days = self._extract_days(query_lower)
            sql = f"""
            SELECT 
                p.category,
                COUNT(DISTINCT ti.transaction_id) as transaction_count,
                SUM(ti.quantity) as total_quantity,
                SUM(ti.line_total) as total_sales,
                AVG(ti.line_total) as avg_line_value
            FROM transaction_items ti
            JOIN transactions t ON ti.transaction_id = t.transaction_id
            JOIN products p ON ti.product_id = p.product_id
            WHERE t.transaction_date >= date('now', '-{days} days')
            GROUP BY p.category
            ORDER BY total_sales DESC
            """

        elif 'inventory' in query_lower and 'below reorder' in query_lower:
            sql = """
            SELECT 
                p.product_name,
                p.category,
                p.sku,
                i.quantity_available,
                p.reorder_point,
                (p.reorder_point - i.quantity_available) as shortage,
                s.store_name
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN stores s ON i.store_id = s.store_id
            WHERE i.quantity_available < p.reorder_point
            ORDER BY shortage DESC
            LIMIT 50
            """

        elif 'average basket' in query_lower or 'basket value' in query_lower:
            sql = """
            SELECT 
                s.store_name,
                s.store_type,
                COUNT(t.transaction_id) as transaction_count,
                AVG(t.total_amount) as avg_basket_value,
                SUM(t.total_amount) as total_sales
            FROM transactions t
            JOIN stores s ON t.store_id = s.store_id
            GROUP BY s.store_id, s.store_name, s.store_type
            ORDER BY avg_basket_value DESC
            """

        elif 'customer segment' in query_lower or 'segment' in query_lower:
            sql = """
            SELECT 
                customer_segment,
                COUNT(*) as customer_count,
                AVG(total_spend) as avg_lifetime_spend,
                AVG(total_purchases) as avg_purchases,
                AVG(average_basket_value) as avg_basket_value,
                SUM(total_spend) as total_revenue
            FROM customers
            GROUP BY customer_segment
            ORDER BY total_revenue DESC
            """

        else:
            # Generic sales query
            sql = """
            SELECT 
                DATE(transaction_date) as date,
                COUNT(*) as transactions,
                SUM(total_amount) as daily_sales,
                AVG(total_amount) as avg_basket
            FROM transactions
            WHERE transaction_date >= date('now', '-30 days')
            GROUP BY DATE(transaction_date)
            ORDER BY date DESC
            LIMIT 50
            """

        # Execute query
        result_df = pd.read_sql(sql, self.conn)
        insights = self._generate_insights(result_df, nl_query)

        self.query_history.append({
            'query': nl_query,
            'sql': sql,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'success': True
        })

        return {
            'success': True,
            'sql': sql,
            'data': result_df,
            'insights': insights
        }

    def _extract_days(self, query):
        """Extract number of days from query"""
        if '7 days' in query or 'week' in query or 'last week' in query:
            return 7
        elif '30 days' in query or 'month' in query or 'last month' in query:
            return 30
        elif '90 days' in query or 'quarter' in query:
            return 90
        elif '365 days' in query or 'year' in query:
            return 365
        return 30  # Default

    def _extract_limit(self, query):
        """Extract limit from query"""
        import re
        match = re.search(r'top\s+(\d+)', query)
        if match:
            return int(match.group(1))

        match = re.search(r'(\d+)\s+products', query)
        if match:
            return int(match.group(1))

        return 10  # Default

    def _generate_insights(self, df, original_query):
        """Generate insights from query results"""
        if df is None or df.empty:
            return "No data found for the query."

        insights = []

        # General statistics
        insights.append(f"Query returned {len(df)} rows")

        # Check for numeric columns
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns

        if len(numeric_cols) > 0:
            for col in numeric_cols[:3]:  # First 3 numeric columns
                if 'sales' in col.lower() or 'revenue' in col.lower() or 'amount' in col.lower():
                    total = df[col].sum()
                    avg = df[col].mean()
                    insights.append(f"Total {col}: ₹{total:,.0f}")
                    insights.append(f"Average {col}: ₹{avg:,.0f}")
                elif 'count' in col.lower() or 'quantity' in col.lower():
                    total = df[col].sum()
                    insights.append(f"Total {col}: {total:,.0f}")

        # Top performers
        if len(df) > 0:
            first_col = df.columns[0]
            if len(df) <= 10:
                insights.append(f"Showing all {len(df)} results")
            else:
                insights.append(f"Showing top results from {len(df)} total records")

        return " | ".join(insights)

    def get_query_suggestions(self):
        """Get suggested queries based on database content"""
        suggestions = [
            "What are total sales for the last 30 days?",
            "Show me top 10 products by revenue",
            "Which stores have active stockouts?",
            "List customers with lifetime value above 50000",
            "What is the average basket value by store?",
            "Show vendor performance with Red status",
            "Which products are below reorder point?",
            "What are sales by category this month?",
            "Show customer distribution by segment",
            "What are the top 5 best-selling categories?"
        ]
        return suggestions

    def generate_business_insights(self, df, original_query):
        """Generate AI-powered business insights using GPT-4o-mini"""
        if df is None or df.empty:
            return [{'category': '⚠️ No Data', 'points': ['No data available for analysis']}]

        # Try to use GPT-4o-mini for intelligent insights
        try:
            from openai import OpenAI
            api_key = os.getenv('OPENAI_API_KEY')

            if not api_key:
                # Fallback to basic insights
                return self._basic_insights(df, original_query)

            client = OpenAI(api_key=api_key)

            # Prepare data summary for GPT
            data_summary = self._prepare_data_summary(df)

            # Domain-specific prompt
            system_prompt = """You are a retail and supply chain business analyst with deep expertise in:
- Inventory optimization and demand forecasting
- Vendor relationship management and procurement
- Sales analytics and revenue optimization
- Customer segmentation and loyalty programs
- Supply chain efficiency and logistics
- Retail operations and store performance

Analyze the data provided and give actionable business recommendations."""

            user_prompt = f"""
Query: {original_query}

Data Results:
{data_summary}

Based on this retail/supply chain data, provide business insights in EXACTLY this format:

📊 Key Findings
• [Finding 1]
• [Finding 2]
• [Finding 3]

📈 Performance Analysis
• [Analysis point 1]
• [Analysis point 2]
• [Analysis point 3]

💼 Recommendations
• [Actionable recommendation 1]
• [Actionable recommendation 2]
• [Actionable recommendation 3]
• [Actionable recommendation 4]

⚡ Risks & Opportunities
• [Risk or opportunity 1]
• [Risk or opportunity 2]
• [Risk or opportunity 3]

Provide specific, actionable insights based on the actual data. Focus on:
- What the data reveals about business performance
- Concrete actions to improve operations
- Revenue optimization opportunities
- Risk mitigation strategies
- Growth potential areas

Keep insights concise, practical, and directly related to the data shown.
"""

            # Call GPT-4o-mini
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=800
            )

            insights_text = response.choices[0].message.content.strip()

            # Parse the response into structured format
            insights = self._parse_insights(insights_text)

            return insights

        except Exception as e:
            print(f"GPT insights error: {e}")
            # Fallback to basic insights
            return self._basic_insights(df, original_query)

    def _prepare_data_summary(self, df):
        """Prepare concise data summary for GPT"""
        summary = f"Dataset: {len(df)} rows\n\n"

        # Column info
        summary += "Columns:\n"
        for col in df.columns:
            dtype = df[col].dtype
            if dtype in ['int64', 'float64']:
                summary += f"- {col}: {df[col].sum():,.0f} total, {df[col].mean():,.0f} avg\n"
            else:
                unique_count = df[col].nunique()
                summary += f"- {col}: {unique_count} unique values\n"

        summary += "\nTop 5 rows:\n"
        summary += df.head(5).to_string(index=False)

        if len(df) > 5:
            summary += f"\n\n... and {len(df) - 5} more rows"

        # Add key statistics
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        if len(numeric_cols) > 0:
            summary += "\n\nKey Statistics:\n"
            for col in numeric_cols[:3]:
                summary += f"- {col}: min={df[col].min():,.0f}, max={df[col].max():,.0f}, median={df[col].median():,.0f}\n"

        return summary

    def _parse_insights(self, text):
        """Parse GPT response into structured insights"""
        insights = []

        # Split by sections
        sections = {
            '📊 Key Findings': [],
            '📈 Performance Analysis': [],
            '💼 Recommendations': [],
            '⚡ Risks & Opportunities': []
        }

        current_section = None

        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue

            # Check if this is a section header
            for section_name in sections.keys():
                if section_name in line:
                    current_section = section_name
                    break

            # If it's a bullet point, add to current section
            if line.startswith('•') and current_section:
                point = line[1:].strip()
                sections[current_section].append(point)

        # Convert to list format
        for section_name, points in sections.items():
            if points:
                insights.append({
                    'category': section_name,
                    'points': points
                })

        # If parsing failed, return raw text
        if not insights:
            insights.append({
                'category': '💡 AI Analysis',
                'points': [text]
            })

        return insights

    def _basic_insights(self, df, original_query):
        """Fallback basic insights when GPT not available"""
        insights = []

        # Basic statistics
        key_stats = {'category': '📊 Key Statistics', 'points': []}
        key_stats['points'].append(f"Total records analyzed: {len(df):,}")

        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        if len(numeric_cols) > 0:
            for col in numeric_cols[:2]:
                total = df[col].sum()
                key_stats['points'].append(f"Total {col.replace('_', ' ')}: {total:,.0f}")

        insights.append(key_stats)

        # Generic recommendations
        recommendations = {
            'category': '💼 Recommendations',
            'points': [
                "Use AI Assistant with API key for detailed insights",
                "Analyze trends over time for better forecasting",
                "Compare performance across different dimensions",
                "Set up alerts for critical metrics"
            ]
        }
        insights.append(recommendations)

        return insights

    def auto_visualize(self, df, query):
        """Automatically create visualization based on data structure"""
        import plotly.express as px
        import plotly.graph_objects as go

        if df is None or df.empty:
            return {
                'can_visualize': False,
                'reason': 'Not enough data for visualization',
                'figure': None,
                'chart_type': None
            }

        if len(df) < 2:
            return {
                'can_visualize': False,
                'reason': 'Not enough data for visualization (need at least 2 rows)',
                'figure': None,
                'chart_type': None
            }

        # Analyze data structure
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        date_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]

        query_lower = query.lower()

        try:
            # Time series detection
            if date_cols and numeric_cols:
                date_col = date_cols[0]
                value_col = numeric_cols[0]

                fig = px.line(df, x=date_col, y=value_col,
                            title=f'{value_col.replace("_", " ").title()} Over Time',
                            markers=True)
                fig.update_traces(line_color='#667eea', line_width=3)

                return {
                    'can_visualize': True,
                    'figure': fig,
                    'chart_type': 'Line Chart',
                    'reason': 'Time series data detected'
                }

            # Trend/comparison with categories
            elif categorical_cols and numeric_cols and len(df) >= 3:
                cat_col = categorical_cols[0]
                value_col = numeric_cols[0]

                # Check if percentage or part of whole
                if 'percent' in value_col.lower() or 'rate' in value_col.lower() or df[value_col].sum() <= 100:
                    fig = px.pie(df, names=cat_col, values=value_col,
                                title=f'{value_col.replace("_", " ").title()} by {cat_col.replace("_", " ").title()}')

                    return {
                        'can_visualize': True,
                        'figure': fig,
                        'chart_type': 'Pie Chart',
                        'reason': 'Distribution data detected'
                    }

                # Regular comparison
                else:
                    # Sort for better visualization
                    df_sorted = df.nlargest(min(20, len(df)), value_col)

                    fig = px.bar(df_sorted, x=cat_col, y=value_col,
                                title=f'{value_col.replace("_", " ").title()} by {cat_col.replace("_", " ").title()}',
                                color=value_col,
                                color_continuous_scale='Blues')
                    fig.update_layout(xaxis_tickangle=-45)

                    return {
                        'can_visualize': True,
                        'figure': fig,
                        'chart_type': 'Bar Chart',
                        'reason': 'Comparison data detected'
                    }

            # Multiple numeric columns - show first 2
            elif len(numeric_cols) >= 2 and len(categorical_cols) >= 1:
                cat_col = categorical_cols[0]
                val1 = numeric_cols[0]
                val2 = numeric_cols[1]

                fig = go.Figure()
                fig.add_trace(go.Bar(name=val1.replace('_', ' ').title(),
                                    x=df[cat_col], y=df[val1], marker_color='#667eea'))
                fig.add_trace(go.Bar(name=val2.replace('_', ' ').title(),
                                    x=df[cat_col], y=df[val2], marker_color='#f093fb'))

                fig.update_layout(
                    title='Comparison Analysis',
                    barmode='group',
                    xaxis_tickangle=-45
                )

                return {
                    'can_visualize': True,
                    'figure': fig,
                    'chart_type': 'Grouped Bar Chart',
                    'reason': 'Multiple metrics detected'
                }

            # Fallback: simple bar of first categorical vs first numeric
            elif categorical_cols and numeric_cols:
                cat_col = categorical_cols[0]
                value_col = numeric_cols[0]

                df_top = df.nlargest(min(15, len(df)), value_col)

                fig = px.bar(df_top, x=cat_col, y=value_col,
                            title=f'{value_col.replace("_", " ").title()}',
                            color=value_col,
                            color_continuous_scale='Viridis')

                return {
                    'can_visualize': True,
                    'figure': fig,
                    'chart_type': 'Bar Chart',
                    'reason': 'Basic visualization'
                }

            else:
                return {
                    'can_visualize': False,
                    'reason': 'Data structure not suitable for visualization',
                    'figure': None,
                    'chart_type': None
                }

        except Exception as e:
            return {
                'can_visualize': False,
                'reason': f'Visualization error: {str(e)}',
                'figure': None,
                'chart_type': None
            }


# Test function
if __name__ == "__main__":
    assistant = RetailAIAssistant()

    test_queries = [
        "What are total sales last month?",
        "Show me top 5 products",
        "Which items are out of stock?"
    ]

    for query in test_queries:
        print(f"\n{'=' * 60}")
        print(f"Query: {query}")
        print('=' * 60)

        result = assistant.process_query(query)

        if result['success']:
            print(f"\nGenerated SQL:\n{result['sql']}")
            print(f"\nResults:\n{result['data']}")
            print(f"\nInsights: {result['insights']}")
        else:
            print(f"\nError: {result['error']}")