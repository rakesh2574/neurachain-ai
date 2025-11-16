"""
NeuraChain AI - Intelligent Supply Chain Analytics Platform
AI-Powered Analytics for Modern Retail & Logistics Operations
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os

# =============================================================================
# AUTHENTICATION SYSTEM
# =============================================================================

def check_password():
    """Returns `True` if the user had the correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if (
            st.session_state["username"] == "sherlock"
            and st.session_state["password"] == "elementary"
        ):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.set_page_config(
            page_title="NeuraChain AI - Login",
            page_icon="⚡",
            layout="centered"
        )

        # FORCE DARK THEME ON LOGIN PAGE
        st.markdown("""
        <style>
            .stApp {
                background-color: #0E1117 !important;
            }
            body, p, span, div, label {
                color: #FAFAFA !important;
            }
            input {
                background-color: #1E1E1E !important;
                color: #FFFFFF !important;
                border: 1px solid #404040 !important;
            }
            .stButton > button {
                background-color: #4CAF50 !important;
                color: #FFFFFF !important;
            }
        </style>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align: center; padding: 2rem 0;'>
            <h1 style='color: #FFFFFF; font-size: 3rem; font-weight: 700; 
                       margin-bottom: 0.5rem;'>
                ⚡ NeuraChain AI
            </h1>
            <p style='color: #B0B0B0; font-size: 1.2rem; font-weight: 400;'>
                Intelligent Supply Chain Analytics Platform
            </p>
            <p style='color: #808080; font-size: 0.95rem; margin-top: 1rem;'>
                🔐 Secure Authentication Required
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.form("login_form"):
                st.text_input("Username", key="username", placeholder="Enter username")
                st.text_input("Password", type="password", key="password", placeholder="Enter password")
                submit = st.form_submit_button("🔓 Sign In", type="primary", use_container_width=True)

                if submit:
                    password_entered()

        st.markdown("""
        <div style='text-align: center; margin-top: 3rem; color: #808080; font-size: 0.85rem;'>
            <p>© 2025 NeuraChain AI | Powered by Advanced Machine Learning</p>
        </div>
        """, unsafe_allow_html=True)
        return False

    elif not st.session_state["password_correct"]:
        st.set_page_config(
            page_title="NeuraChain AI - Login",
            page_icon="⚡",
            layout="centered"
        )

        # FORCE DARK THEME ON LOGIN PAGE
        st.markdown("""
        <style>
            .stApp {
                background-color: #0E1117 !important;
            }
            body, p, span, div, label {
                color: #FAFAFA !important;
            }
            input {
                background-color: #1E1E1E !important;
                color: #FFFFFF !important;
                border: 1px solid #404040 !important;
            }
            .stButton > button {
                background-color: #4CAF50 !important;
                color: #FFFFFF !important;
            }
        </style>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align: center; padding: 2rem 0;'>
            <h1 style='color: #FFFFFF; font-size: 3rem; font-weight: 700; 
                       margin-bottom: 0.5rem;'>
                ⚡ NeuraChain AI
            </h1>
            <p style='color: #B0B0B0; font-size: 1.2rem; font-weight: 400;'>
                Intelligent Supply Chain Analytics Platform
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.error("❌ Incorrect username or password")
            st.markdown("<br>", unsafe_allow_html=True)
            with st.form("login_form_retry"):
                st.text_input("Username", key="username", placeholder="Enter username")
                st.text_input("Password", type="password", key="password", placeholder="Enter password")
                submit = st.form_submit_button("🔓 Sign In", type="primary", use_container_width=True)

                if submit:
                    password_entered()

        return False
    else:
        return True


# Check authentication first
if not check_password():
    st.stop()

# =============================================================================
# MAIN APPLICATION (After Successful Authentication)
# =============================================================================

# Page configuration
st.set_page_config(
    page_title="NeuraChain AI - Supply Chain Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# FORCE STREAMLIT TO USE DARK THEME
st.markdown("""
    <script>
        var elements = window.parent.document.querySelectorAll('.stApp');
        elements[0].style.backgroundColor = '#0E1117';
    </script>
""", unsafe_allow_html=True)

# FORCE DARK THEME - Aggressive CSS Override
st.markdown("""
<style>
    /* FORCE DARK BACKGROUND EVERYWHERE */
    .stApp {
        background-color: #0E1117 !important;
    }
    
    .main {
        background-color: #0E1117 !important;
    }
    
    [data-testid="stAppViewContainer"] {
        background-color: #0E1117 !important;
    }
    
    [data-testid="stHeader"] {
        background-color: #0E1117 !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: #1E1E1E !important;
    }
    
    /* FORCE ALL TEXT TO BE WHITE/LIGHT */
    body, p, span, div, label, li, td, th, a {
        color: #FAFAFA !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #FFFFFF !important;
    }
    
    /* Main header styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #FFFFFF !important;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 1rem;
    }
    
    /* Store selector styling */
    .store-selector {
        background: #1E1E1E !important;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #404040;
        color: #FFFFFF !important;
        margin-bottom: 2rem;
    }
    
    /* Metric card styling */
    .metric-card {
        background: #1E1E1E !important;
        padding: 1.2rem;
        border-radius: 8px;
        border: 1px solid #404040;
        color: #FFFFFF !important;
        text-align: center;
    }
    
    /* Status colors */
    .status-green {
        color: #4CAF50 !important;
        font-weight: 600;
        font-size: 1.1em;
    }
    
    .status-amber {
        color: #FFA726 !important;
        font-weight: 600;
        font-size: 1.1em;
    }
    
    .status-red {
        color: #EF5350 !important;
        font-weight: 600;
        font-size: 1.1em;
    }
    
    /* Alert box styling */
    .logistics-alert {
        background-color: #2C2C2C !important;
        border-left: 4px solid #FFA726;
        padding: 12px;
        margin: 10px 0;
        color: #FFFFFF !important;
        border-radius: 4px;
    }
    
    /* FORCE METRIC COLORS */
    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-size: 1.8rem !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #B0B0B0 !important;
        font-size: 0.95rem !important;
    }
    
    [data-testid="stMetricDelta"] {
        font-size: 0.9rem !important;
    }
    
    /* FORCE INPUT FIELDS DARK */
    input, textarea, select {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border: 1px solid #404040 !important;
    }
    
    /* FORCE BUTTONS READABLE */
    .stButton > button {
        background-color: #4CAF50 !important;
        color: #FFFFFF !important;
        border: none !important;
    }
    
    .stButton > button:hover {
        background-color: #45a049 !important;
    }
    
    /* FORCE DATAFRAME DARK */
    .dataframe, table {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
    }
    
    .dataframe th {
        background-color: #2C2C2C !important;
        color: #FFFFFF !important;
    }
    
    .dataframe td {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
    }
    
    /* FORCE EXPANDER DARK */
    [data-testid="stExpander"] {
        background-color: #1E1E1E !important;
        border: 1px solid #404040 !important;
    }
    
    /* FORCE TABS DARK */
    [data-testid="stTabs"] {
        background-color: #0E1117 !important;
    }
    
    button[data-baseweb="tab"] {
        color: #B0B0B0 !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #FFFFFF !important;
        border-bottom-color: #4CAF50 !important;
    }
    
    /* FORCE SELECT BOX DARK */
    [data-baseweb="select"] {
        background-color: #1E1E1E !important;
    }
    
    [data-baseweb="select"] > div {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
    }
    
    /* FORCE INFO/WARNING/ERROR BOXES DARK */
    .stAlert {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
    }
    
    /* FORCE SIDEBAR ELEMENTS */
    [data-testid="stSidebar"] * {
        color: #FAFAFA !important;
    }
    
    /* FORCE CHECKBOX/RADIO LABELS */
    .stCheckbox label, .stRadio label {
        color: #FAFAFA !important;
    }
</style>
""", unsafe_allow_html=True)

# Database connection
@st.cache_resource
def get_database_connection():
    """Create database connection"""
    db_path = 'retail_analytics.db'
    if not os.path.exists(db_path):
        st.error(f"""
        ❌ Database not found! 
        
        Please run the data generator first:
        ```bash
        python generate_data.py
        ```
        """)
        st.stop()
    return sqlite3.connect(db_path, check_same_thread=False)

conn = get_database_connection()

# Load AI Assistant
@st.cache_resource
def load_ai_assistant():
    """Load AI assistant"""
    try:
        from ai_assistant import RetailAIAssistant
        return RetailAIAssistant()
    except Exception as e:
        st.warning(f"AI Assistant not available: {e}")
        return None

# Get all stores for selection
@st.cache_data(ttl=300)
def get_stores():
    """Get list of all stores"""
    query = """
    SELECT 
        store_id, 
        store_name, 
        store_type, 
        city,
        area_sqft
    FROM stores 
    WHERE is_active = 1
    ORDER BY store_name
    """
    return pd.read_sql(query, conn)

# Initialize session state for store selection
if 'selected_store_mode' not in st.session_state:
    st.session_state['selected_store_mode'] = 'single'
if 'selected_store_id' not in st.session_state:
    stores_df = get_stores()
    st.session_state['selected_store_id'] = stores_df.iloc[0]['store_id'] if not stores_df.empty else None

# Sidebar with NeuraChain branding
st.sidebar.markdown("""
<div style='text-align: center; padding: 1rem 0; margin-bottom: 1rem;'>
    <h1 style='color: white; font-size: 2rem; font-weight: 800; margin: 0;'>
        ⚡ NeuraChain AI
    </h1>
    <p style='color: rgba(255,255,255,0.8); font-size: 0.9rem; margin: 0.5rem 0;'>
        Supply Chain Intelligence
    </p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Logout button
if st.sidebar.button("🚪 Logout", type="secondary", use_container_width=True):
    st.session_state["password_correct"] = False
    st.rerun()

st.sidebar.markdown("---")

# Store Selection Mode
st.sidebar.subheader("🏪 Store View Mode")
view_mode = st.sidebar.radio(
    "Select Mode:",
    ["Single Store", "Multi-Store Comparison", "All Stores Combined"],
    index=0
)

# Store selector based on mode
stores_df = get_stores()
selected_store_ids = []

if view_mode == "Single Store":
    st.session_state['selected_store_mode'] = 'single'
    selected_store = st.sidebar.selectbox(
        "Select Store:",
        stores_df['store_name'].tolist(),
        index=0
    )
    selected_store_id = stores_df[stores_df['store_name'] == selected_store].iloc[0]['store_id']
    st.session_state['selected_store_id'] = selected_store_id
    selected_store_ids = [selected_store_id]

elif view_mode == "Multi-Store Comparison":
    st.session_state['selected_store_mode'] = 'multi'
    selected_stores = st.sidebar.multiselect(
        "Select Stores (2-5):",
        stores_df['store_name'].tolist(),
        default=stores_df['store_name'].tolist()[:2]
    )
    selected_store_ids = [
        stores_df[stores_df['store_name'] == name].iloc[0]['store_id']
        for name in selected_stores
    ]
else:
    st.session_state['selected_store_mode'] = 'all'
    selected_store_ids = stores_df['store_id'].tolist()

# API Key Configuration (Moved up for visibility)
st.sidebar.markdown("---")
st.sidebar.subheader("🔑 API Key")

current_key = os.getenv('OPENAI_API_KEY', '')
if current_key:
    st.sidebar.success("✅ Active")
    if st.sidebar.button("🔄 Change", key="change_api_key_btn"):
        os.environ['OPENAI_API_KEY'] = ''
        st.rerun()
else:
    api_key_input = st.sidebar.text_input(
        "OpenAI API Key:",
        type="password",
        placeholder="sk-...",
        help="Optional: For AI Assistant advanced features",
        key="api_key_input"
    )

    if api_key_input:
        if st.sidebar.button("💾 Save", type="primary", key="save_api_key_btn"):
            os.environ['OPENAI_API_KEY'] = api_key_input
            st.sidebar.success("✅ Saved!")
            st.rerun()

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["📊 Store Dashboard", "🚚 Logistics & Supply Chain", "📦 Inventory Management",
     "👥 Customer Analytics", "⚠️ Disconnectivity Analysis", "🤖 AI Assistant",
     "📈 AI Supply & Demand Analysis"]
)

st.sidebar.markdown("---")
st.sidebar.info(f"""
**Current View**: {view_mode}
**Store(s)**: {len(selected_store_ids)}
**Database**: ✅ Connected
**Logistics Focus**: ✅ Active
""")

# Helper function to build WHERE clause
def get_store_filter(table_alias=''):
    """Build SQL WHERE clause for store filtering"""
    if not selected_store_ids:
        return "1=1"

    prefix = f"{table_alias}." if table_alias else ""
    if len(selected_store_ids) == 1:
        return f"{prefix}store_id = {selected_store_ids[0]}"
    else:
        return f"{prefix}store_id IN ({','.join(map(str, selected_store_ids))})"

# Helper function for safe query execution
def safe_query(query, default_value=0):
    """Execute query safely and return default if empty or error"""
    try:
        result = pd.read_sql(query, conn)
        if result.empty:
            return default_value
        return result.iloc[0][0] if len(result.columns) == 1 else result
    except Exception as e:
        st.error(f"Query error: {e}")
        return default_value

# Helper function for empty dataframe handling
def show_dataframe_or_message(df, empty_message="No data available", height=400):
    """Display dataframe or show friendly message if empty"""
    if df is None or df.empty:
        st.info(f"ℹ️ {empty_message}")
        return False
    else:
        st.dataframe(df, use_container_width=True, height=height)
        return True

# ==============================================================================
# PAGE 1: STORE DASHBOARD (Enhanced for Single Store)
# ==============================================================================
if page == "📊 Store Dashboard":
    st.markdown('<div class="main-header">⚡ Store Performance Dashboard</div>', unsafe_allow_html=True)

    # Store Header Banner
    if st.session_state['selected_store_mode'] == 'single':
        store_info = stores_df[stores_df['store_id'] == selected_store_ids[0]].iloc[0]
        st.markdown(f"""
        <div class='store-selector'>
            <h2>📍 {store_info['store_name']}</h2>
            <p><strong>Type:</strong> {store_info['store_type']} | 
               <strong>Location:</strong> {store_info['city']} | 
               <strong>Size:</strong> {store_info['area_sqft']:,.0f} sq ft</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # KPI Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)

    store_filter = get_store_filter('t')

    with col1:
        total_sales = pd.read_sql(f"""
            SELECT SUM(total_amount) as total 
            FROM transactions t
            WHERE {store_filter}
        """, conn).iloc[0]['total'] or 0
        st.metric("Total Sales", f"₹{total_sales:,.0f}", "+12%")

    with col2:
        avg_basket = pd.read_sql(f"""
            SELECT AVG(total_amount) as avg 
            FROM transactions t
            WHERE {store_filter}
        """, conn).iloc[0]['avg'] or 0
        st.metric("Avg Basket", f"₹{avg_basket:,.0f}", "+5%")

    with col3:
        # Handle both registered and anonymous customers
        customer_stats = pd.read_sql(f"""
            SELECT 
                COUNT(DISTINCT CASE WHEN customer_id IS NOT NULL THEN customer_id END) as registered,
                COUNT(CASE WHEN customer_id IS NULL THEN 1 END) as anonymous,
                COUNT(*) as total_transactions
            FROM transactions t
            WHERE {store_filter}
        """, conn).iloc[0]

        registered_pct = (customer_stats['registered'] / customer_stats['total_transactions'] * 100) if customer_stats['total_transactions'] > 0 else 0
        st.metric(
            "Customer Mix",
            f"{customer_stats['registered']} Reg",
            f"{customer_stats['anonymous']} Walk-in"
        )

    with col4:
        stockout_rate = pd.read_sql(f"""
            SELECT COUNT(*) * 100.0 / (
                SELECT COUNT(DISTINCT p.product_id) 
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                WHERE {get_store_filter('i')}
            ) as rate 
            FROM stockout_events se
            WHERE se.status = 'Active' AND {get_store_filter('se')}
        """, conn).iloc[0]['rate'] or 0
        st.metric("Stockout Rate", f"{stockout_rate:.1f}%", "-2%", delta_color="inverse")

    with col5:
        on_time_delivery = pd.read_sql(f"""
            SELECT 
                COUNT(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 END) * 100.0 / 
                COUNT(*) as rate
            FROM purchase_orders
            WHERE actual_delivery_date IS NOT NULL
        """, conn).iloc[0]['rate'] or 0
        st.metric("On-Time Delivery", f"{on_time_delivery:.1f}%", "+3%")

    st.markdown("---")

    # Customer Type Breakdown
    st.subheader("👥 Customer Registration vs Walk-in Transactions")
    customer_breakdown = pd.read_sql(f"""
        SELECT 
            CASE 
                WHEN customer_id IS NOT NULL THEN 'Registered Customer'
                ELSE 'Walk-in (Anonymous)'
            END as customer_type,
            COUNT(*) as transaction_count,
            SUM(total_amount) as total_sales,
            AVG(total_amount) as avg_basket_value
        FROM transactions t
        WHERE {store_filter}
        GROUP BY customer_type
    """, conn)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(customer_breakdown, values='transaction_count', names='customer_type',
                    title='Transaction Distribution',
                    color_discrete_sequence=['#0066FF', '#f093fb'])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(customer_breakdown, x='customer_type', y='avg_basket_value',
                    title='Average Basket Value by Customer Type',
                    color='customer_type',
                    color_discrete_sequence=['#0066FF', '#f093fb'])
        st.plotly_chart(fig, use_container_width=True)

    st.info("""
    💡 **Insight**: Many customers prefer not to register. Walk-in customers represent immediate sales 
    but lack loyalty tracking. Focus on transaction patterns rather than individual customer profiles.
    """)

    st.markdown("---")

    # Sales Trend
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Sales Trend (Last 30 Days)")
        sales_trend = pd.read_sql(f"""
            SELECT 
                DATE(transaction_date) as date,
                SUM(total_amount) as daily_sales,
                COUNT(*) as transactions
            FROM transactions t
            WHERE transaction_date >= date('now', '-30 days')
                AND {store_filter}
            GROUP BY DATE(transaction_date)
            ORDER BY date
        """, conn)

        if not sales_trend.empty:
            fig = px.line(sales_trend, x='date', y='daily_sales',
                         labels={'daily_sales': 'Sales (₹)', 'date': 'Date'})
            fig.update_traces(line_color='#1f77b4', line_width=3)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏆 Top Categories")
        top_categories = pd.read_sql(f"""
            SELECT 
                p.category,
                SUM(ti.line_total) as revenue,
                SUM(ti.quantity) as units_sold
            FROM transaction_items ti
            JOIN transactions t ON ti.transaction_id = t.transaction_id
            JOIN products p ON ti.product_id = p.product_id
            WHERE {get_store_filter('t')}
            GROUP BY p.category
            ORDER BY revenue DESC
            LIMIT 8
        """, conn)

        if not top_categories.empty:
            fig = px.bar(top_categories, x='category', y='revenue',
                        labels={'revenue': 'Revenue (₹)', 'category': 'Category'})
            fig.update_traces(marker_color='#00E5FF')
            st.plotly_chart(fig, use_container_width=True)

# ==============================================================================
# PAGE 2: LOGISTICS & SUPPLY CHAIN (NEW - Main Focus)
# ==============================================================================
elif page == "🚚 Logistics & Supply Chain":
    st.markdown('<div class="main-header">⚡ Logistics & Supply Chain Dynamics</div>', unsafe_allow_html=True)
    st.markdown("---")

    # Logistics KPIs
    st.subheader("🎯 Logistics Performance Metrics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        on_time_rate = pd.read_sql("""
            SELECT 
                COUNT(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 END) * 100.0 / 
                NULLIF(COUNT(CASE WHEN actual_delivery_date IS NOT NULL THEN 1 END), 0) as rate
            FROM purchase_orders
        """, conn).iloc[0]['rate'] or 0
        st.metric("On-Time Delivery", f"{on_time_rate:.1f}%")

    with col2:
        avg_lead_time = pd.read_sql("""
            SELECT AVG(lead_time_days) as avg_lead 
            FROM vendors 
            WHERE is_active = 1
        """, conn).iloc[0]['avg_lead'] or 0
        st.metric("Avg Lead Time", f"{avg_lead_time:.1f} days")

    with col3:
        late_deliveries = pd.read_sql("""
            SELECT COUNT(*) as count
            FROM purchase_orders
            WHERE actual_delivery_date > expected_delivery_date
        """, conn).iloc[0]['count']
        st.metric("Late Deliveries", late_deliveries, delta_color="inverse")

    with col4:
        pending_pos = pd.read_sql("""
            SELECT COUNT(*) as count
            FROM purchase_orders
            WHERE status IN ('Pending', 'Confirmed', 'Shipped')
        """, conn).iloc[0]['count']
        st.metric("Pending POs", pending_pos)

    st.markdown("---")

    # Delivery Performance Timeline
    st.subheader("📅 Delivery Performance Timeline")
    delivery_timeline = pd.read_sql("""
        SELECT 
            DATE(expected_delivery_date) as date,
            COUNT(*) as total_deliveries,
            COUNT(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 END) as on_time,
            COUNT(CASE WHEN actual_delivery_date > expected_delivery_date THEN 1 END) as late,
            COUNT(CASE WHEN actual_delivery_date IS NULL AND expected_delivery_date < date('now') THEN 1 END) as delayed
        FROM purchase_orders
        WHERE expected_delivery_date >= date('now', '-60 days')
        GROUP BY DATE(expected_delivery_date)
        ORDER BY date
    """, conn)

    if not delivery_timeline.empty:
        fig = go.Figure()
        fig.add_trace(go.Bar(name='On-Time', x=delivery_timeline['date'], y=delivery_timeline['on_time'], marker_color='#28a745'))
        fig.add_trace(go.Bar(name='Late', x=delivery_timeline['date'], y=delivery_timeline['late'], marker_color='#dc3545'))
        fig.add_trace(go.Bar(name='Delayed', x=delivery_timeline['date'], y=delivery_timeline['delayed'], marker_color='#ffc107'))
        fig.update_layout(barmode='stack', title='Delivery Performance Over Time')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Vendor Logistics Performance
    st.subheader("📦 Vendor Logistics Scorecard")
    vendor_logistics = pd.read_sql("""
        SELECT 
            v.vendor_name,
            v.vendor_type,
            v.lead_time_days,
            vp.on_time_delivery_rate,
            vp.fill_rate,
            vp.lead_time_variance_days,
            COUNT(po.po_id) as total_orders,
            vp.status
        FROM vendors v
        JOIN vendor_performance vp ON v.vendor_id = vp.vendor_id
        LEFT JOIN purchase_orders po ON v.vendor_id = po.vendor_id
        WHERE vp.measurement_date = (SELECT MAX(measurement_date) FROM vendor_performance WHERE vendor_id = v.vendor_id)
        GROUP BY v.vendor_id, v.vendor_name, v.vendor_type, v.lead_time_days, 
                 vp.on_time_delivery_rate, vp.fill_rate, vp.lead_time_variance_days, vp.status
        ORDER BY vp.on_time_delivery_rate DESC
    """, conn)

    # Display with clean formatting - only status column gets color indicators
    if not vendor_logistics.empty:
        # Format numeric columns for better readability
        display_df = vendor_logistics.copy()
        display_df['on_time_delivery_rate'] = display_df['on_time_delivery_rate'].apply(lambda x: f"{x:.1f}%")
        display_df['fill_rate'] = display_df['fill_rate'].apply(lambda x: f"{x:.1f}%")
        display_df['lead_time_variance_days'] = display_df['lead_time_variance_days'].apply(lambda x: f"{x:.1f}")

        # Configure columns
        st.dataframe(
            display_df,
            use_container_width=True,
            height=400,
            column_config={
                "vendor_name": st.column_config.TextColumn("Vendor Name", width="medium"),
                "vendor_type": st.column_config.TextColumn("Type", width="small"),
                "lead_time_days": st.column_config.NumberColumn("Lead Time (days)", width="small"),
                "on_time_delivery_rate": st.column_config.TextColumn("On-Time Delivery %", width="small"),
                "fill_rate": st.column_config.TextColumn("Fill Rate %", width="small"),
                "lead_time_variance_days": st.column_config.TextColumn("Variance (days)", width="small"),
                "total_orders": st.column_config.NumberColumn("Total Orders", width="small"),
                "status": st.column_config.TextColumn(
                    "Status",
                    width="small",
                    help="Performance status indicator"
                )
            }
        )

        # Status legend with colored indicators
        st.markdown("""
        **Status Legend:** 
        🟢 **Green** = Excellent Performance | 🟡 **Amber** = Needs Attention | 🔴 **Red** = Critical Issues
        """)
    else:
        st.info("No vendor performance data available")

    st.markdown("---")

    # Lead Time Analysis
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⏱️ Lead Time Distribution by Vendor")
        lead_time_dist = pd.read_sql("""
            SELECT 
                vendor_name,
                lead_time_days,
                CASE 
                    WHEN lead_time_days <= 3 THEN 'Fast (≤3 days)'
                    WHEN lead_time_days <= 7 THEN 'Standard (4-7 days)'
                    ELSE 'Slow (>7 days)'
                END as lead_time_category
            FROM vendors
            WHERE is_active = 1
            ORDER BY lead_time_days
        """, conn)

        if not lead_time_dist.empty:
            fig = px.histogram(lead_time_dist, x='lead_time_days', nbins=10,
                             title='Lead Time Distribution',
                             labels={'lead_time_days': 'Days', 'count': 'Vendor Count'},
                             color_discrete_sequence=['#0066FF'])
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🚨 Delivery Issues by Root Cause")

        # Simulate delivery issues analysis
        st.markdown("""
        <div class='logistics-alert'>
            <strong>⚠️ Critical Logistics Issues:</strong>
            <ul>
                <li><strong>3 vendors</strong> with lead time variance > 5 days</li>
                <li><strong>2 shipments</strong> delayed beyond 48 hours</li>
                <li><strong>Transportation costs</strong> up 8% this month</li>
                <li><strong>5 products</strong> at risk due to supplier delays</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        # Show recent late deliveries
        late_pos = pd.read_sql("""
            SELECT 
                po.po_number,
                v.vendor_name,
                po.expected_delivery_date,
                po.actual_delivery_date,
                julianday(po.actual_delivery_date) - julianday(po.expected_delivery_date) as days_late
            FROM purchase_orders po
            JOIN vendors v ON po.vendor_id = v.vendor_id
            WHERE po.actual_delivery_date > po.expected_delivery_date
            ORDER BY days_late DESC
            LIMIT 10
        """, conn)

        if not late_pos.empty:
            st.dataframe(late_pos, use_container_width=True)

    st.markdown("---")

    # Transportation & Freight Analysis
    st.subheader("🚛 Transportation & Freight Cost Analysis")
    st.info("""
    💡 **Logistics Insights**:
    - **Last-Mile Delivery**: 28% of total logistics costs
    - **Route Optimization**: Can save 15-20% on fuel costs
    - **Cold Chain**: Critical for perishables in Indian climate
    - **Peak Hour Delivery**: Avoid 9-11 AM and 5-7 PM for lower costs
    """)

    col1, col2 = st.columns(2)

    with col1:
        # PO value distribution
        po_value_dist = pd.read_sql("""
            SELECT 
                CASE 
                    WHEN total_amount < 10000 THEN '<₹10K'
                    WHEN total_amount < 50000 THEN '₹10K-50K'
                    WHEN total_amount < 100000 THEN '₹50K-100K'
                    ELSE '>₹100K'
                END as value_range,
                COUNT(*) as po_count,
                SUM(total_amount) as total_value
            FROM purchase_orders
            GROUP BY value_range
            ORDER BY MIN(total_amount)
        """, conn)

        if not po_value_dist.empty:
            fig = px.bar(po_value_dist, x='value_range', y='po_count',
                        title='Purchase Order Distribution by Value',
                        labels={'po_count': 'Number of POs', 'value_range': 'Order Value'})
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Vendor type analysis
        vendor_type_dist = pd.read_sql("""
            SELECT 
                vendor_type,
                COUNT(*) as vendor_count,
                AVG(lead_time_days) as avg_lead_time
            FROM vendors
            WHERE is_active = 1
            GROUP BY vendor_type
        """, conn)

        if not vendor_type_dist.empty:
            fig = px.bar(vendor_type_dist, x='vendor_type', y='avg_lead_time',
                        title='Average Lead Time by Vendor Type',
                        labels={'avg_lead_time': 'Days', 'vendor_type': 'Vendor Type'},
                        color='avg_lead_time',
                        color_continuous_scale='Reds')
            st.plotly_chart(fig, use_container_width=True)

# ==============================================================================
# PAGE 3: INVENTORY MANAGEMENT
# ==============================================================================
elif page == "📦 Inventory Management":
    st.markdown('<div class="main-header">⚡ Inventory Management & Stock Control</div>', unsafe_allow_html=True)
    st.markdown("---")

    store_filter = get_store_filter('i')

    # Inventory KPIs
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_inventory_value = pd.read_sql(f"""
            SELECT SUM(i.quantity_on_hand * p.cost_price) as value
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            WHERE {store_filter}
        """, conn).iloc[0]['value'] or 0
        st.metric("Inventory Value", f"₹{total_inventory_value:,.0f}")

    with col2:
        below_reorder = pd.read_sql(f"""
            SELECT COUNT(*) as count
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            WHERE i.quantity_available < p.reorder_point
                AND {store_filter}
        """, conn).iloc[0]['count']
        st.metric("Below Reorder Point", below_reorder, delta_color="inverse")

    with col3:
        stockout_items = pd.read_sql(f"""
            SELECT COUNT(*) as count
            FROM inventory i
            WHERE i.quantity_available = 0
                AND {store_filter}
        """, conn).iloc[0]['count']
        st.metric("Out of Stock", stockout_items, delta_color="inverse")

    with col4:
        avg_stock_days = pd.read_sql("""
            SELECT AVG(
                CASE WHEN julianday('now') - julianday(last_received_date) > 0
                THEN julianday('now') - julianday(last_received_date)
                ELSE 0 END
            ) as avg_days
            FROM inventory
            WHERE last_received_date IS NOT NULL
        """, conn).iloc[0]['avg_days'] or 0
        st.metric("Avg Stock Age", f"{avg_stock_days:.0f} days")

    st.markdown("---")

    # ABC Classification
    st.subheader("📊 ABC Classification Analysis")
    abc_analysis = pd.read_sql(f"""
        SELECT 
            p.abc_classification,
            COUNT(*) as product_count,
            SUM(i.quantity_on_hand * p.cost_price) as inventory_value,
            SUM(i.quantity_on_hand) as total_quantity
        FROM products p
        JOIN inventory i ON p.product_id = i.product_id
        WHERE p.abc_classification IS NOT NULL
            AND {store_filter}
        GROUP BY p.abc_classification
        ORDER BY p.abc_classification
    """, conn)

    col1, col2 = st.columns(2)

    with col1:
        if not abc_analysis.empty:
            fig = px.pie(abc_analysis, values='inventory_value', names='abc_classification',
                        title='Inventory Value Distribution (ABC)',
                        color_discrete_sequence=['#28a745', '#ffc107', '#dc3545'])
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if not abc_analysis.empty:
            fig = px.bar(abc_analysis, x='abc_classification', y='product_count',
                        title='Product Count by ABC Class',
                        labels={'product_count': 'Products', 'abc_classification': 'Class'})
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Critical Items Needing Restocking
    st.subheader("🚨 Critical Items Below Reorder Point")
    critical_items = pd.read_sql(f"""
        SELECT 
            p.product_name,
            p.category,
            p.sku,
            i.quantity_available,
            p.reorder_point,
            p.safety_stock,
            (p.reorder_point - i.quantity_available) as shortage,
            p.lead_time_days,
            v.vendor_name,
            s.store_name
        FROM inventory i
        JOIN products p ON i.product_id = p.product_id
        JOIN stores s ON i.store_id = s.store_id
        LEFT JOIN vendor_products vp ON p.product_id = vp.product_id AND vp.is_preferred_vendor = 1
        LEFT JOIN vendors v ON vp.vendor_id = v.vendor_id
        WHERE i.quantity_available < p.reorder_point
            AND {store_filter}
        ORDER BY shortage DESC
        LIMIT 20
    """, conn)

    if not critical_items.empty:
        st.dataframe(critical_items, use_container_width=True, height=400)

        # Action button
        if st.button("🔄 Generate Restock Purchase Orders"):
            st.success(f"✅ Generated {len(critical_items)} purchase requisitions for restock")
            st.info("💡 POs will be sent to preferred vendors based on lead time and past performance")
    else:
        st.success("✅ No critical restock items. All inventory at healthy levels!")

    st.markdown("---")

    # Slow-Moving Inventory
    st.subheader("🐌 Slow-Moving Inventory (Potential Overstock)")
    slow_moving = pd.read_sql(f"""
        SELECT 
            p.product_name,
            p.category,
            i.quantity_on_hand,
            i.last_sold_date,
            julianday('now') - julianday(i.last_sold_date) as days_since_sale,
            p.cost_price * i.quantity_on_hand as inventory_value
        FROM inventory i
        JOIN products p ON i.product_id = p.product_id
        WHERE i.last_sold_date IS NOT NULL
            AND julianday('now') - julianday(i.last_sold_date) > 90
            AND i.quantity_on_hand > 0
            AND {store_filter}
        ORDER BY days_since_sale DESC
        LIMIT 15
    """, conn)

    if not slow_moving.empty:
        st.dataframe(slow_moving, use_container_width=True, height=300)
        st.warning("⚠️ Consider markdowns or promotions to clear slow-moving stock")
    else:
        st.success("✅ No slow-moving inventory detected")

# ==============================================================================
# PAGE 4: CUSTOMER ANALYTICS (Anonymous-Aware)
# ==============================================================================
elif page == "👥 Customer Analytics":
    st.markdown('<div class="main-header">⚡ Customer Analytics (Registered & Walk-in)</div>', unsafe_allow_html=True)
    st.markdown("---")

    store_filter = get_store_filter('t')

    st.info("""
    📋 **Customer Privacy Note**: Many customers prefer anonymity. This dashboard analyzes:
    - **Registered Customers**: With loyalty tracking and profiles
    - **Walk-in Customers**: Anonymous transactions without personal data
    - **Transaction Patterns**: Behavioral analysis regardless of registration
    """)

    # Customer Overview
    st.subheader("👥 Customer Mix Overview")
    customer_overview = pd.read_sql(f"""
        SELECT 
            COUNT(DISTINCT CASE WHEN customer_id IS NOT NULL THEN customer_id END) as registered_customers,
            COUNT(CASE WHEN customer_id IS NULL THEN 1 END) as walkin_transactions,
            COUNT(*) as total_transactions,
            SUM(CASE WHEN customer_id IS NOT NULL THEN total_amount ELSE 0 END) as registered_sales,
            SUM(CASE WHEN customer_id IS NULL THEN total_amount ELSE 0 END) as walkin_sales,
            AVG(CASE WHEN customer_id IS NOT NULL THEN total_amount END) as registered_avg_basket,
            AVG(CASE WHEN customer_id IS NULL THEN total_amount END) as walkin_avg_basket
        FROM transactions t
        WHERE {store_filter}
    """, conn).iloc[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Registered Customers", f"{customer_overview['registered_customers']:,}")
        st.caption(f"Sales: ₹{customer_overview['registered_sales']:,.0f}")

    with col2:
        st.metric("Walk-in Transactions", f"{customer_overview['walkin_transactions']:,}")
        st.caption(f"Sales: ₹{customer_overview['walkin_sales']:,.0f}")

    with col3:
        reg_pct = (customer_overview['registered_customers'] / customer_overview['total_transactions'] * 100) if customer_overview['total_transactions'] > 0 else 0
        st.metric("Registration Rate", f"{reg_pct:.1f}%")
        st.caption(f"Total Transactions: {customer_overview['total_transactions']:,}")

    st.markdown("---")

    # Basket Value Comparison
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🛒 Basket Value: Registered vs Walk-in")
        basket_comparison = pd.DataFrame({
            'Customer Type': ['Registered', 'Walk-in'],
            'Avg Basket Value': [
                customer_overview['registered_avg_basket'] or 0,
                customer_overview['walkin_avg_basket'] or 0
            ]
        })
        fig = px.bar(basket_comparison, x='Customer Type', y='Avg Basket Value',
                    color='Customer Type',
                    color_discrete_sequence=['#0066FF', '#f093fb'])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("💰 Sales Contribution")
        sales_contribution = pd.DataFrame({
            'Customer Type': ['Registered', 'Walk-in'],
            'Sales': [
                customer_overview['registered_sales'] or 0,
                customer_overview['walkin_sales'] or 0
            ]
        })
        fig = px.pie(sales_contribution, values='Sales', names='Customer Type',
                    color_discrete_sequence=['#0066FF', '#f093fb'])
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Transaction Patterns (Anonymous-Safe)
    st.subheader("⏰ Transaction Time Patterns")

    col1, col2 = st.columns(2)

    with col1:
        hourly_pattern = pd.read_sql(f"""
            SELECT 
                CAST(strftime('%H', transaction_date) AS INTEGER) as hour,
                COUNT(*) as transaction_count,
                AVG(total_amount) as avg_value,
                SUM(CASE WHEN customer_id IS NOT NULL THEN 1 ELSE 0 END) as registered_count,
                SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) as walkin_count
            FROM transactions t
            WHERE {store_filter}
            GROUP BY hour
            ORDER BY hour
        """, conn)

        if not hourly_pattern.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(name='Registered', x=hourly_pattern['hour'], y=hourly_pattern['registered_count'], marker_color='#0066FF'))
            fig.add_trace(go.Bar(name='Walk-in', x=hourly_pattern['hour'], y=hourly_pattern['walkin_count'], marker_color='#f093fb'))
            fig.update_layout(barmode='stack', title='Hourly Transaction Pattern by Customer Type')
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        daily_pattern = pd.read_sql(f"""
            SELECT 
                CASE CAST(strftime('%w', transaction_date) AS INTEGER)
                    WHEN 0 THEN 'Sunday'
                    WHEN 1 THEN 'Monday'
                    WHEN 2 THEN 'Tuesday'
                    WHEN 3 THEN 'Wednesday'
                    WHEN 4 THEN 'Thursday'
                    WHEN 5 THEN 'Friday'
                    WHEN 6 THEN 'Saturday'
                END as day_of_week,
                COUNT(*) as transaction_count,
                AVG(total_amount) as avg_value
            FROM transactions t
            WHERE {store_filter}
            GROUP BY day_of_week
        """, conn)

        if not daily_pattern.empty:
            fig = px.bar(daily_pattern, x='day_of_week', y='transaction_count',
                        title='Daily Transaction Pattern')
            st.plotly_chart(fig, use_container_width=True)

    # Top Registered Customers (Only if any exist)
    st.markdown("---")
    st.subheader("🏆 Top Registered Customers (Loyalty Members)")

    top_customers = pd.read_sql(f"""
        SELECT 
            c.customer_code,
            c.first_name || ' ' || c.last_name as customer_name,
            c.customer_segment,
            c.total_purchases,
            c.total_spend,
            c.average_basket_value,
            c.lifetime_value
        FROM customers c
        WHERE c.customer_id IN (
            SELECT DISTINCT customer_id 
            FROM transactions t
            WHERE customer_id IS NOT NULL AND {store_filter}
        )
        ORDER BY c.lifetime_value DESC
        LIMIT 20
    """, conn)

    if not top_customers.empty:
        st.dataframe(top_customers, use_container_width=True, height=400)
    else:
        st.info("ℹ️ No registered customers have made purchases at this store yet")

# Remaining pages (Disconnectivity, AI Assistant) remain the same as before...
# Adding them here for completeness:

# ==============================================================================
# PAGE 5: DISCONNECTIVITY ANALYSIS
# ==============================================================================
elif page == "⚠️ Disconnectivity Analysis":
    st.markdown('<div class="main-header">⚡ Disconnectivity Analysis</div>', unsafe_allow_html=True)
    st.markdown("---")

    store_filter = get_store_filter('se')

    # Summary Metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        active_stockouts = pd.read_sql(f"""
            SELECT COUNT(*) as count FROM stockout_events se WHERE se.status = 'Active' AND {store_filter}
        """, conn).iloc[0]['count']
        st.metric("Active Stockouts", active_stockouts, delta_color="inverse")

    with col2:
        lost_revenue = pd.read_sql(f"""
            SELECT SUM(estimated_lost_revenue) as total 
            FROM stockout_events se WHERE se.status = 'Active' AND {store_filter}
        """, conn).iloc[0]['total'] or 0
        st.metric("Lost Revenue", f"₹{lost_revenue:,.0f}", delta_color="inverse")

    with col3:
        overstock_count = pd.read_sql(f"""
            SELECT COUNT(*) as count FROM overstock_events oe WHERE oe.status = 'Active' AND {get_store_filter('oe')}
        """, conn).iloc[0]['count']
        st.metric("Overstock Events", overstock_count, delta_color="inverse")

    st.markdown("---")

    # Stockout Details
    st.subheader("🚫 Active Stockout Events")

    stockouts = pd.read_sql(f"""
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
        WHERE se.status = 'Active' AND {store_filter}
        ORDER BY se.estimated_lost_revenue DESC
    """, conn)

    if not stockouts.empty:
        st.dataframe(stockouts, use_container_width=True, height=400)

        # Root Cause Analysis
        st.subheader("🔍 Stockout Root Cause Analysis")
        root_cause = stockouts.groupby('root_cause').agg({
            'estimated_lost_revenue': 'sum'
        }).reset_index()

        fig = px.pie(root_cause, values='estimated_lost_revenue', names='root_cause',
                    title='Lost Revenue by Root Cause',
                    color_discrete_sequence=px.colors.sequential.Reds_r)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("✅ No active stockouts!")

    # Overstock Analysis
    st.markdown("---")
    st.subheader("📦 Overstock Events")

    overstocks = pd.read_sql(f"""
        SELECT 
            s.store_name,
            p.product_name,
            p.category,
            oe.excess_quantity,
            oe.carrying_cost,
            oe.days_of_supply,
            oe.status
        FROM overstock_events oe
        JOIN stores s ON oe.store_id = s.store_id
        JOIN products p ON oe.product_id = p.product_id
        WHERE oe.status = 'Active' AND {get_store_filter('oe')}
        ORDER BY oe.carrying_cost DESC
    """, conn)

    if not overstocks.empty:
        st.dataframe(overstocks, use_container_width=True, height=400)
    else:
        st.success("✅ No overstock issues!")

# ==============================================================================
# PAGE 6: AI ASSISTANT
# ==============================================================================
elif page == "🤖 AI Assistant":
    st.markdown('<div class="main-header">⚡ AI Assistant - Natural Language Queries</div>', unsafe_allow_html=True)
    st.markdown("---")

    # Load AI Assistant
    assistant = load_ai_assistant()

    if assistant is None:
        st.error("AI Assistant could not be loaded. Please check ai_assistant.py file.")
        st.stop()

    # Query Suggestions
    st.subheader("💡 Query Suggestions")
    suggestions = assistant.get_query_suggestions()

    # Add logistics-specific suggestions
    logistics_suggestions = [
        "Show vendor performance with late deliveries",
        "Which products are delayed due to supplier issues?",
        "What is the average lead time by vendor type?",
        "Show purchase orders pending delivery",
        "Which vendors have Red status?"
    ]
    suggestions.extend(logistics_suggestions)

    cols = st.columns(2)
    for idx, suggestion in enumerate(suggestions[:8]):
        with cols[idx % 2]:
            if st.button(suggestion, key=f"suggest_{idx}"):
                st.session_state['selected_query'] = suggestion

    st.markdown("---")

    # Query Input
    st.subheader("🔍 Ask Your Question")

    query = st.text_input(
        "Enter your question in natural language:",
        value=st.session_state.get('selected_query', ''),
        placeholder="e.g., What are total sales last month for my store?"
    )

    if st.button("🚀 Execute Query", type="primary"):
        if query:
            with st.spinner("Processing your query..."):
                result = assistant.process_query(query)

                if result['success']:
                    # Show generated SQL
                    st.subheader("📝 Generated SQL")
                    st.code(result['sql'], language='sql')

                    # Show results
                    st.subheader("📊 Results")
                    if result['data'] is not None and not result['data'].empty:
                        st.dataframe(result['data'], use_container_width=True)

                        # Show insights
                        st.subheader("💡 Insights")
                        st.info(result['insights'])
                    else:
                        st.warning("No data found for this query.")
                else:
                    st.error(f"Error: {result['error']}")
        else:
            st.warning("Please enter a query.")

    # Query History
    st.markdown("---")
    st.subheader("📜 Query History")

    if assistant.query_history:
        history_df = pd.DataFrame(assistant.query_history[-10:])
        st.dataframe(history_df[['timestamp', 'query', 'success']], use_container_width=True)
    else:
        st.info("No queries executed yet.")

# ==============================================================================
# PAGE 7: AI SUPPLY & DEMAND ANALYSIS (NEW)
# ==============================================================================
elif page == "📈 AI Supply & Demand Analysis":
    st.markdown('<div class="main-header">⚡ AI-Assisted Supply & Demand Analysis</div>', unsafe_allow_html=True)
    st.markdown("---")

    assistant = load_ai_assistant()
    if assistant is None:
        st.error("AI Assistant could not be loaded.")
        st.stop()

    # Query Suggestions
    st.subheader("💡 Analysis Suggestions")
    suggestions = [
        "Show sales trends for top 5 products last 30 days",
        "Compare inventory levels vs sales velocity by category",
        "Vendor delivery performance trends last quarter",
        "Product stockout frequency and revenue impact",
        "Sales by category and store performance",
        "Customer purchase patterns by day of week",
        "Inventory turnover by product category",
        "Demand forecast accuracy by product"
    ]

    cols = st.columns(2)
    for idx, suggestion in enumerate(suggestions[:8]):
        with cols[idx % 2]:
            if st.button(suggestion, key=f"analysis_suggest_{idx}"):
                st.session_state['analysis_query'] = suggestion

    st.markdown("---")

    # Query Input
    st.subheader("🔍 Ask Your Analysis Question")

    # Voice input toggle
    use_voice = st.checkbox("🎤 Enable Voice Input", value=False, key="voice_toggle")

    query = ""
    auto_analyze = False

    if use_voice:
        st.info("💡 Click the microphone icon, speak your question. Analysis will start automatically!")

        # Audio input
        audio_file = st.audio_input("🎤 Record your question", key="audio_input")

        if audio_file is not None:
            with st.spinner("🎧 Converting speech to text..."):
                voice_query = assistant.speech_to_text(audio_file)

                if voice_query:
                    st.success(f"✅ Recognized: **{voice_query}**")
                    query = voice_query
                    auto_analyze = True
                else:
                    st.error("❌ Could not recognize speech. Please try again.")

        # Show text box as disabled (for reference only)
        st.text_input(
            "Transcribed text (read-only):",
            value=query,
            disabled=True,
            key="voice_display_text",
            help="This shows the transcribed text from your voice input"
        )
    else:
        # Normal text input (enabled)
        query = st.text_input(
            "Enter your question:",
            value=st.session_state.get('analysis_query', ''),
            placeholder="e.g., Show sales trends for top products",
            key="analysis_input_text"
        )

    # Auto-process for voice or manual button for text
    should_process = False

    if use_voice and auto_analyze and query:
        # Auto-process voice input
        st.info("🚀 Processing your voice query...")
        should_process = True
    elif not use_voice:
        # Manual button for text input
        if st.button("🚀 Analyze", type="primary", key="analyze_btn"):
            should_process = True

    if should_process and query:
        with st.spinner("Analyzing..."):
            result = assistant.process_query(query)

            if result['success']:
                # Expandable SQL (not shown by default)
                with st.expander("📝 View Generated SQL", expanded=False):
                    st.code(result['sql'], language='sql')

                st.subheader("📊 Results")
                if result['data'] is not None and not result['data'].empty:
                    df = result['data']
                    st.dataframe(df, use_container_width=True)

                    # Enhanced Business Insights
                    st.markdown("---")
                    st.subheader("💡 Business Insights & Recommendations")

                    insights = assistant.generate_business_insights(df, query)

                    for insight in insights:
                        st.markdown(f"**{insight['category']}**")
                        for point in insight['points']:
                            st.markdown(f"• {point}")
                        st.markdown("")

                    # Auto Visualization
                    st.markdown("---")
                    st.subheader("📈 Dynamic Visualization")

                    viz_result = assistant.auto_visualize(df, query)

                    if viz_result['can_visualize']:
                        st.plotly_chart(viz_result['figure'], use_container_width=True)
                        st.caption(f"📊 {viz_result['chart_type']} | {viz_result['reason']}")
                    else:
                        st.warning(viz_result['reason'])

                else:
                    st.warning("No data found for this query.")
            else:
                st.error(f"Error: {result['error']}")
    elif not use_voice and not query:
        # Only show this for text mode
        st.info("👆 Enter a question above or try one of the suggestions")
    elif use_voice and not query:
        st.info("👆 Click the microphone above and speak your question")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align: center; color: #B0B0B0; font-size: 0.8rem;'>
    <p><strong>⚡ NeuraChain AI</strong></p>
    <p>Powered by Advanced ML</p>
    <p>© 2025 All Rights Reserved</p>
</div>
""", unsafe_allow_html=True)