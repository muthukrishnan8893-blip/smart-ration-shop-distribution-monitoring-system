-- ============================================================
--  Smart Ration Shop Distribution Monitoring System
--  Database Schema
--  Created: 2026
-- ============================================================

CREATE DATABASE IF NOT EXISTS smart_ration_db;
USE smart_ration_db;

-- ============================================================
-- TABLE: Admin
-- Stores admin login credentials
-- ============================================================
CREATE TABLE IF NOT EXISTS Admin (
    admin_id    INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE: Shop
-- Ration shops managed by admin
-- ============================================================
CREATE TABLE IF NOT EXISTS Shop (
    shop_id     INT AUTO_INCREMENT PRIMARY KEY,
    shop_name   VARCHAR(100) NOT NULL,
    location    VARCHAR(200) NOT NULL,
    contact_no  VARCHAR(15)  NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE: Staff
-- Shop staff accounts linked to a shop
-- ============================================================
CREATE TABLE IF NOT EXISTS Staff (
    staff_id    INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    role        VARCHAR(50)  NOT NULL DEFAULT 'Staff',
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    shop_id     INT NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (shop_id) REFERENCES Shop(shop_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE: RationCard
-- Ration cards for household holders
-- ============================================================
CREATE TABLE IF NOT EXISTS RationCard (
    card_id     INT AUTO_INCREMENT PRIMARY KEY,
    card_number VARCHAR(20)  NOT NULL UNIQUE,
    holder_name VARCHAR(100) NOT NULL,
    address     VARCHAR(300) NOT NULL,
    phone       VARCHAR(15)  NOT NULL,
    card_type   ENUM('APL','BPL','AAY') NOT NULL DEFAULT 'APL',
    issue_date  DATE         NOT NULL,
    status      ENUM('Active','Inactive','Suspended') NOT NULL DEFAULT 'Active',
    shop_id     INT NOT NULL,
    password    VARCHAR(255) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (shop_id) REFERENCES Shop(shop_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE: FamilyMember
-- Members linked to a ration card
-- ============================================================
CREATE TABLE IF NOT EXISTS FamilyMember (
    member_id   INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    age         INT          NOT NULL,
    gender      ENUM('Male','Female','Other') NOT NULL,
    relation    VARCHAR(50)  NOT NULL,
    card_id     INT NOT NULL,
    FOREIGN KEY (card_id) REFERENCES RationCard(card_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE: Stock
-- Stock items per shop
-- ============================================================
CREATE TABLE IF NOT EXISTS Stock (
    stock_id      INT AUTO_INCREMENT PRIMARY KEY,
    item_name     VARCHAR(100) NOT NULL,
    quantity      DECIMAL(10,2) NOT NULL DEFAULT 0,
    unit          VARCHAR(20)  NOT NULL DEFAULT 'kg',
    min_threshold DECIMAL(10,2) NOT NULL DEFAULT 50,
    last_updated  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    shop_id       INT NOT NULL,
    FOREIGN KEY (shop_id) REFERENCES Shop(shop_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE: Distribution
-- Records each distribution transaction
-- ============================================================
CREATE TABLE IF NOT EXISTS Distribution (
    distribution_id     INT AUTO_INCREMENT PRIMARY KEY,
    card_id             INT NOT NULL,
    stock_id            INT NOT NULL,
    staff_id            INT NOT NULL,
    quantity_distributed DECIMAL(10,2) NOT NULL,
    date                DATE NOT NULL,
    month               INT  NOT NULL,
    year                INT  NOT NULL,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (card_id)   REFERENCES RationCard(card_id)  ON DELETE CASCADE,
    FOREIGN KEY (stock_id)  REFERENCES Stock(stock_id)      ON DELETE CASCADE,
    FOREIGN KEY (staff_id)  REFERENCES Staff(staff_id)      ON DELETE CASCADE
);

-- ============================================================
-- TABLE: Complaint
-- Complaints raised by ration card holders
-- ============================================================
CREATE TABLE IF NOT EXISTS Complaint (
    complaint_id  INT AUTO_INCREMENT PRIMARY KEY,
    card_id       INT NOT NULL,
    description   TEXT NOT NULL,
    date          DATE NOT NULL,
    status        ENUM('Pending','In Progress','Resolved','Rejected') NOT NULL DEFAULT 'Pending',
    admin_remark  TEXT,
    updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (card_id) REFERENCES RationCard(card_id) ON DELETE CASCADE
);

-- ============================================================
-- SEED DATA: Default Admin
-- Password: admin123  (stored as hash in app; plain here for reference)
-- ============================================================
INSERT INTO Admin (name, username, password) VALUES
('Super Admin', 'admin', 'pbkdf2:sha256:260000$placeholder$hash_replaced_by_app');

-- ============================================================
-- SEED DATA: Shops (3 zone shops + 38 Tamil Nadu Districts)
-- ============================================================
INSERT INTO Shop (shop_name, location, contact_no) VALUES
('Central Ration Shop',                  'MG Road, Chennai',                        '9876543210'),
('East Zone Shop',                       'Anna Nagar, Chennai',                     '9876543211'),
('West Zone Shop',                       'Velachery, Chennai',                      '9876543212'),
('Chennai District Ration Shop',         'Rajaji Salai, Chennai',                   '9444100001'),
('Coimbatore District Ration Shop',      'DB Road, Coimbatore',                     '9444100002'),
('Madurai District Ration Shop',         'Anna Nagar, Madurai',                     '9444100003'),
('Tiruchirappalli District Ration Shop', 'Williams Road, Trichy',                   '9444100004'),
('Salem District Ration Shop',           'Omalur Road, Salem',                      '9444100005'),
('Tirunelveli District Ration Shop',     'Palayamkottai Road, Tirunelveli',         '9444100006'),
('Tiruppur District Ration Shop',        'Avinashi Road, Tiruppur',                 '9444100007'),
('Vellore District Ration Shop',         'Katpadi Road, Vellore',                   '9444100008'),
('Erode District Ration Shop',           'Perundurai Road, Erode',                  '9444100009'),
('Thoothukudi District Ration Shop',     'Millerpuram, Thoothukudi',                '9444100010'),
('Dindigul District Ration Shop',        'Palani Road, Dindigul',                   '9444100011'),
('Thanjavur District Ration Shop',       'Hospital Road, Thanjavur',                '9444100012'),
('Ranipet District Ration Shop',         'Arcot Road, Ranipet',                     '9444100013'),
('Sivaganga District Ration Shop',       'Manamadurai Road, Sivaganga',             '9444100014'),
('Virudhunagar District Ration Shop',    'Satur Road, Virudhunagar',                '9444100015'),
('Nagapattinam District Ration Shop',    'Beach Road, Nagapattinam',                '9444100016'),
('Kanyakumari District Ration Shop',     'Nagercoil Main Road, Kanyakumari',        '9444100017'),
('Dharmapuri District Ration Shop',      'Pennagaram Road, Dharmapuri',             '9444100018'),
('Krishnagiri District Ration Shop',     'Hosur Road, Krishnagiri',                 '9444100019'),
('Namakkal District Ration Shop',        'Tiruchengode Road, Namakkal',             '9444100020'),
('Perambalur District Ration Shop',      'Trichy Road, Perambalur',                 '9444100021'),
('Cuddalore District Ration Shop',       'Cuddalore Port Road, Cuddalore',          '9444100022'),
('Villupuram District Ration Shop',      'Gingi Road, Villupuram',                  '9444100023'),
('Kallakurichi District Ration Shop',    'Chinna Salem Road, Kallakurichi',         '9444100024'),
('Ariyalur District Ration Shop',        'Jayankondam Road, Ariyalur',              '9444100025'),
('Karur District Ration Shop',           'Trichy Road, Karur',                      '9444100026'),
('Pudukkottai District Ration Shop',     'Aranthangi Road, Pudukkottai',            '9444100027'),
('Ramanathapuram District Ration Shop',  'Madurai Road, Ramanathapuram',            '9444100028'),
('Theni District Ration Shop',           'Periyakulam Road, Theni',                 '9444100029'),
('The Nilgiris District Ration Shop',    'Charring Cross, Ooty, The Nilgiris',      '9444100030'),
('Tiruvallur District Ration Shop',      'Chennai-Kolkata Highway, Tiruvallur',     '9444100031'),
('Kancheepuram District Ration Shop',    'Gandhi Road, Kancheepuram',               '9444100032'),
('Chengalpattu District Ration Shop',    'GST Road, Chengalpattu',                  '9444100033'),
('Tiruvannamalai District Ration Shop',  'Vellore Road, Tiruvannamalai',            '9444100034'),
('Tiruvarur District Ration Shop',       'Nagapattinam Road, Tiruvarur',            '9444100035'),
('Mayiladuthurai District Ration Shop',  'Sirkazhi Road, Mayiladuthurai',           '9444100036'),
('Tenkasi District Ration Shop',         'Courtallam Road, Tenkasi',                '9444100037'),
('Tirupattur District Ration Shop',      'Vaniyambadi Road, Tirupattur',            '9444100038');

-- ============================================================
-- SEED DATA: Stock (all 41 shops × 5 items)
-- ============================================================
INSERT INTO Stock (item_name, quantity, unit, min_threshold, shop_id) VALUES
('Rice',      500.00, 'kg',  100, 1),
('Wheat',     300.00, 'kg',  80,  1),
('Sugar',     150.00, 'kg',  40,  1),
('Kerosene',  200.00, 'ltr', 50,  1),
('Dal',       100.00, 'kg',  30,  1),
('Rice',      400.00, 'kg',  100, 2),
('Wheat',     250.00, 'kg',  80,  2),
('Sugar',     120.00, 'kg',  40,  2),
('Kerosene',  180.00, 'ltr', 50,  2),
('Dal',        90.00, 'kg',  30,  2),
('Rice',      350.00, 'kg',  100, 3),
('Wheat',     200.00, 'kg',  80,  3),
('Sugar',     100.00, 'kg',  40,  3),
('Kerosene',  160.00, 'ltr', 50,  3),
('Dal',        80.00, 'kg',  30,  3),
('Rice',      320.00, 'kg',  80,  4),
('Wheat',     210.00, 'kg',  60,  4),
('Sugar',     105.00, 'kg',  30,  4),
('Kerosene',  155.00, 'ltr', 40,  4),
('Dal',        85.00, 'kg',  25,  4),
('Rice',      480.00, 'kg',  80,  5),
('Wheat',     280.00, 'kg',  60,  5),
('Sugar',     130.00, 'kg',  30,  5),
('Kerosene',  170.00, 'ltr', 40,  5),
('Dal',        95.00, 'kg',  25,  5),
('Rice',      410.00, 'kg',  80,  6),
('Wheat',     240.00, 'kg',  60,  6),
('Sugar',     115.00, 'kg',  30,  6),
('Kerosene',  165.00, 'ltr', 40,  6),
('Dal',        88.00, 'kg',  25,  6),
('Rice',      370.00, 'kg',  80,  7),
('Wheat',     220.00, 'kg',  60,  7),
('Sugar',     110.00, 'kg',  30,  7),
('Kerosene',  158.00, 'ltr', 40,  7),
('Dal',        82.00, 'kg',  25,  7),
('Rice',      340.00, 'kg',  80,  8),
('Wheat',     195.00, 'kg',  60,  8),
('Sugar',      98.00, 'kg',  30,  8),
('Kerosene',  145.00, 'ltr', 40,  8),
('Dal',        78.00, 'kg',  25,  8),
('Rice',      390.00, 'kg',  80,  9),
('Wheat',     230.00, 'kg',  60,  9),
('Sugar',     112.00, 'kg',  30,  9),
('Kerosene',  162.00, 'ltr', 40,  9),
('Dal',        92.00, 'kg',  25,  9),
('Rice',      310.00, 'kg',  80, 10),
('Wheat',     185.00, 'kg',  60, 10),
('Sugar',      95.00, 'kg',  30, 10),
('Kerosene',  140.00, 'ltr', 40, 10),
('Dal',        75.00, 'kg',  25, 10),
('Rice',      360.00, 'kg',  80, 11),
('Wheat',     215.00, 'kg',  60, 11),
('Sugar',     108.00, 'kg',  30, 11),
('Kerosene',  153.00, 'ltr', 40, 11),
('Dal',        83.00, 'kg',  25, 11),
('Rice',      430.00, 'kg',  80, 12),
('Wheat',     255.00, 'kg',  60, 12),
('Sugar',     125.00, 'kg',  30, 12),
('Kerosene',  168.00, 'ltr', 40, 12),
('Dal',        93.00, 'kg',  25, 12),
('Rice',      295.00, 'kg',  80, 13),
('Wheat',     178.00, 'kg',  60, 13),
('Sugar',      92.00, 'kg',  30, 13),
('Kerosene',  138.00, 'ltr', 40, 13),
('Dal',        72.00, 'kg',  25, 13),
('Rice',      285.00, 'kg',  80, 14),
('Wheat',     172.00, 'kg',  60, 14),
('Sugar',      90.00, 'kg',  30, 14),
('Kerosene',  135.00, 'ltr', 40, 14),
('Dal',        70.00, 'kg',  25, 14),
('Rice',      315.00, 'kg',  80, 15),
('Wheat',     188.00, 'kg',  60, 15),
('Sugar',      96.00, 'kg',  30, 15),
('Kerosene',  142.00, 'ltr', 40, 15),
('Dal',        76.00, 'kg',  25, 15),
('Rice',      270.00, 'kg',  80, 16),
('Wheat',     165.00, 'kg',  60, 16),
('Sugar',      88.00, 'kg',  30, 16),
('Kerosene',  130.00, 'ltr', 40, 16),
('Dal',        68.00, 'kg',  25, 16),
('Rice',      260.00, 'kg',  80, 17),
('Wheat',     158.00, 'kg',  60, 17),
('Sugar',      85.00, 'kg',  30, 17),
('Kerosene',  128.00, 'ltr', 40, 17),
('Dal',        65.00, 'kg',  25, 17),
('Rice',      300.00, 'kg',  80, 18),
('Wheat',     182.00, 'kg',  60, 18),
('Sugar',      93.00, 'kg',  30, 18),
('Kerosene',  140.00, 'ltr', 40, 18),
('Dal',        73.00, 'kg',  25, 18),
('Rice',      325.00, 'kg',  80, 19),
('Wheat',     192.00, 'kg',  60, 19),
('Sugar',      97.00, 'kg',  30, 19),
('Kerosene',  144.00, 'ltr', 40, 19),
('Dal',        77.00, 'kg',  25, 19),
('Rice',      345.00, 'kg',  80, 20),
('Wheat',     205.00, 'kg',  60, 20),
('Sugar',     103.00, 'kg',  30, 20),
('Kerosene',  150.00, 'ltr', 40, 20),
('Dal',        81.00, 'kg',  25, 20),
('Rice',      255.00, 'kg',  80, 21),
('Wheat',     155.00, 'kg',  60, 21),
('Sugar',      82.00, 'kg',  30, 21),
('Kerosene',  125.00, 'ltr', 40, 21),
('Dal',        63.00, 'kg',  25, 21),
('Rice',      380.00, 'kg',  80, 22),
('Wheat',     225.00, 'kg',  60, 22),
('Sugar',     113.00, 'kg',  30, 22),
('Kerosene',  160.00, 'ltr', 40, 22),
('Dal',        89.00, 'kg',  25, 22),
('Rice',      335.00, 'kg',  80, 23),
('Wheat',     198.00, 'kg',  60, 23),
('Sugar',      99.00, 'kg',  30, 23),
('Kerosene',  147.00, 'ltr', 40, 23),
('Dal',        79.00, 'kg',  25, 23),
('Rice',      275.00, 'kg',  80, 24),
('Wheat',     168.00, 'kg',  60, 24),
('Sugar',      89.00, 'kg',  30, 24),
('Kerosene',  133.00, 'ltr', 40, 24),
('Dal',        69.00, 'kg',  25, 24),
('Rice',      265.00, 'kg',  80, 25),
('Wheat',     162.00, 'kg',  60, 25),
('Sugar',      86.00, 'kg',  30, 25),
('Kerosene',  130.00, 'ltr', 40, 25),
('Dal',        66.00, 'kg',  25, 25),
('Rice',      305.00, 'kg',  80, 26),
('Wheat',     185.00, 'kg',  60, 26),
('Sugar',      94.00, 'kg',  30, 26),
('Kerosene',  142.00, 'ltr', 40, 26),
('Dal',        74.00, 'kg',  25, 26),
('Rice',      280.00, 'kg',  80, 27),
('Wheat',     170.00, 'kg',  60, 27),
('Sugar',      91.00, 'kg',  30, 27),
('Kerosene',  136.00, 'ltr', 40, 27),
('Dal',        71.00, 'kg',  25, 27),
('Rice',      250.00, 'kg',  80, 28),
('Wheat',     152.00, 'kg',  60, 28),
('Sugar',      80.00, 'kg',  30, 28),
('Kerosene',  122.00, 'ltr', 40, 28),
('Dal',        62.00, 'kg',  25, 28),
('Rice',      290.00, 'kg',  80, 29),
('Wheat',     175.00, 'kg',  60, 29),
('Sugar',      91.00, 'kg',  30, 29),
('Kerosene',  137.00, 'ltr', 40, 29),
('Dal',        71.00, 'kg',  25, 29),
('Rice',      240.00, 'kg',  80, 30),
('Wheat',     148.00, 'kg',  60, 30),
('Sugar',      78.00, 'kg',  30, 30),
('Kerosene',  120.00, 'ltr', 40, 30),
('Dal',        60.00, 'kg',  25, 30),
('Rice',      420.00, 'kg',  80, 31),
('Wheat',     248.00, 'kg',  60, 31),
('Sugar',     122.00, 'kg',  30, 31),
('Kerosene',  166.00, 'ltr', 40, 31),
('Dal',        91.00, 'kg',  25, 31),
('Rice',      355.00, 'kg',  80, 32),
('Wheat',     212.00, 'kg',  60, 32),
('Sugar',     106.00, 'kg',  30, 32),
('Kerosene',  152.00, 'ltr', 40, 32),
('Dal',        84.00, 'kg',  25, 32),
('Rice',      395.00, 'kg',  80, 33),
('Wheat',     235.00, 'kg',  60, 33),
('Sugar',     116.00, 'kg',  30, 33),
('Kerosene',  163.00, 'ltr', 40, 33),
('Dal',        90.00, 'kg',  25, 33),
('Rice',      330.00, 'kg',  80, 34),
('Wheat',     195.00, 'kg',  60, 34),
('Sugar',     100.00, 'kg',  30, 34),
('Kerosene',  148.00, 'ltr', 40, 34),
('Dal',        80.00, 'kg',  25, 34),
('Rice',      268.00, 'kg',  80, 35),
('Wheat',     163.00, 'kg',  60, 35),
('Sugar',      87.00, 'kg',  30, 35),
('Kerosene',  131.00, 'ltr', 40, 35),
('Dal',        67.00, 'kg',  25, 35),
('Rice',      258.00, 'kg',  80, 36),
('Wheat',     157.00, 'kg',  60, 36),
('Sugar',      84.00, 'kg',  30, 36),
('Kerosene',  128.00, 'ltr', 40, 36),
('Dal',        64.00, 'kg',  25, 36),
('Rice',      272.00, 'kg',  80, 37),
('Wheat',     167.00, 'kg',  60, 37),
('Sugar',      89.00, 'kg',  30, 37),
('Kerosene',  133.00, 'ltr', 40, 37),
('Dal',        69.00, 'kg',  25, 37),
('Rice',      308.00, 'kg',  80, 38),
('Wheat',     187.00, 'kg',  60, 38),
('Sugar',      95.00, 'kg',  30, 38),
('Kerosene',  143.00, 'ltr', 40, 38),
('Dal',        75.00, 'kg',  25, 38),
('Rice',      318.00, 'kg',  80, 39),
('Wheat',     190.00, 'kg',  60, 39),
('Sugar',      97.00, 'kg',  30, 39),
('Kerosene',  145.00, 'ltr', 40, 39),
('Dal',        77.00, 'kg',  25, 39),
('Rice',      348.00, 'kg',  80, 40),
('Wheat',     208.00, 'kg',  60, 40),
('Sugar',     104.00, 'kg',  30, 40),
('Kerosene',  151.00, 'ltr', 40, 40),
('Dal',        82.00, 'kg',  25, 40),
('Rice',      288.00, 'kg',  80, 41),
('Wheat',     173.00, 'kg',  60, 41),
('Sugar',      91.00, 'kg',  30, 41),
('Kerosene',  137.00, 'ltr', 40, 41),
('Dal',        70.00, 'kg',  25, 41);
