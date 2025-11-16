-- ============================================================================
-- RETAIL DISCONNECTIVITY ANALYSIS SYSTEM - DATABASE SCHEMA
-- Phase 1: Supply Chain | Phase 2: Shopping Zone/POS
-- ============================================================================

-- ============================================================================
-- PHASE 1: SUPPLY CHAIN TABLES
-- ============================================================================

-- Vendor Management
CREATE TABLE IF NOT EXISTS vendors (
    vendor_id INTEGER PRIMARY KEY,
    vendor_name TEXT NOT NULL,
    vendor_type TEXT, -- Manufacturer, Distributor, Wholesaler, Kirana
    contact_person TEXT,
    email TEXT,
    phone TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    payment_terms TEXT,
    lead_time_days INTEGER,
    is_active BOOLEAN DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vendor_performance (
    performance_id INTEGER PRIMARY KEY,
    vendor_id INTEGER,
    measurement_date DATE,
    on_time_delivery_rate REAL, -- Percentage
    quality_defect_rate REAL, -- Percentage
    fill_rate REAL, -- Percentage
    lead_time_variance_days REAL,
    total_orders INTEGER,
    rejected_orders INTEGER,
    performance_score REAL, -- 0-100
    status TEXT, -- Green, Amber, Red
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

-- Product Master
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    sku TEXT UNIQUE NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    department TEXT,
    brand TEXT,
    unit_of_measure TEXT,
    pack_size REAL,
    cost_price REAL,
    retail_price REAL,
    margin_percentage REAL,
    reorder_point INTEGER,
    safety_stock INTEGER,
    minimum_order_quantity INTEGER,
    maximum_stock_level INTEGER,
    lead_time_days INTEGER,
    shelf_life_days INTEGER,
    is_perishable BOOLEAN,
    is_seasonal BOOLEAN,
    halal_certified BOOLEAN,
    vegetarian BOOLEAN,
    weight_kg REAL,
    abc_classification TEXT, -- A, B, C
    xyz_classification TEXT, -- X, Y, Z
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vendor-Product Relationship
CREATE TABLE IF NOT EXISTS vendor_products (
    vendor_product_id INTEGER PRIMARY KEY,
    vendor_id INTEGER,
    product_id INTEGER,
    vendor_sku TEXT,
    cost_price REAL,
    minimum_order_qty INTEGER,
    lead_time_days INTEGER,
    is_preferred_vendor BOOLEAN,
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Purchase Orders
CREATE TABLE IF NOT EXISTS purchase_orders (
    po_id INTEGER PRIMARY KEY,
    po_number TEXT UNIQUE NOT NULL,
    vendor_id INTEGER,
    order_date DATE,
    expected_delivery_date DATE,
    actual_delivery_date DATE,
    total_amount REAL,
    status TEXT, -- Pending, Confirmed, Shipped, Received, Cancelled
    created_by TEXT,
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

CREATE TABLE IF NOT EXISTS purchase_order_lines (
    po_line_id INTEGER PRIMARY KEY,
    po_id INTEGER,
    product_id INTEGER,
    quantity_ordered INTEGER,
    quantity_received INTEGER,
    unit_price REAL,
    line_total REAL,
    FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Inventory Management
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    store_id INTEGER,
    warehouse_id INTEGER,
    quantity_on_hand INTEGER,
    quantity_allocated INTEGER,
    quantity_available INTEGER, -- on_hand - allocated
    last_stock_count_date DATE,
    last_received_date DATE,
    last_sold_date DATE,
    batch_number TEXT,
    manufacture_date DATE,
    expiry_date DATE,
    updated_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

CREATE TABLE IF NOT EXISTS inventory_transactions (
    transaction_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    store_id INTEGER,
    transaction_date TIMESTAMP,
    transaction_type TEXT, -- Receipt, Sale, Transfer, Adjustment, Return
    quantity INTEGER,
    unit_cost REAL,
    reference_document TEXT,
    notes TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- Store/Warehouse Master
CREATE TABLE IF NOT EXISTS stores (
    store_id INTEGER PRIMARY KEY,
    store_code TEXT UNIQUE,
    store_name TEXT,
    store_type TEXT, -- Hypermarket, Supermarket, Express, Mini
    address TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    area_sqft REAL,
    opening_date DATE,
    manager_name TEXT,
    phone TEXT,
    is_active BOOLEAN DEFAULT 1
);

-- Demand Forecasting
CREATE TABLE IF NOT EXISTS demand_forecast (
    forecast_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    store_id INTEGER,
    forecast_date DATE,
    forecast_period TEXT, -- Daily, Weekly, Monthly
    forecasted_quantity INTEGER,
    actual_quantity INTEGER,
    forecast_error REAL,
    forecast_accuracy REAL,
    confidence_lower INTEGER,
    confidence_upper INTEGER,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- ============================================================================
-- PHASE 2: SHOPPING ZONE / POINT OF SALE TABLES
-- ============================================================================

-- Customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    customer_code TEXT UNIQUE,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    date_of_birth DATE,
    gender TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    postal_code TEXT,
    registration_date DATE,
    customer_segment TEXT, -- VIP, Regular, Occasional
    rfm_score TEXT, -- e.g., 555, 454
    total_purchases INTEGER,
    total_spend REAL,
    average_basket_value REAL,
    last_purchase_date DATE,
    churn_probability REAL,
    lifetime_value REAL
);

-- Loyalty Program
CREATE TABLE IF NOT EXISTS loyalty_cards (
    card_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    card_number TEXT UNIQUE,
    tier TEXT, -- Bronze, Silver, Gold, Platinum
    points_balance INTEGER,
    lifetime_points_earned INTEGER,
    points_redeemed INTEGER,
    join_date DATE,
    tier_expiry_date DATE,
    is_active BOOLEAN DEFAULT 1,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS loyalty_transactions (
    loyalty_transaction_id INTEGER PRIMARY KEY,
    card_id INTEGER,
    transaction_date TIMESTAMP,
    transaction_type TEXT, -- Earn, Redeem, Adjust, Expire
    points INTEGER,
    reference_document TEXT,
    description TEXT,
    FOREIGN KEY (card_id) REFERENCES loyalty_cards(card_id)
);

-- Transactions (POS)
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY,
    transaction_number TEXT UNIQUE NOT NULL,
    transaction_date TIMESTAMP,
    store_id INTEGER,
    register_id TEXT,
    cashier_id TEXT,
    customer_id INTEGER,
    transaction_type TEXT, -- Sale, Return, Exchange, Void
    subtotal REAL,
    tax_amount REAL,
    discount_amount REAL,
    total_amount REAL,
    item_count INTEGER,
    payment_method TEXT, -- Cash, Card, UPI, Wallet
    status TEXT, -- Completed, Pending, Cancelled
    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS transaction_items (
    transaction_item_id INTEGER PRIMARY KEY,
    transaction_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    discount_amount REAL,
    tax_amount REAL,
    line_total REAL,
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Promotions
CREATE TABLE IF NOT EXISTS promotions (
    promotion_id INTEGER PRIMARY KEY,
    promotion_code TEXT UNIQUE,
    promotion_name TEXT,
    promotion_type TEXT, -- Percentage, Fixed, BOGO, Bundle
    discount_value REAL,
    start_date DATE,
    end_date DATE,
    minimum_purchase_amount REAL,
    maximum_discount_amount REAL,
    usage_limit_per_customer INTEGER,
    total_usage_limit INTEGER,
    current_usage_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1
);

CREATE TABLE IF NOT EXISTS promotion_products (
    promotion_product_id INTEGER PRIMARY KEY,
    promotion_id INTEGER,
    product_id INTEGER,
    required_quantity INTEGER,
    FOREIGN KEY (promotion_id) REFERENCES promotions(promotion_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS promotion_redemptions (
    redemption_id INTEGER PRIMARY KEY,
    promotion_id INTEGER,
    transaction_id INTEGER,
    customer_id INTEGER,
    redemption_date TIMESTAMP,
    discount_applied REAL,
    FOREIGN KEY (promotion_id) REFERENCES promotions(promotion_id),
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Footfall Tracking
CREATE TABLE IF NOT EXISTS footfall_data (
    footfall_id INTEGER PRIMARY KEY,
    store_id INTEGER,
    measurement_date DATE,
    hour_of_day INTEGER,
    entry_count INTEGER,
    exit_count INTEGER,
    passby_count INTEGER,
    average_dwell_time_minutes REAL,
    conversion_rate REAL,
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- Market Basket Analysis
CREATE TABLE IF NOT EXISTS association_rules (
    rule_id INTEGER PRIMARY KEY,
    antecedent_products TEXT, -- Comma-separated product_ids
    consequent_products TEXT, -- Comma-separated product_ids
    support REAL,
    confidence REAL,
    lift REAL,
    transactions_count INTEGER,
    last_calculated_date DATE
);

-- ============================================================================
-- DISCONNECTIVITY ANALYSIS TABLES
-- ============================================================================

-- Stockout Events
CREATE TABLE IF NOT EXISTS stockout_events (
    stockout_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    store_id INTEGER,
    stockout_date DATE,
    stockout_duration_days INTEGER,
    estimated_lost_sales REAL,
    estimated_lost_revenue REAL,
    root_cause TEXT, -- Vendor Delay, Forecast Error, Warehouse Allocation
    resolved_date DATE,
    status TEXT, -- Active, Resolved
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- Overstock Events
CREATE TABLE IF NOT EXISTS overstock_events (
    overstock_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    store_id INTEGER,
    detection_date DATE,
    excess_quantity INTEGER,
    carrying_cost REAL,
    days_of_supply INTEGER,
    action_taken TEXT, -- Markdown, Transfer, Return
    status TEXT, -- Active, Resolved
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- Daily KPI Summary
CREATE TABLE IF NOT EXISTS daily_kpis (
    kpi_id INTEGER PRIMARY KEY,
    store_id INTEGER,
    kpi_date DATE,
    total_sales REAL,
    total_transactions INTEGER,
    average_basket_value REAL,
    footfall_count INTEGER,
    conversion_rate REAL,
    inventory_turnover REAL,
    stockout_rate REAL,
    gross_margin_percentage REAL,
    labor_cost_percentage REAL,
    overall_health_status TEXT, -- Green, Amber, Red
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_inventory_product_store ON inventory(product_id, store_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_store ON transactions(store_id);
CREATE INDEX IF NOT EXISTS idx_transaction_items_product ON transaction_items(product_id);
CREATE INDEX IF NOT EXISTS idx_vendor_performance_date ON vendor_performance(measurement_date);
CREATE INDEX IF NOT EXISTS idx_purchase_orders_vendor ON purchase_orders(vendor_id);
CREATE INDEX IF NOT EXISTS idx_footfall_store_date ON footfall_data(store_id, measurement_date);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_customers_segment ON customers(customer_segment);