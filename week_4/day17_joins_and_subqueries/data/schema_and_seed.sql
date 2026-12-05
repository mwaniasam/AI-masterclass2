-- Nairobi Wholesale Distributor: Normalized Customers and Orders Schema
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
    status      TEXT    NOT NULL CHECK (status IN ('delivered', 'pending', 'cancelled'))
);

INSERT INTO customers (customer_id, customer_name, county, account_tier) VALUES
(1,  'Kamau Stores',         'Nairobi', 'gold'),
(2,  'Eastleigh Cash Carry', 'Nairobi', 'silver'),
(3,  'Baraka Distributors',  'Nairobi', 'gold'),
(4,  'Hassan Traders',       'Mombasa', 'gold'),
(5,  'Swahili Coast Mart',   'Mombasa', 'silver'),
(6,  'Karanja Mart',         'Mombasa', 'bronze'),
(7,  'Otieno Wholesale',     'Kisumu',  'gold'),
(8,  'Ochieng Supplies',     'Kisumu',  'silver'),
(9,  'Owino Trading',        'Kisumu',  'bronze'),
(10, 'Njoroge Supplies',     'Nakuru',  'gold'),
(11, 'Rift Valley Traders',  'Nakuru',  'silver'),
(12, 'Kiprono Stores',       'Eldoret', 'silver'),
(13, 'Uasin Gishu Mart',     'Eldoret', 'bronze');

INSERT INTO orders (order_id, customer_id, product, quantity, unit_price, order_date, status) VALUES
-- Kamau Stores (Nairobi, gold - 5 orders)
(2001, 1,  'Maize Flour 2kg Bale (12pk)', 60, 1680, '2026-09-04', 'delivered'),
(2002, 1,  'Sugar 2kg Bale (10pk)',       30, 2850, '2026-09-14', 'delivered'),
(2003, 1,  'Cooking Oil 5L Jerrycan',     45, 1350, '2026-09-25', 'delivered'),
(2004, 1,  'Rice 25kg Bag',               25, 3200, '2026-10-06', 'delivered'),
(2005, 1,  'Wheat Flour 2kg Bale (12pk)', 35, 1920, '2026-10-18', 'pending'),

-- Eastleigh Cash Carry (Nairobi, silver - 2 orders)
(2006, 2,  'Rice 25kg Bag',               40, 3200, '2026-09-19', 'delivered'),
(2007, 2,  'Cooking Oil 5L Jerrycan',     30, 1350, '2026-10-12', 'delivered'),

-- Hassan Traders (Mombasa, gold - 4 orders)
(2008, 4,  'Rice 25kg Bag',               50, 3200, '2026-09-07', 'delivered'),
(2009, 4,  'Sugar 2kg Bale (10pk)',       35, 2850, '2026-09-22', 'delivered'),
(2010, 4,  'Cooking Oil 5L Jerrycan',     40, 1350, '2026-10-05', 'delivered'),
(2011, 4,  'Rice 25kg Bag',               30, 3200, '2026-10-20', 'pending'),

-- Swahili Coast Mart (Mombasa, silver - 2 orders)
(2012, 5,  'Cooking Oil 5L Jerrycan',     50, 1350, '2026-10-07', 'delivered'),
(2013, 5,  'Maize Flour 2kg Bale (12pk)', 25, 1680, '2026-10-19', 'delivered'),

-- Karanja Mart (Mombasa, bronze - 1 order)
(2014, 6,  'Sugar 2kg Bale (10pk)',       20, 2850, '2026-10-12', 'delivered'),

-- Otieno Wholesale (Kisumu, gold - 4 orders)
(2015, 7,  'Cooking Oil 5L Jerrycan',     55, 1350, '2026-09-08', 'delivered'),
(2016, 7,  'Sugar 2kg Bale (10pk)',       45, 2850, '2026-09-24', 'delivered'),
(2017, 7,  'Maize Flour 2kg Bale (12pk)', 65, 1680, '2026-10-09', 'delivered'),
(2018, 7,  'Bar Soap 1kg Carton (25pc)',  20, 3400, '2026-10-21', 'delivered'),

-- Ochieng Supplies (Kisumu, silver - 4 orders, 1 cancelled)
(2019, 8,  'Maize Flour 2kg Bale (12pk)', 70, 1680, '2026-09-11', 'delivered'),
(2020, 8,  'Wheat Flour 2kg Bale (12pk)', 30, 1920, '2026-09-28', 'delivered'),
(2021, 8,  'Cooking Oil 5L Jerrycan',     35, 1350, '2026-10-15', 'pending'),
(2022, 8,  'Bar Soap 1kg Carton (25pc)',  15, 3400, '2026-10-22', 'cancelled'),

-- Owino Trading (Kisumu, bronze - 1 order)
(2023, 9,  'Sugar 2kg Bale (10pk)',       25, 2850, '2026-10-10', 'delivered'),

-- Njoroge Supplies (Nakuru, gold - 4 orders)
(2024, 10, 'Sugar 2kg Bale (10pk)',       40, 2850, '2026-09-12', 'delivered'),
(2025, 10, 'Maize Flour 2kg Bale (12pk)', 50, 1680, '2026-09-27', 'delivered'),
(2026, 10, 'Cooking Oil 5L Jerrycan',     30, 1350, '2026-10-08', 'delivered'),
(2027, 10, 'Rice 25kg Bag',               20, 3200, '2026-10-23', 'pending'),

-- Rift Valley Traders (Nakuru, silver - 2 orders)
(2028, 11, 'Maize Flour 2kg Bale (12pk)', 55, 1680, '2026-10-11', 'delivered'),
(2029, 11, 'Wheat Flour 2kg Bale (12pk)', 20, 1920, '2026-10-17', 'delivered'),

-- Kiprono Stores (Eldoret, silver - 3 orders)
(2030, 12, 'Rice 25kg Bag',               28, 3200, '2026-09-16', 'delivered'),
(2031, 12, 'Bar Soap 1kg Carton (25pc)',  18, 3400, '2026-10-04', 'delivered'),
(2032, 12, 'Cooking Oil 5L Jerrycan',     25, 1350, '2026-10-24', 'pending'),

-- Uasin Gishu Mart (Eldoret, bronze - 1 order)
(2033, 13, 'Maize Flour 2kg Bale (12pk)', 40, 1680, '2026-10-13', 'delivered');
