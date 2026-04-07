# Database Schema Documentation

## 📊 Database Overview

**Database Name**: `smart_ration_db`
**Engine**: MySQL 8.x with InnoDB
**Charset**: UTF-8
**Purpose**: Core data storage for ration distribution system

---

## 🏗️ Table Structure

### 1. **users** – All System Users

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    role ENUM('admin', 'staff', 'user') NOT NULL,
    shop_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (shop_id) REFERENCES shops(id)
);
```

**Fields:**
- `id` - Unique user identifier
- `username` - Unique login username
- `password_hash` - Hashed password
- `email` - User email
- `role` - User type (admin/staff/user)
- `shop_id` - Shop assignment for staff
- `created_at` - Account creation timestamp

**Indexes:**
- PRIMARY KEY: `id`
- UNIQUE: `username`, `email`

---

### 2. **shops** – Fair Price Store Locations

```sql
CREATE TABLE shops (
    id INT PRIMARY KEY AUTO_INCREMENT,
    shop_name VARCHAR(100) NOT NULL,
    location VARCHAR(255) NOT NULL,
    contact_number VARCHAR(15),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Fields:**
- `id` - Unique shop identifier
- `shop_name` - Name of the shop
- `location` - Physical location/address
- `contact_number` - Shop phone number
- `email` - Shop email
- `created_at` - Record creation timestamp

---

### 3. **staff** – Shop Staff Members

```sql
CREATE TABLE staff (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL UNIQUE,
    shop_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    position VARCHAR(50),
    hire_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE
);
```

**Fields:**
- `id` - Unique staff record ID
- `user_id` - Reference to user account
- `shop_id` - Assigned shop
- `name` - Staff member name
- `position` - Job title
- `hire_date` - Employment start date
- `created_at` - Record creation timestamp

**Indexes:**
- PRIMARY KEY: `id`
- UNIQUE: `user_id`
- FOREIGN KEY: `user_id`, `shop_id`

---

### 4. **ration_cards** – Cardholder Records

```sql
CREATE TABLE ration_cards (
    id INT PRIMARY KEY AUTO_INCREMENT,
    card_number VARCHAR(20) UNIQUE NOT NULL,
    user_id INT NOT NULL,
    family_size INT DEFAULT 4,
    card_type ENUM('AAY', 'BPL', 'APL') NOT NULL,
    issue_date DATE,
    expiry_date DATE,
    status ENUM('active', 'suspended', 'expired') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

**Fields:**
- `id` - Unique card ID
- `card_number` - Government ration card number
- `user_id` - Card holder user reference
- `family_size` - Number of family members
- `card_type` - Card category (AAY/BPL/APL)
- `issue_date` - Issuance date
- `expiry_date` - Expiration date
- `status` - Current card status
- `created_at` - Record creation timestamp

**Indexes:**
- UNIQUE: `card_number`
- FOREIGN KEY: `user_id`

---

### 5. **family_members** – Cardholder Family

```sql
CREATE TABLE family_members (
    id INT PRIMARY KEY AUTO_INCREMENT,
    card_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    age INT,
    relation VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (card_id) REFERENCES ration_cards(id) ON DELETE CASCADE
);
```

**Fields:**
- `id` - Family member ID
- `card_id` - Parent ration card
- `name` - Family member name
- `age` - Age
- `relation` - Relationship to card holder
- `created_at` - Record creation timestamp

---

### 6. **stock_items** – Ration Items

```sql
CREATE TABLE stock_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    item_name VARCHAR(100) NOT NULL UNIQUE,
    item_type VARCHAR(50),
    unit_measure VARCHAR(20),
    price_per_unit DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Fields:**
- `id` - Item identifier
- `item_name` - Product name (rice, wheat, sugar, etc.)
- `item_type` - Category (grain, oil, spice, etc.)
- `unit_measure` - Unit (kg, liter, etc.)
- `price_per_unit` - Cost per unit
- `created_at` - Record creation timestamp

---

### 7. **stock_allocation** – Stock Per Shop

```sql
CREATE TABLE stock_allocation (
    id INT PRIMARY KEY AUTO_INCREMENT,
    shop_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES stock_items(id) ON DELETE CASCADE,
    UNIQUE KEY unique_shop_item (shop_id, item_id)
);
```

**Fields:**
- `id` - Allocation record ID
- `shop_id` - Shop reference
- `item_id` - Item reference
- `quantity` - Current stock quantity
- `last_updated` - Last modification timestamp

**Indexes:**
- UNIQUE: `shop_id, item_id`
- FOREIGN KEYS: `shop_id`, `item_id`

---

### 8. **card_allocations** – Monthly Allocations

```sql
CREATE TABLE card_allocations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    card_id INT NOT NULL,
    item_id INT NOT NULL,
    month INT,
    year INT,
    allocated_quantity INT,
    distribution_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (card_id) REFERENCES ration_cards(id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES stock_items(id) ON DELETE CASCADE,
    UNIQUE KEY monthly_allocation (card_id, item_id, month, year)
);
```

**Fields:**
- `id` - Allocation ID
- `card_id` - Ration card reference
- `item_id` - Item reference
- `month` - Month number (1-12)
- `year` - Year
- `allocated_quantity` - Allocated amount
- `distribution_date` - Distribution date
- `created_at` - Record creation timestamp

**Indexes:**
- UNIQUE: `card_id, item_id, month, year`

---

### 9. **distributions** – Distribution Records

```sql
CREATE TABLE distributions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    card_id INT NOT NULL,
    shop_id INT NOT NULL,
    staff_id INT,
    item_id INT NOT NULL,
    quantity_distributed INT,
    distribution_date DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (card_id) REFERENCES ration_cards(id) ON DELETE CASCADE,
    FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE,
    FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE SET NULL,
    FOREIGN KEY (item_id) REFERENCES stock_items(id) ON DELETE CASCADE
);
```

**Fields:**
- `id` - Distribution record ID
- `card_id` - Ration card reference
- `shop_id` - Distribution shop
- `staff_id` - Distributing staff member
- `item_id` - Item distributed
- `quantity_distributed` - Amount given
- `distribution_date` - Date/time of distribution
- `created_at` - Record creation timestamp

---

### 10. **complaints** – Customer Complaints

```sql
CREATE TABLE complaints (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    subject VARCHAR(255) NOT NULL,
    description TEXT,
    status ENUM('pending', 'in_progress', 'resolved', 'closed') DEFAULT 'pending',
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    assigned_to INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_to) REFERENCES staff(id) ON DELETE SET NULL
);
```

**Fields:**
- `id` - Complaint ID
- `user_id` - Complainant reference
- `subject` - Complaint title
- `description` - Detailed description
- `status` - Current status
- `priority` - Urgency level
- `assigned_to` - Assigned staff member
- `created_at` - Complaint timestamp
- `resolved_at` - Resolution timestamp

---

## 🔍 Key Relationships

```
users (1) ──→ (many) staff
users (1) ──→ (many) ration_cards
users (1) ──→ (many) complaints

shops (1) ──→ (many) staff
shops (1) ──→ (many) stock_allocation

ration_cards (1) ──→ (many) family_members
ration_cards (1) ──→ (many) card_allocations
ration_cards (1) ──→ (many) distributions
ration_cards (1) ──→ (many) complaints

stock_items (1) ──→ (many) stock_allocation
stock_items (1) ──→ (many) card_allocations
stock_items (1) ──→ (many) distributions

stock_allocation (1) ──→ (many) distributions
```

---

## 📈 Important Queries Used

### Low Stock Alert Query
```sql
SELECT 
    s.id,
    s.shop_name,
    GROUP_CONCAT(si.item_name SEPARATOR ', ') as low_items,
    COUNT(*) as low_count
FROM shops s
LEFT JOIN stock_allocation sa ON s.id = sa.shop_id
LEFT JOIN stock_items si ON sa.item_id = si.id
WHERE sa.quantity < 5
GROUP BY s.id, s.shop_name
HAVING low_count > 0;
```

### Monthly Distribution Report
```sql
SELECT 
    s.shop_name,
    si.item_name,
    SUM(d.quantity_distributed) as total_distributed,
    COUNT(DISTINCT d.card_id) as families_served,
    MONTH(d.distribution_date) as month,
    YEAR(d.distribution_date) as year
FROM distributions d
JOIN shops s ON d.shop_id = s.id
JOIN stock_items si ON d.item_id = si.id
WHERE YEAR(d.distribution_date) = YEAR(CURDATE())
GROUP BY s.id, si.id, MONTH(d.distribution_date);
```

---

## 🔐 Data Integrity

- **Cascading Deletes**: Enabled for user → staff, ration_cards → family_members
- **Foreign Key Constraints**: All references are validated
- **Unique Constraints**: Card numbers, usernames, emails never duplicated
- **Timestamps**: All tables track creation and updates

---

## 📊 Indexing Strategy

**Indexed Columns:**
- `users.username`, `users.email`
- `ration_cards.card_number`
- `stock_allocation.shop_id, stock_allocation.item_id`
- `distributions.card_id, distributions.shop_id, distributions.distribution_date`
- `card_allocations.card_id, card_allocations.month, card_allocations.year`

**Benefits:**
- Faster login queries
- Quick stock lookups
- Efficient distribution reports
- Optimized monthly allocation checks

---

**Schema Version**: 1.0
**Last Updated**: April 7, 2026
