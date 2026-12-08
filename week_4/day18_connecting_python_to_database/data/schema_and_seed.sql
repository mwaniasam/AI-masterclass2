-- Nairobi Wholesale Distributor: Orders Schema and Multi-Month Seed Data
DROP TABLE IF EXISTS orders_enriched;
DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_name TEXT    NOT NULL,
    county        TEXT    NOT NULL,
    product       TEXT    NOT NULL,
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    REAL    NOT NULL CHECK (unit_price > 0),
    order_date    TEXT    NOT NULL,
    status        TEXT    NOT NULL CHECK (status IN ('delivered', 'pending', 'cancelled'))
);

CREATE INDEX IF NOT EXISTS idx_orders_county_date ON orders (county, order_date);

INSERT INTO orders (order_id, customer_name, county, product, quantity, unit_price, order_date, status) VALUES
-- Mombasa
(3001, 'Hassan Traders',       'Mombasa',  'Rice 25kg Bag',               45, 3200, '2026-09-05', 'delivered'),
(3002, 'Swahili Coast Mart',   'Mombasa',  'Cooking Oil 5L Jerrycan',     50, 1350, '2026-09-12', 'delivered'),
(3003, 'Karanja Mart',         'Mombasa',  'Sugar 2kg Bale (10pk)',       25, 2850, '2026-09-21', 'delivered'),
(3004, 'Hassan Traders',       'Mombasa',  'Rice 25kg Bag',               35, 3200, '2026-10-04', 'delivered'),
(3005, 'Pwani Wholesalers',    'Mombasa',  'Maize Flour 2kg Bale (12pk)', 40, 1680, '2026-10-09', 'pending'),
(3006, 'Swahili Coast Mart',   'Mombasa',  'Cooking Oil 5L Jerrycan',     30, 1350, '2026-10-17', 'delivered'),
(3007, 'Karanja Mart',         'Mombasa',  'Bar Soap 1kg Carton (25pc)',  15, 3400, '2026-10-24', 'pending'),
(3008, 'Pwani Wholesalers',    'Mombasa',  'Sugar 2kg Bale (10pk)',       20, 2850, '2026-11-02', 'delivered'),

-- Nairobi
(3009, 'Kamau Stores',         'Nairobi',  'Maize Flour 2kg Bale (12pk)', 60, 1680, '2026-09-06', 'delivered'),
(3010, 'Eastleigh Cash Carry', 'Nairobi',  'Rice 25kg Bag',               30, 3200, '2026-09-14', 'delivered'),
(3011, 'Waweru Ltd',           'Nairobi',  'Cooking Oil 5L Jerrycan',     45, 1350, '2026-09-23', 'delivered'),
(3012, 'Kamau Stores',         'Nairobi',  'Maize Flour 2kg Bale (12pk)', 50, 1680, '2026-10-03', 'delivered'),
(3013, 'Westlands Grocers',    'Nairobi',  'Wheat Flour 2kg Bale (12pk)', 25, 1920, '2026-10-10', 'delivered'),
(3014, 'Eastleigh Cash Carry', 'Nairobi',  'Rice 25kg Bag',               40, 3200, '2026-10-15', 'delivered'),
(3015, 'Gikomba Traders',      'Nairobi',  'Bar Soap 1kg Carton (25pc)',  18, 3400, '2026-10-20', 'pending'),
(3016, 'Waweru Ltd',           'Nairobi',  'Sugar 2kg Bale (10pk)',       30, 2850, '2026-10-28', 'cancelled'),
(3017, 'Kamau Stores',         'Nairobi',  'Cooking Oil 5L Jerrycan',     55, 1350, '2026-11-03', 'delivered'),

-- Kisumu
(3018, 'Otieno Wholesale',     'Kisumu',   'Cooking Oil 5L Jerrycan',     50, 1350, '2026-09-07', 'delivered'),
(3019, 'Owino Trading',        'Kisumu',   'Sugar 2kg Bale (10pk)',       35, 2850, '2026-09-18', 'delivered'),
(3020, 'Ochieng Supplies',     'Kisumu',   'Maize Flour 2kg Bale (12pk)', 70, 1680, '2026-10-06', 'delivered'),
(3021, 'Otieno Wholesale',     'Kisumu',   'Cooking Oil 5L Jerrycan',     40, 1350, '2026-10-13', 'delivered'),
(3022, 'Lakeside Distributors','Kisumu',   'Wheat Flour 2kg Bale (12pk)', 30, 1920, '2026-10-22', 'pending'),
(3023, 'Owino Trading',        'Kisumu',   'Bar Soap 1kg Carton (25pc)',  12, 3400, '2026-11-01', 'delivered'),

-- Nakuru
(3024, 'Njoroge Supplies',     'Nakuru',   'Sugar 2kg Bale (10pk)',       30, 2850, '2026-09-10', 'delivered'),
(3025, 'Rift Valley Traders',  'Nakuru',   'Maize Flour 2kg Bale (12pk)', 55, 1680, '2026-10-08', 'delivered'),
(3026, 'Menengai Mart',        'Nakuru',   'Wheat Flour 2kg Bale (12pk)', 20, 1920, '2026-10-18', 'delivered'),
(3027, 'Njoroge Supplies',     'Nakuru',   'Cooking Oil 5L Jerrycan',     25, 1350, '2026-10-26', 'pending');
