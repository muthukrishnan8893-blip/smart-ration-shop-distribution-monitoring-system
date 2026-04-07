# API Endpoints Documentation

## 🔗 Backend Routes & Endpoints

All routes are implemented in `app.py` using Flask framework.

---

## 🔐 Authentication Routes

### 1. Login
**Route**: `POST /login` or `GET /login`
```python
@app.route('/login', methods=['GET', 'POST'])
def login():
```
**Purpose**: User authentication
**Parameters** (POST):
- `username` (string) - User login username
- `password` (string) - User password

**Response**:
- **Success**: Redirect to role-based dashboard
- **Failure**: Reload login page with error message

**Session**: Sets `user_id`, `username`, `role` in session

---

### 2. Register
**Route**: `GET /register`, `POST /register`
```python
@app.route('/register', methods=['GET', 'POST'])
def register():
```
**Purpose**: New user registration (customers only)
**Parameters** (POST):
- `username` (string) - Unique username
- `email` (string) - Email address
- `password` (string) - Password
- `confirm_password` (string) - Confirmation

**Response**:
- **Success**: Redirect to login
- **Failure**: Return registration form with error

---

### 3. Logout
**Route**: `GET /logout`
```python
@app.route('/logout')
def logout():
```
**Purpose**: Clear user session
**Response**: Redirect to login page

---

## 👨‍💼 Admin Routes

### 4. Admin Dashboard
**Route**: `GET /admin/dashboard`
```python
@app.route('/admin/dashboard')
def admin_dashboard():
```
**Purpose**: Admin main dashboard
**Data Returned**:
- Total shops
- Total staff members
- Total active ration cards
- Monthly distribution counts (last 6 months)
- **Low stock alerts** ✅ (NEW)

**Template**: `templates/admin/dashboard.html`

---

### 5. Manage Shops
**Route**: `GET /admin/shops`
```python
@app.route('/admin/shops')
def admin_shops():
```
**Purpose**: View all shops with CRUD operations
**Data**: List of all shops with location and contact info
**Template**: `templates/admin/shops.html`

---

### 6. Add Shop
**Route**: `POST /admin/add_shop`
```python
@app.route('/admin/add_shop', methods=['POST'])
def add_shop():
```
**Parameters**:
- `shop_name` (string)
- `location` (string)
- `contact_number` (string)
- `email` (string)

**Response**: JSON success/error message

---

### 7. Manage Staff
**Route**: `GET /admin/staff`
```python
@app.route('/admin/staff')
def admin_staff():
```
**Purpose**: View and manage all staff members
**Data**: Staff details including shop assignment
**Template**: `templates/admin/staff.html`

---

### 8. Assign Staff to Shop
**Route**: `POST /admin/assign_staff`
```python
@app.route('/admin/assign_staff', methods=['POST'])
def assign_staff():
```
**Parameters**:
- `staff_id` (int)
- `shop_id` (int)

**Response**: JSON success/error

---

### 9. Ration Cards Management
**Route**: `GET /admin/rationcards`
```python
@app.route('/admin/rationcards')
def admin_rationcards():
```
**Purpose**: Issue and manage ration cards
**Data**: List of all ration cards with cardholder info
**Template**: `templates/admin/rationcards.html`

---

### 10. Issue Ration Card
**Route**: `POST /admin/issue_card`
```python
@app.route('/admin/issue_card', methods=['POST'])
def issue_card():
```
**Parameters**:
- `user_id` (int)
- `card_number` (string)
- `family_size` (int)
- `card_type` (string) - AAY/BPL/APL
- `expiry_date` (date)

**Response**: JSON success/error

---

### 11. Stock Management
**Route**: `GET /admin/stock`
```python
@app.route('/admin/stock')
def admin_stock():
```
**Purpose**: Allocate and monitor stock
**Data**: Stock allocation by shop and item
**Template**: `templates/admin/stock.html`

---

### 12. Allocate Stock
**Route**: `POST /admin/allocate_stock`
```python
@app.route('/admin/allocate_stock', methods=['POST'])
def allocate_stock():
```
**Parameters**:
- `shop_id` (int)
- `item_id` (int)
- `quantity` (int)

**Response**: JSON success/error

---

### 13. Distribution Records
**Route**: `GET /admin/distribution`
```python
@app.route('/admin/distribution')
def admin_distribution():
```
**Purpose**: View all distribution records
**Data**: Distribution history with staff and card details
**Template**: `templates/admin/distribution.html`

---

### 14. Complaint Management
**Route**: `GET /admin/complaints`
```python
@app.route('/admin/complaints')
def admin_complaints():
```
**Purpose**: Review customer complaints
**Data**: List of complaints with status and priority
**Template**: `templates/admin/complaints.html`

---

### 15. Update Complaint Status
**Route**: `POST /admin/update_complaint`
```python
@app.route('/admin/update_complaint', methods=['POST'])
def update_complaint():
```
**Parameters**:
- `complaint_id` (int)
- `status` (string) - pending/in_progress/resolved/closed

**Response**: JSON success/error

---

### 16. Reports
**Route**: `GET /admin/reports`
```python
@app.route('/admin/reports')
def admin_reports():
```
**Purpose**: Generate system reports
**Data**: Stock reports, distribution analytics
**Template**: `templates/admin/reports.html`

---

## 👔 Staff Routes

### 17. Staff Dashboard
**Route**: `GET /staff/dashboard`
```python
@app.route('/staff/dashboard')
def staff_dashboard():
```
**Purpose**: Staff work dashboard
**Data**:
- Assigned shop information
- Today's distributions
- Current stock levels
- Recent cardholders served

**Template**: `templates/staff/dashboard.html`

---

### 18. Distribution Form
**Route**: `GET /staff/distribution`, `POST /staff/distribution`
```python
@app.route('/staff/distribution', methods=['GET', 'POST'])
def staff_distribution():
```
**Purpose**: Perform customer distribution
**GET Data**:
- Available ration cards
- Stock items
- Allocations for current month

**POST Parameters**:
- `card_id` (int)
- `item_id` (int)
- `quantity` (int)
- `distribution_date` (datetime)

**Response**: 
- **Success**: Record distribution, update stock
- **Failure**: JSON error message

**Template**: `templates/staff/distribution.html`

---

### 19. Fetch Card Allocations (API)
**Route**: `GET /api/get_allocations/<card_id>`
```python
@app.route('/api/get_allocations/<card_id>')
def get_allocations(card_id):
```
**Purpose**: Get monthly allocations for a card (AJAX)
**Response** (JSON):
```json
{
  "allocations": [
    {
      "item_id": 1,
      "item_name": "Rice",
      "allocated_quantity": 10,
      "quantity_left": 5
    }
  ]
}
```

---

### 20. Stock Levels
**Route**: `GET /staff/stock`
```python
@app.route('/staff/stock')
def staff_stock():
```
**Purpose**: View assigned shop stock levels
**Data**: Current inventory for the shop
**Template**: `templates/staff/stock.html`

---

### 21. Cardholders Lookup
**Route**: `GET /staff/cardholders`
```python
@app.route('/staff/cardholders')
def staff_cardholders():
```
**Purpose**: Search and view cardholders served by shop
**Data**: List of local ration cards
**Template**: `templates/staff/cardholders.html`

---

## 👤 Customer (User) Routes

### 22. User Dashboard
**Route**: `GET /user/dashboard`
```python
@app.route('/user/dashboard')
def user_dashboard():
```
**Purpose**: Customer main dashboard
**Data**:
- Ration card details
- Current allocations
- Recent distribution history

**Template**: `templates/user/dashboard.html`

---

### 23. Family Members
**Route**: `GET /user/family`
```python
@app.route('/user/family')
def user_family():
```
**Purpose**: View and manage family members
**Data**: Family member list linked to ration card
**Template**: `templates/user/family.html`

---

### 24. Distribution History
**Route**: `GET /user/history`
```python
@app.route('/user/history')
def user_history():
```
**Purpose**: View distribution transactions
**Data**: Past distributions with items and dates
**Template**: `templates/user/history.html`

---

### 25. File Complaint
**Route**: `GET /user/complaint`, `POST /user/complaint`
```python
@app.route('/user/complaint', methods=['GET', 'POST'])
def user_complaint():
```
**Purpose**: Register a new complaint
**POST Parameters**:
- `subject` (string)
- `description` (string)
- `priority` (string) - low/medium/high/urgent

**Response**:
- **Success**: Redirect to dashboard with confirmation
- **Failure**: Return form with error

**Template**: `templates/user/complaint.html`

---

## 🛡️ Protected Routes

All routes except `/login` and `/register` require authentication:

```python
@app.before_request
def check_login():
    if 'user_id' not in session:
        return redirect(url_for('login'))
```

### Role-Based Access:
- **Admin routes** (`/admin/*`): Only for `role='admin'`
- **Staff routes** (`/staff/*`): Only for `role='staff'`
- **User routes** (`/user/*`): Only for `role='user'`

---

## 📡 AJAX API Endpoints

### Get Allocations
```
GET /api/get_allocations/<card_id>
Returns: JSON with allocated items
```

### Get Shop Stock
```
GET /api/get_shop_stock/<shop_id>
Returns: JSON with current stock levels
```

### Update Complaint Status
```
POST /api/update_complaint
Data: {complaint_id, status}
Returns: JSON success/error
```

---

## 📊 New Features - API

### ✅ Low Stock Alerts (NEW)
**Function in Backend**: `get_low_stock_shops(threshold=5)`
**Location**: `models/db.py`
**Returns**: List of shops with low stock items
**Used in**: Admin dashboard

---

## 🔄 HTTP Methods Used

| Method | Purpose | Example |
|--------|---------|---------|
| `GET` | Retrieve data | `/admin/shops` - view all shops |
| `POST` | Submit/Create data | `/admin/add_shop` - create new shop |
| `PUT` | Update data | Distribution updates |
| `DELETE` | Remove data | Delete complaints (future) |

---

## ⚙️ Response Formats

### HTML Response
Most routes return HTML templates with Flask/Jinja2 rendering

### JSON Response (AJAX)
```json
{
  "success": true,
  "message": "Operation completed",
  "data": { }
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error description"
}
```

---

**API Version**: 1.0
**Last Updated**: April 7, 2026
