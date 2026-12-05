-- Nairobi Wholesale Distributor: Orders Schema and Seed Data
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

INSERT INTO orders (order_id, customer_name, county, product, quantity, unit_price, order_date, status) VALUES
(1001, 'Hassan Traders',       'Mombasa',  'Rice 25kg Bag',               45, 3200, '2026-10-05', 'delivered'),
(1002, 'Swahili Coast Mart',   'Mombasa',  'Cooking Oil 5L Jerrycan',     50, 1350, '2026-10-07', 'pending'),
(1003, 'Karanja Mart',         'Mombasa',  'Sugar 2kg Bale (10pk)',       25, 2850, '2026-10-12', 'delivered'),
(1004, 'Pwani Wholesalers',    'Mombasa',  'Maize Flour 2kg Bale (12pk)', 30, 1680, '2026-10-19', 'pending'),
(1005, 'Kamau Stores',         'Nairobi',  'Maize Flour 2kg Bale (12pk)', 60, 1680, '2026-10-05', 'delivered'),
(1006, 'Waweru Ltd',           'Nairobi',  'Cooking Oil 5L Jerrycan',     40, 1350, '2026-10-08', 'pending'),
(1007, 'Eastleigh Cash Carry', 'Nairobi',  'Rice 25kg Bag',               35, 3200, '2026-10-10', 'delivered'),
(1008, 'Westlands Grocers',    'Nairobi',  'Wheat Flour 2kg Bale (12pk)', 20, 1920, '2026-10-14', 'delivered'),
(1009, 'Kamau Stores',         'Nairobi',  'Sugar 2kg Bale (10pk)',       15, 2850, '2026-10-20', 'pending'),
(1010, 'Gikomba Traders',      'Nairobi',  'Bar Soap 1kg Carton (25pc)',  12, 3400, '2026-10-22', 'delivered'),
(1011, 'Otieno Wholesale',     'Kisumu',   'Cooking Oil 5L Jerrycan',     45, 1350, '2026-10-06', 'delivered'),
(1012, 'Owino Trading',        'Kisumu',   'Sugar 2kg Bale (10pk)',       40, 2850, '2026-10-09', 'delivered'),
(1013, 'Ochieng Supplies',     'Kisumu',   'Maize Flour 2kg Bale (12pk)', 70, 1680, '2026-10-15', 'pending'),
(1014, 'Lakeside Distributors','Kisumu',   'Wheat Flour 2kg Bale (12pk)', 25, 1920, '2026-10-18', 'delivered'),
(1015, 'Otieno Wholesale',     'Kisumu',   'Bar Soap 1kg Carton (25pc)',  10, 3400, '2026-10-21', 'cancelled'),
(1016, 'Njoroge Supplies',     'Nakuru',   'Sugar 2kg Bale (10pk)',       30, 2850, '2026-10-06', 'pending'),
(1017, 'Rift Valley Traders',  'Nakuru',   'Maize Flour 2kg Bale (12pk)', 55, 1680, '2026-10-11', 'delivered'),
(1018, 'Menengai Mart',        'Nakuru',   'Wheat Flour 2kg Bale (12pk)', 18, 1920, '2026-10-16', 'delivered'),
(1019, 'Njoroge Supplies',     'Nakuru',   'Cooking Oil 5L Jerrycan',     20, 1350, '2026-10-23', 'delivered'),
(1020, 'Kiprono Stores',       'Eldoret',  'Rice 25kg Bag',               28, 3200, '2026-10-07', 'delivered'),
(1021, 'Uasin Gishu Mart',     'Eldoret',  'Maize Flour 2kg Bale (12pk)', 40, 1680, '2026-10-13', 'delivered'),
(1022, 'Kiprono Stores',       'Eldoret',  'Bar Soap 1kg Carton (25pc)',  15, 3400, '2026-10-24', 'pending'),
(1023, 'Mutua Wholesale',      'Machakos', 'Cooking Oil 5L Jerrycan',     25, 1350, '2026-10-17', 'pending'),
(1024, 'Ukambani Retailers',   'Machakos', 'Sugar 2kg Bale (10pk)',       18, 2850, '2026-10-25', 'delivered');
