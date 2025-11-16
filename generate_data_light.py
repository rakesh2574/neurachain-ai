"""
Retail Disconnectivity Analysis System - Synthetic Data Generator
Generates realistic, time-correlated data for both supply chain and POS operations
"""

# ULTRA LIGHTWEIGHT VERSION - Database size: ~1-2 MB


import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from faker import Faker
import json

fake = Faker(['en_IN', 'en_US'])  # Indian and US locales
np.random.seed(42)
random.seed(42)


class RetailDataGenerator:
    def __init__(self, db_path='retail_analytics.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

        # Date ranges
        self.start_date = datetime(2024, 11, 1)
        self.end_date = datetime(2024, 11, 30)

        # Master data containers
        self.stores = []
        self.products = []
        self.vendors = []
        self.customers = []

        # Indian festivals for seasonal patterns
        self.festivals = {
            '2024-01-26': 'Republic Day',
            '2024-03-08': 'Holi',
            '2024-03-25': 'Ramadan Start',
            '2024-04-11': 'Eid',
            '2024-08-15': 'Independence Day',
            '2024-10-12': 'Dussehra',
            '2024-11-01': 'Diwali',
            '2024-12-25': 'Christmas',
            '2025-01-26': 'Republic Day',
            '2025-03-14': 'Holi',
            '2025-03-01': 'Ramadan Start',
            '2025-03-31': 'Eid',
            '2025-08-15': 'Independence Day',
            '2025-10-02': 'Dussehra',
            '2025-10-20': 'Diwali'
        }

    def initialize_database(self):
        """Execute schema creation"""
        print("Initializing database schema...")
        with open('retail_schema.sql', 'r') as f:
            schema_sql = f.read()

        # Execute each statement separately
        for statement in schema_sql.split(';'):
            if statement.strip():
                self.cursor.execute(statement)

        self.conn.commit()
        print("✓ Database schema initialized")

    def generate_stores(self, num_stores=2):
        """Generate store master data"""
        print(f"Generating {num_stores} stores...")

        # Balanced store type distribution
        store_types = ['Hypermarket', 'Hypermarket', 'Supermarket', 'Supermarket', 'Supermarket',
                       'Supermarket', 'Express', 'Express', 'Mini', 'Mini']
        indian_cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai',
                         'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']

        stores_data = []
        for i in range(1, num_stores + 1):
            # Use balanced distribution instead of random
            store_type = store_types[i-1] if i <= len(store_types) else 'Supermarket'
            area_ranges = {
                'Hypermarket': (50000, 100000),
                'Supermarket': (20000, 50000),
                'Express': (5000, 15000),
                'Mini': (1000, 5000)
            }

            store = {
                'store_id': i,
                'store_code': f'STR{i:04d}',
                'store_name': f'{random.choice(indian_cities)} {store_type}',
                'store_type': store_type,
                'address': fake.address(),
                'city': random.choice(indian_cities),
                'state': fake.state(),
                'country': 'India',
                'area_sqft': random.uniform(*area_ranges[store_type]),
                'opening_date': (self.start_date - timedelta(days=random.randint(365, 1825))).date(),
                'manager_name': fake.name(),
                'phone': fake.phone_number(),
                'is_active': 1
            }
            stores_data.append(store)

        df = pd.DataFrame(stores_data)
        df.to_sql('stores', self.conn, if_exists='append', index=False)
        self.stores = df.to_dict('records')
        print(f"✓ Generated {len(stores_data)} stores")

    def generate_vendors(self, num_vendors=6):
        """Generate vendor master data"""
        print(f"Generating {num_vendors} vendors...")

        vendor_types = ['Manufacturer', 'Distributor', 'Wholesaler', 'Kirana']
        vendors_data = []

        for i in range(1, num_vendors + 1):
            vendor = {
                'vendor_id': i,
                'vendor_name': fake.company(),
                'vendor_type': random.choice(vendor_types),
                'contact_person': fake.name(),
                'email': fake.email(),
                'phone': fake.phone_number(),
                'address': fake.address(),
                'city': fake.city(),
                'state': fake.state(),
                'country': 'India',
                'payment_terms': random.choice(['Net 30', 'Net 45', 'Net 60', 'COD']),
                'lead_time_days': random.randint(3, 21),
                'is_active': 1,
                'created_date': datetime.now()
            }
            vendors_data.append(vendor)

        df = pd.DataFrame(vendors_data)
        df.to_sql('vendors', self.conn, if_exists='append', index=False)
        self.vendors = df.to_dict('records')
        print(f"✓ Generated {len(vendors_data)} vendors")

    def generate_products(self, num_products=30):
        """Generate product master data with realistic categories"""
        print(f"Generating {num_products} products...")

        categories = {
            'Fresh Produce': ['Vegetables', 'Fruits', 'Leafy Greens'],
            'Dairy': ['Milk', 'Yogurt', 'Cheese', 'Butter'],
            'Grocery': ['Rice', 'Flour', 'Pulses', 'Spices', 'Oils'],
            'Beverages': ['Tea', 'Coffee', 'Soft Drinks', 'Juices'],
            'Snacks': ['Chips', 'Biscuits', 'Namkeen', 'Chocolates'],
            'Personal Care': ['Soaps', 'Shampoo', 'Toothpaste', 'Cosmetics'],
            'Household': ['Detergents', 'Cleaners', 'Kitchen Items'],
            'Frozen Foods': ['Ice Cream', 'Frozen Vegetables', 'Ready Meals']
        }

        products_data = []
        product_id = 1

        for category, sub_categories in categories.items():
            for sub_category in sub_categories:
                num_items = num_products // (len(categories) * 3)

                for i in range(num_items):
                    # Cost and pricing
                    cost_price = random.uniform(20, 500)
                    margin_pct = random.uniform(15, 45)
                    retail_price = cost_price * (1 + margin_pct / 100)

                    # ABC classification (20-30-50 rule)
                    abc_rand = random.random()
                    if abc_rand < 0.2:
                        abc_class = 'A'
                        sales_velocity = 'High'
                    elif abc_rand < 0.5:
                        abc_class = 'B'
                        sales_velocity = 'Medium'
                    else:
                        abc_class = 'C'
                        sales_velocity = 'Low'

                    # XYZ classification (demand variability)
                    xyz_rand = random.random()
                    if xyz_rand < 0.3:
                        xyz_class = 'X'  # Low variability
                    elif xyz_rand < 0.6:
                        xyz_class = 'Y'  # Medium variability
                    else:
                        xyz_class = 'Z'  # High variability

                    product = {
                        'product_id': product_id,
                        'sku': f'SKU{product_id:06d}',
                        'product_name': f'{sub_category} Item {i + 1}',
                        'category': category,
                        'sub_category': sub_category,
                        'department': category,
                        'brand': fake.company(),
                        'unit_of_measure': random.choice(['kg', 'ltr', 'pcs', 'pack']),
                        'pack_size': random.choice([0.5, 1, 2, 5, 10]),
                        'cost_price': round(cost_price, 2),
                        'retail_price': round(retail_price, 2),
                        'margin_percentage': round(margin_pct, 2),
                        'reorder_point': random.randint(50, 200),
                        'safety_stock': random.randint(20, 100),
                        'minimum_order_quantity': random.randint(10, 50),
                        'maximum_stock_level': random.randint(500, 2000),
                        'lead_time_days': random.randint(3, 14),
                        'shelf_life_days': random.randint(30, 730) if category in ['Fresh Produce', 'Dairy',
                                                                                   'Frozen Foods'] else 730,
                        'is_perishable': 1 if category in ['Fresh Produce', 'Dairy', 'Frozen Foods'] else 0,
                        'is_seasonal': 1 if category == 'Fresh Produce' else 0,
                        'halal_certified': random.choice([0, 1]),
                        'vegetarian': 1 if category not in ['Frozen Foods'] else random.choice([0, 1]),
                        'weight_kg': round(random.uniform(0.1, 10), 2),
                        'abc_classification': abc_class,
                        'xyz_classification': xyz_class,
                        'created_date': datetime.now()
                    }
                    products_data.append(product)
                    product_id += 1

                    if product_id > num_products:
                        break
                if product_id > num_products:
                    break
            if product_id > num_products:
                break

        df = pd.DataFrame(products_data)
        df.to_sql('products', self.conn, if_exists='append', index=False)
        self.products = df.to_dict('records')
        print(f"✓ Generated {len(products_data)} products")

    def generate_customers(self, num_customers=50):
        """Generate customer master data"""
        print(f"Generating {num_customers} customers...")

        segments = ['VIP', 'Regular', 'Occasional']
        customers_data = []

        for i in range(1, num_customers + 1):
            segment = random.choices(segments, weights=[0.1, 0.5, 0.4])[0]

            # Segment-based behavior
            if segment == 'VIP':
                total_purchases = random.randint(50, 200)
                total_spend = random.uniform(50000, 200000)
            elif segment == 'Regular':
                total_purchases = random.randint(10, 50)
                total_spend = random.uniform(10000, 50000)
            else:
                total_purchases = random.randint(1, 10)
                total_spend = random.uniform(500, 10000)

            avg_basket = total_spend / total_purchases if total_purchases > 0 else 0

            # RFM Score (Recency, Frequency, Monetary)
            rfm_r = random.randint(1, 5)
            rfm_f = 5 if segment == 'VIP' else (3 if segment == 'Regular' else 1)
            rfm_m = 5 if segment == 'VIP' else (3 if segment == 'Regular' else 1)

            customer = {
                'customer_id': i,
                'customer_code': f'CUST{i:06d}',
                'first_name': fake.first_name(),
                'last_name': fake.last_name(),
                'email': fake.email(),
                'phone': fake.phone_number(),
                'date_of_birth': fake.date_of_birth(minimum_age=18, maximum_age=80),
                'gender': random.choice(['M', 'F', 'Other']),
                'address': fake.address(),
                'city': fake.city(),
                'state': fake.state(),
                'postal_code': fake.postcode(),
                'registration_date': (self.start_date + timedelta(days=random.randint(0, 500))).date(),
                'customer_segment': segment,
                'rfm_score': f'{rfm_r}{rfm_f}{rfm_m}',
                'total_purchases': total_purchases,
                'total_spend': round(total_spend, 2),
                'average_basket_value': round(avg_basket, 2),
                'last_purchase_date': (datetime.now() - timedelta(days=random.randint(0, 90))).date(),
                'churn_probability': round(random.uniform(0, 1), 3),
                'lifetime_value': round(total_spend * 1.2, 2)
            }
            customers_data.append(customer)

        df = pd.DataFrame(customers_data)
        df.to_sql('customers', self.conn, if_exists='append', index=False)
        self.customers = df.to_dict('records')
        print(f"✓ Generated {len(customers_data)} customers")

    def generate_transactions_with_patterns(self, num_days=None):
        """Generate realistic transaction data with time-based patterns"""
        if num_days is None:
            num_days = (self.end_date - self.start_date).days

        print(f"Generating transactions for {num_days} days...")

        transactions_data = []
        transaction_items_data = []
        inventory_transactions_data = []
        transaction_id = 1

        for day_offset in range(num_days):
            current_date = self.start_date + timedelta(days=day_offset)
            date_str = current_date.strftime('%Y-%m-%d')

            # Seasonal multiplier
            seasonal_mult = self.get_seasonal_multiplier(date_str)

            # Day of week effect (weekends busier)
            dow = current_date.weekday()
            dow_mult = 1.5 if dow >= 5 else 1.0

            # Generate transactions for ALL stores
            for store in self.stores:  # Use ALL stores, not just first 5
                # Base transactions per day based on store type (more realistic ranges)
                base_transactions = {
                    'Hypermarket': 500,
                    'Supermarket': 300,
                    'Express': 120,
                    'Mini': 50
                }

                num_transactions = int(
                    base_transactions.get(store['store_type'], 200) * seasonal_mult * dow_mult * random.uniform(0.9, 1.1))

                # Generate transactions throughout the day
                for _ in range(num_transactions):
                    # Time of day pattern (peak hours: 10-12, 18-20)
                    hour = random.choices(range(7, 23), weights=[1, 2, 3, 4, 3, 2, 1, 2, 4, 5, 4, 3, 2, 1, 2, 1])[0]
                    minute = random.randint(0, 59)
                    second = random.randint(0, 59)

                    transaction_datetime = current_date.replace(hour=hour, minute=minute, second=second)

                    # Select customer (30% have loyalty cards - realistic as most don't share details)
                    customer = random.choice(self.customers) if random.random() < 0.30 else None

                    # Number of items in basket (realistic distribution)
                    num_items = int(np.random.gamma(shape=3, scale=5))
                    num_items = max(1, min(num_items, 30))

                    # Select products (with complementary items)
                    selected_products = self.select_complementary_products(num_items)

                    # Calculate transaction totals
                    subtotal = 0
                    items = []

                    for product in selected_products:
                        quantity = random.randint(1, 3)
                        unit_price = product['retail_price']
                        discount = 0

                        # Apply random discounts (10% of items)
                        if random.random() < 0.1:
                            discount = unit_price * quantity * random.uniform(0.05, 0.2)

                        line_total = (unit_price * quantity) - discount
                        tax = line_total * 0.05  # 5% GST

                        subtotal += line_total

                        items.append({
                            'product_id': product['product_id'],
                            'quantity': quantity,
                            'unit_price': round(unit_price, 2),
                            'discount_amount': round(discount, 2),
                            'tax_amount': round(tax, 2),
                            'line_total': round(line_total + tax, 2)
                        })

                        # Create inventory transaction
                        inventory_transactions_data.append({
                            'product_id': product['product_id'],
                            'store_id': store['store_id'],
                            'transaction_date': transaction_datetime,
                            'transaction_type': 'Sale',
                            'quantity': -quantity,  # Negative for sales
                            'unit_cost': product['cost_price'],
                            'reference_document': f'TXN{transaction_id:010d}',
                            'notes': 'Point of Sale'
                        })

                    total_tax = sum(item['tax_amount'] for item in items)
                    total_discount = sum(item['discount_amount'] for item in items)
                    total_amount = subtotal + total_tax

                    # Payment method distribution (India-specific)
                    payment_method = random.choices(
                        ['UPI', 'Card', 'Cash', 'Wallet'],
                        weights=[0.5, 0.25, 0.15, 0.1]
                    )[0]

                    transaction = {
                        'transaction_id': transaction_id,
                        'transaction_number': f'TXN{transaction_id:010d}',
                        'transaction_date': transaction_datetime,
                        'store_id': store['store_id'],
                        'register_id': f"REG{random.randint(1, 5):02d}",
                        'cashier_id': f"CSH{random.randint(1, 20):03d}",
                        'customer_id': customer['customer_id'] if customer else None,
                        'transaction_type': 'Sale',
                        'subtotal': round(subtotal, 2),
                        'tax_amount': round(total_tax, 2),
                        'discount_amount': round(total_discount, 2),
                        'total_amount': round(total_amount, 2),
                        'item_count': len(items),
                        'payment_method': payment_method,
                        'status': 'Completed'
                    }

                    transactions_data.append(transaction)

                    # Add transaction items
                    for item in items:
                        item['transaction_id'] = transaction_id
                        transaction_items_data.append(item)

                    transaction_id += 1

            # Progress update
            if day_offset % 30 == 0:
                print(f"  Processed {day_offset}/{num_days} days...")

        # Bulk insert
        print("Inserting transactions...")
        df_trans = pd.DataFrame(transactions_data)
        df_trans.to_sql('transactions', self.conn, if_exists='append', index=False)

        print("Inserting transaction items...")
        df_items = pd.DataFrame(transaction_items_data)
        df_items.to_sql('transaction_items', self.conn, if_exists='append', index=False)

        print("Inserting inventory transactions...")
        df_inv = pd.DataFrame(inventory_transactions_data)
        df_inv.to_sql('inventory_transactions', self.conn, if_exists='append', index=False)

        print(f"✓ Generated {len(transactions_data)} transactions with {len(transaction_items_data)} items")

    def get_seasonal_multiplier(self, date_str):
        """Calculate seasonal multiplier based on festivals"""
        # Check if date is near a festival (±3 days)
        for festival_date in self.festivals.keys():
            festival_dt = datetime.strptime(festival_date, '%Y-%m-%d')
            current_dt = datetime.strptime(date_str, '%Y-%m-%d')
            days_diff = abs((current_dt - festival_dt).days)

            if days_diff == 0:
                return 2.0  # Festival day
            elif days_diff <= 3:
                return 1.5  # Near festival

        # Month-based patterns
        month = int(date_str.split('-')[1])
        if month in [10, 11]:  # Diwali season
            return 1.3
        elif month in [12]:  # Year end
            return 1.2

        return 1.0

    def select_complementary_products(self, num_items):
        """Select products with realistic complementary patterns"""
        selected = []

        # Start with a random anchor product
        anchor = random.choice(self.products)
        selected.append(anchor)

        # Add complementary products
        for _ in range(num_items - 1):
            # 60% chance to pick from same category
            if random.random() < 0.6 and len([p for p in self.products if p['category'] == anchor['category']]) > 1:
                category_products = [p for p in self.products if
                                     p['category'] == anchor['category'] and p not in selected]
                if category_products:
                    selected.append(random.choice(category_products))
            else:
                # Pick random different product
                other_products = [p for p in self.products if p not in selected]
                if other_products:
                    selected.append(random.choice(other_products))

        return selected

    def generate_inventory_snapshots(self):
        """Generate current inventory positions"""
        print("Generating inventory snapshots...")

        inventory_data = []

        for store in self.stores:  # Use ALL stores
            for product in self.products:
                # Calculate quantity based on ABC classification
                if product['abc_classification'] == 'A':
                    qty = random.randint(200, 1000)
                elif product['abc_classification'] == 'B':
                    qty = random.randint(50, 200)
                else:
                    qty = random.randint(10, 50)

                # Add some stockout situations (5% of items)
                if random.random() < 0.05:
                    qty = 0

                allocated = int(qty * random.uniform(0, 0.3))

                inventory = {
                    'product_id': product['product_id'],
                    'store_id': store['store_id'],
                    'warehouse_id': 1,
                    'quantity_on_hand': qty,
                    'quantity_allocated': allocated,
                    'quantity_available': qty - allocated,
                    'last_stock_count_date': (datetime.now() - timedelta(days=random.randint(0, 30))).date(),
                    'last_received_date': (datetime.now() - timedelta(days=random.randint(0, 60))).date(),
                    'last_sold_date': (datetime.now() - timedelta(days=random.randint(0, 7))).date(),
                    'batch_number': f'BATCH{random.randint(1000, 9999)}',
                    'manufacture_date': (datetime.now() - timedelta(days=random.randint(30, 180))).date() if product[
                        'is_perishable'] else None,
                    'expiry_date': (datetime.now() + timedelta(days=random.randint(30, 365))).date() if product[
                        'is_perishable'] else None,
                    'updated_timestamp': datetime.now()
                }
                inventory_data.append(inventory)

        df = pd.DataFrame(inventory_data)
        df.to_sql('inventory', self.conn, if_exists='append', index=False)
        print(f"✓ Generated {len(inventory_data)} inventory records")

    def generate_vendor_performance(self):
        """Generate vendor performance metrics"""
        print("Generating vendor performance data...")

        performance_data = []
        perf_id = 1

        for vendor in self.vendors:
            # Generate monthly performance for last 12 months
            for month_offset in range(12):
                measurement_date = datetime.now() - timedelta(days=30 * month_offset)

                # Vendor quality varies
                base_performance = random.uniform(0.7, 0.98)

                on_time_rate = min(100, base_performance * 100 + random.uniform(-5, 5))
                defect_rate = max(0, (1 - base_performance) * 10 + random.uniform(-2, 2))
                fill_rate = min(100, base_performance * 100 + random.uniform(-3, 3))
                lead_variance = random.uniform(-2, 5)

                # Calculate overall score
                score = (on_time_rate * 0.3 + (100 - defect_rate * 10) * 0.3 + fill_rate * 0.4)

                # Determine status
                if score >= 90:
                    status = 'Green'
                elif score >= 75:
                    status = 'Amber'
                else:
                    status = 'Red'

                performance = {
                    'performance_id': perf_id,
                    'vendor_id': vendor['vendor_id'],
                    'measurement_date': measurement_date.date(),
                    'on_time_delivery_rate': round(on_time_rate, 2),
                    'quality_defect_rate': round(defect_rate, 2),
                    'fill_rate': round(fill_rate, 2),
                    'lead_time_variance_days': round(lead_variance, 2),
                    'total_orders': random.randint(10, 100),
                    'rejected_orders': random.randint(0, 5),
                    'performance_score': round(score, 2),
                    'status': status
                }
                performance_data.append(performance)
                perf_id += 1

        df = pd.DataFrame(performance_data)
        df.to_sql('vendor_performance', self.conn, if_exists='append', index=False)
        print(f"✓ Generated {len(performance_data)} vendor performance records")

    def generate_disconnectivity_events(self):
        """Generate stockout and overstock events"""
        print("Generating disconnectivity events...")

        stockout_data = []
        overstock_data = []

        # Generate stockouts (5% of product-store combinations)
        num_stockouts = int(len(self.products) * len(self.stores) * 0.05)

        for i in range(num_stockouts):
            product = random.choice(self.products)
            store = random.choice(self.stores)  # Use ALL stores

            duration_days = random.randint(1, 10)
            avg_daily_sales = random.uniform(10, 50)
            lost_sales = duration_days * avg_daily_sales
            lost_revenue = lost_sales * product['retail_price']

            stockout = {
                'stockout_id': i + 1,
                'product_id': product['product_id'],
                'store_id': store['store_id'],
                'stockout_date': (datetime.now() - timedelta(days=random.randint(0, 60))).date(),
                'stockout_duration_days': duration_days,
                'estimated_lost_sales': round(lost_sales, 2),
                'estimated_lost_revenue': round(lost_revenue, 2),
                'root_cause': random.choice(
                    ['Vendor Delay', 'Forecast Error', 'Warehouse Allocation', 'Transportation Issue']),
                'resolved_date': (datetime.now() - timedelta(
                    days=random.randint(0, 30))).date() if random.random() < 0.7 else None,
                'status': random.choice(['Resolved', 'Active'])
            }
            stockout_data.append(stockout)

        # Generate overstocks (3% of product-store combinations)
        num_overstocks = int(len(self.products) * len(self.stores) * 0.03)

        for i in range(num_overstocks):
            product = random.choice(self.products)
            store = random.choice(self.stores)  # Use ALL stores

            excess_qty = random.randint(100, 1000)
            carrying_cost = excess_qty * product['cost_price'] * 0.25 / 365 * 30  # Monthly carrying cost
            days_of_supply = random.randint(60, 180)

            overstock = {
                'overstock_id': i + 1,
                'product_id': product['product_id'],
                'store_id': store['store_id'],
                'detection_date': (datetime.now() - timedelta(days=random.randint(0, 30))).date(),
                'excess_quantity': excess_qty,
                'carrying_cost': round(carrying_cost, 2),
                'days_of_supply': days_of_supply,
                'action_taken': random.choice(['Markdown', 'Transfer', 'Return', 'Pending']),
                'status': random.choice(['Active', 'Resolved'])
            }
            overstock_data.append(overstock)

        if stockout_data:
            df_stockout = pd.DataFrame(stockout_data)
            df_stockout.to_sql('stockout_events', self.conn, if_exists='append', index=False)

        if overstock_data:
            df_overstock = pd.DataFrame(overstock_data)
            df_overstock.to_sql('overstock_events', self.conn, if_exists='append', index=False)

        print(f"✓ Generated {len(stockout_data)} stockouts and {len(overstock_data)} overstocks")

    def generate_all_data(self):
        """Generate complete synthetic dataset"""
        print("\n" + "=" * 60)
        print("RETAIL ANALYTICS - SYNTHETIC DATA GENERATION")
        print("=" * 60 + "\n")

        self.initialize_database()
        self.generate_stores()
        self.generate_vendors()
        self.generate_products()
        self.generate_customers()
        self.generate_transactions_with_patterns(num_days=30)  # Last 90 days
        self.generate_inventory_snapshots()
        self.generate_vendor_performance()
        self.generate_disconnectivity_events()

        self.conn.commit()
        print("\n" + "=" * 60)
        print("✓ DATA GENERATION COMPLETE!")
        print("=" * 60 + "\n")

        # Print summary statistics
        self.print_summary()

    def print_summary(self):
        """Print summary statistics"""
        tables = [
            'stores', 'vendors', 'products', 'customers',
            'transactions', 'transaction_items', 'inventory',
            'vendor_performance', 'stockout_events', 'overstock_events'
        ]

        print("\nDatabase Summary:")
        print("-" * 60)

        for table in tables:
            count = self.cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table:25s}: {count:,} records")

        print("-" * 60)

    def close(self):
        """Close database connection"""
        self.conn.close()


if __name__ == "__main__":
    generator = RetailDataGenerator()
    generator.generate_all_data()
    generator.close()