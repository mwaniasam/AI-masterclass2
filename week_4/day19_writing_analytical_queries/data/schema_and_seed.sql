-- Nairobi Wholesale Distributor: CFO Trend & Analytical Queries Schema
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    customer_name TEXT    NOT NULL UNIQUE,
    county        TEXT    NOT NULL,
    account_tier  TEXT    NOT NULL CHECK (account_tier IN ('gold', 'silver', 'bronze'))
);

CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    product     TEXT    NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  REAL    NOT NULL CHECK (unit_price > 0),
    order_date  TEXT    NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('completed', 'pending', 'cancelled'))
);

INSERT INTO customers (customer_id, customer_name, county, account_tier) VALUES
(1,  'Hassan Traders',       'Mombasa', 'gold'),
(2,  'Swahili Coast Mart',   'Mombasa', 'silver'),
(3,  'Kamau Stores',         'Nairobi', 'gold'),
(4,  'Eastleigh Cash Carry', 'Nairobi', 'silver'),
(5,  'Waweru Ltd',           'Nairobi', 'bronze'),
(6,  'Otieno Wholesale',     'Kisumu',  'gold'),
(7,  'Ochieng Supplies',     'Kisumu',  'silver'),
(8,  'Njoroge Supplies',     'Nakuru',  'gold'),
(9,  'Rift Valley Traders',  'Nakuru',  'silver'),
(10, 'Kiprono Stores',       'Eldoret', 'silver');

INSERT INTO orders (order_id, customer_id, product, quantity, unit_price, order_date, status) VALUES
-- Hassan Traders (Mombasa, gold): 3 consecutive MoM increases (Jul -> Aug -> Sep -> Oct)
(4001, 1,  'Rice 25kg Bag',               20, 3200, '2026-07-08', 'completed'),  -- 64,000
(4002, 1,  'Sugar 2kg Bale (10pk)',       30, 2850, '2026-08-10', 'completed'),  -- 85,500
(4003, 1,  'Rice 25kg Bag',               35, 3200, '2026-09-12', 'completed'),  -- 112,000
(4004, 1,  'Rice 25kg Bag',               45, 3200, '2026-10-15', 'completed'),  -- 144,000

-- Swahili Coast Mart (Mombasa, silver): mixed statuses
(4005, 2,  'Cooking Oil 5L Jerrycan',     40, 1350, '2026-08-14', 'completed'),  -- 54,000
(4006, 2,  'Maize Flour 2kg Bale (12pk)', 30, 1680, '2026-09-18', 'pending'),    -- 50,400
(4007, 2,  'Cooking Oil 5L Jerrycan',     25, 1350, '2026-10-22', 'cancelled'),  -- 33,750

-- Kamau Stores (Nairobi, gold): 2 consecutive MoM increases (Jul -> Aug -> Sep), slight dip Oct
(4008, 3,  'Maize Flour 2kg Bale (12pk)', 30, 1680, '2026-07-06', 'completed'),  -- 50,400
(4009, 3,  'Cooking Oil 5L Jerrycan',     50, 1350, '2026-08-11', 'completed'),  -- 67,500
(4010, 3,  'Rice 25kg Bag',               30, 3200, '2026-09-15', 'completed'),  -- 96,000
(4011, 3,  'Maize Flour 2kg Bale (12pk)', 50, 1680, '2026-10-18', 'pending'),    -- 84,000

-- Eastleigh Cash Carry (Nairobi, silver)
(4012, 4,  'Rice 25kg Bag',               25, 3200, '2026-07-20', 'completed'),  -- 80,000
(4013, 4,  'Wheat Flour 2kg Bale (12pk)', 35, 1920, '2026-09-05', 'completed'),  -- 67,200
(4014, 4,  'Bar Soap 1kg Carton (25pc)',  20, 3400, '2026-10-20', 'completed'),  -- 68,000

-- Waweru Ltd (Nairobi, bronze)
(4015, 5,  'Sugar 2kg Bale (10pk)',       15, 2850, '2026-08-22', 'cancelled'),  -- 42,750
(4016, 5,  'Cooking Oil 5L Jerrycan',     30, 1350, '2026-10-09', 'pending'),    -- 40,500

-- Otieno Wholesale (Kisumu, gold): 2 consecutive MoM increases (Aug -> Sep -> Oct)
(4017, 6,  'Rice 25kg Bag',               25, 3200, '2026-07-14', 'completed'),  -- 80,000
(4018, 6,  'Cooking Oil 5L Jerrycan',     45, 1350, '2026-08-16', 'completed'),  -- 60,750
(4019, 6,  'Sugar 2kg Bale (10pk)',       25, 2850, '2026-09-19', 'completed'),  -- 71,250
(4020, 6,  'Maize Flour 2kg Bale (12pk)', 55, 1680, '2026-10-21', 'completed'),  -- 92,400

-- Ochieng Supplies (Kisumu, silver)
(4021, 7,  'Maize Flour 2kg Bale (12pk)', 40, 1680, '2026-08-09', 'completed'),  -- 67,200
(4022, 7,  'Bar Soap 1kg Carton (25pc)',  15, 3400, '2026-09-25', 'cancelled'),  -- 51,000
(4023, 7,  'Cooking Oil 5L Jerrycan',     35, 1350, '2026-10-25', 'pending'),    -- 47,250

-- Njoroge Supplies (Nakuru, gold): non-consecutive increase
(4024, 8,  'Maize Flour 2kg Bale (12pk)', 25, 1680, '2026-07-18', 'completed'),  -- 42,000
(4025, 8,  'Cooking Oil 5L Jerrycan',     40, 1350, '2026-08-21', 'completed'),  -- 54,000
(4026, 8,  'Wheat Flour 2kg Bale (12pk)', 25, 1920, '2026-09-22', 'cancelled'),  -- 48,000
(4027, 8,  'Maize Flour 2kg Bale (12pk)', 40, 1680, '2026-10-24', 'pending'),    -- 67,200

-- Rift Valley Traders (Nakuru, silver)
(4028, 9,  'Sugar 2kg Bale (10pk)',       20, 2850, '2026-09-10', 'completed'),  -- 57,000
(4029, 9,  'Wheat Flour 2kg Bale (12pk)', 30, 1920, '2026-10-12', 'completed'),  -- 57,600

-- Kiprono Stores (Eldoret, silver)
(4030, 10, 'Wheat Flour 2kg Bale (12pk)', 20, 1920, '2026-08-05', 'completed'),  -- 38,400
(4031, 10, 'Cooking Oil 5L Jerrycan',     25, 1350, '2026-09-09', 'pending'),    -- 33,750
(4032, 10, 'Bar Soap 1kg Carton (25pc)',  15, 3400, '2026-10-14', 'completed');  -- 51,000
