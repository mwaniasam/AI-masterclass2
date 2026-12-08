-- Kisumu Fish Market Association: 3-Month Digital Sales Records (Jul-Sep 2026)
DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    transaction_id INTEGER PRIMARY KEY,
    vendor_name    TEXT    NOT NULL,
    fish_type      TEXT    NOT NULL,
    kg_sold        REAL    NOT NULL CHECK (kg_sold > 0),
    price_per_kg   REAL    NOT NULL CHECK (price_per_kg > 0),
    sale_date      TEXT    NOT NULL,
    buyer_type     TEXT    NOT NULL CHECK (buyer_type IN ('retail', 'wholesale'))
);

CREATE INDEX IF NOT EXISTS idx_tx_vendor     ON transactions (vendor_name);
CREATE INDEX IF NOT EXISTS idx_tx_buyer_type ON transactions (buyer_type);
CREATE INDEX IF NOT EXISTS idx_tx_sale_date  ON transactions (sale_date);

INSERT INTO transactions (transaction_id, vendor_name, fish_type, kg_sold, price_per_kg, sale_date, buyer_type) VALUES
-- July 2026 (18 transactions)
(1,  'Achieng Fish Depot',      'Nile Perch', 85.0,  430, '2026-07-02', 'wholesale'),
(2,  'Odhiambo Catch Traders',  'Tilapia',    22.0,  460, '2026-07-03', 'retail'),
(3,  'Anyango Fresh Fisheries', 'Nile Perch', 60.0,  420, '2026-07-05', 'wholesale'),
(4,  'Dunga Beach Co-op',       'Omena',      90.0,  210, '2026-07-06', 'wholesale'),
(5,  'Kibuye Nile Traders',     'Tilapia',    18.0,  450, '2026-07-08', 'retail'),
(6,  'Nyabera Tilapia Hub',     'Tilapia',    50.0,  360, '2026-07-10', 'wholesale'),
(7,  'Ouma Lakefront Supplies', 'Catfish',    45.0,  280, '2026-07-11', 'wholesale'),
(8,  'Winam Bay Fishmongers',   'Omena',      25.0,  290, '2026-07-13', 'retail'),
(9,  'Achieng Fish Depot',      'Tilapia',    24.0,  475, '2026-07-15', 'retail'),
(10, 'Odhiambo Catch Traders',  'Nile Perch', 70.0,  425, '2026-07-16', 'wholesale'),
(11, 'Anyango Fresh Fisheries', 'Tilapia',    20.0,  465, '2026-07-18', 'retail'),
(12, 'Dunga Beach Co-op',       'Catfish',    16.0,  360, '2026-07-20', 'retail'),
(13, 'Kibuye Nile Traders',     'Nile Perch', 15.0,  520, '2026-07-22', 'retail'),
(14, 'Ouma Lakefront Supplies', 'Omena',      65.0,  215, '2026-07-24', 'wholesale'),
(15, 'Nyabera Tilapia Hub',     'Tilapia',    19.0,  455, '2026-07-25', 'retail'),
(16, 'Winam Bay Fishmongers',   'Catfish',    40.0,  275, '2026-07-27', 'wholesale'),
(17, 'Achieng Fish Depot',      'Nile Perch', 95.0,  435, '2026-07-29', 'wholesale'),
(18, 'Anyango Fresh Fisheries', 'Omena',      30.0,  285, '2026-07-31', 'retail'),

-- August 2026 (20 transactions)
(19, 'Achieng Fish Depot',      'Nile Perch', 100.0, 440, '2026-08-02', 'wholesale'),
(20, 'Odhiambo Catch Traders',  'Nile Perch', 80.0,  430, '2026-08-04', 'wholesale'),
(21, 'Anyango Fresh Fisheries', 'Tilapia',    65.0,  375, '2026-08-05', 'wholesale'),
(22, 'Dunga Beach Co-op',       'Tilapia',    25.0,  470, '2026-08-07', 'retail'),
(23, 'Kibuye Nile Traders',     'Catfish',    50.0,  290, '2026-08-09', 'wholesale'),
(24, 'Nyabera Tilapia Hub',     'Tilapia',    26.0,  465, '2026-08-10', 'retail'),
(25, 'Ouma Lakefront Supplies', 'Nile Perch', 55.0,  425, '2026-08-12', 'wholesale'),
(26, 'Winam Bay Fishmongers',   'Omena',      85.0,  220, '2026-08-14', 'wholesale'),
(27, 'Achieng Fish Depot',      'Tilapia',    28.0,  480, '2026-08-15', 'retail'),
(28, 'Odhiambo Catch Traders',  'Tilapia',    60.0,  370, '2026-08-17', 'wholesale'),
(29, 'Anyango Fresh Fisheries', 'Nile Perch', 75.0,  435, '2026-08-19', 'wholesale'),
(30, 'Dunga Beach Co-op',       'Omena',      32.0,  300, '2026-08-21', 'retail'),
(31, 'Kibuye Nile Traders',     'Nile Perch', 20.0,  535, '2026-08-22', 'retail'),
(32, 'Nyabera Tilapia Hub',     'Tilapia',    70.0,  365, '2026-08-24', 'wholesale'),
(33, 'Ouma Lakefront Supplies', 'Catfish',    22.0,  375, '2026-08-25', 'retail'),
(34, 'Winam Bay Fishmongers',   'Tilapia',    18.0,  460, '2026-08-27', 'retail'),
(35, 'Achieng Fish Depot',      'Nile Perch', 110.0, 445, '2026-08-28', 'wholesale'),
(36, 'Odhiambo Catch Traders',  'Catfish',    55.0,  285, '2026-08-29', 'wholesale'),
(37, 'Anyango Fresh Fisheries', 'Tilapia',    24.0,  475, '2026-08-30', 'retail'),
(38, 'Dunga Beach Co-op',       'Nile Perch', 50.0,  420, '2026-08-31', 'wholesale'),

-- September 2026 (22 transactions)
(39, 'Achieng Fish Depot',      'Nile Perch', 120.0, 450, '2026-09-02', 'wholesale'),
(40, 'Odhiambo Catch Traders',  'Nile Perch', 95.0,  440, '2026-09-03', 'wholesale'),
(41, 'Anyango Fresh Fisheries', 'Nile Perch', 85.0,  445, '2026-09-05', 'wholesale'),
(42, 'Dunga Beach Co-op',       'Tilapia',    75.0,  380, '2026-09-06', 'wholesale'),
(43, 'Kibuye Nile Traders',     'Tilapia',    28.0,  485, '2026-09-08', 'retail'),
(44, 'Nyabera Tilapia Hub',     'Tilapia',    80.0,  375, '2026-09-09', 'wholesale'),
(45, 'Ouma Lakefront Supplies', 'Omena',      110.0, 225, '2026-09-11', 'wholesale'),
(46, 'Winam Bay Fishmongers',   'Catfish',    24.0,  385, '2026-09-12', 'retail'),
(47, 'Achieng Fish Depot',      'Tilapia',    30.0,  490, '2026-09-14', 'retail'),
(48, 'Odhiambo Catch Traders',  'Tilapia',    70.0,  385, '2026-09-15', 'wholesale'),
(49, 'Anyango Fresh Fisheries', 'Tilapia',    26.0,  485, '2026-09-17', 'retail'),
(50, 'Dunga Beach Co-op',       'Nile Perch', 65.0,  435, '2026-09-18', 'wholesale'),
(51, 'Kibuye Nile Traders',     'Nile Perch', 22.0,  550, '2026-09-20', 'retail'),
(52, 'Nyabera Tilapia Hub',     'Omena',      35.0,  310, '2026-09-21', 'retail'),
(53, 'Ouma Lakefront Supplies', 'Nile Perch', 60.0,  430, '2026-09-23', 'wholesale'),
(54, 'Winam Bay Fishmongers',   'Tilapia',    55.0,  375, '2026-09-24', 'wholesale'),
(55, 'Achieng Fish Depot',      'Nile Perch', 115.0, 450, '2026-09-26', 'wholesale'),
(56, 'Odhiambo Catch Traders',  'Nile Perch', 85.0,  445, '2026-09-27', 'wholesale'),
(57, 'Anyango Fresh Fisheries', 'Tilapia',    70.0,  385, '2026-09-28', 'wholesale'),
(58, 'Dunga Beach Co-op',       'Catfish',    60.0,  300, '2026-09-29', 'wholesale'),
(59, 'Kibuye Nile Traders',     'Tilapia',    25.0,  480, '2026-09-29', 'retail'),
(60, 'Nyabera Tilapia Hub',     'Nile Perch', 18.0,  545, '2026-09-30', 'retail');
