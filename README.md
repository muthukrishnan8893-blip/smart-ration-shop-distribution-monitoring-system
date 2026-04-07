# Smart Ration Shop Distribution Monitoring System

A full-stack web application for digitally monitoring and managing ration
distribution across government-authorized fair-price shops.

---

## Tech Stack

| Layer     | Technology                  |
|-----------|-----------------------------|
| Frontend  | HTML5, CSS3, JavaScript (Bootstrap 5, Chart.js) |
| Backend   | Python 3.x – Flask          |
| Database  | MySQL 8.x                   |
| IDE       | VS Code                     |

---

## Project Structure

```
smart_ration_system/
├── app.py               ← Flask app — all routes
├── database.sql         ← MySQL schema + seed data
├── requirements.txt     ← Python packages
│
├── models/
│   ├── __init__.py
│   └── db.py            ← MySQL connection helpers
│
├── templates/
│   ├── base.html        ← Shared layout (sidebar + navbar)
│   ├── login.html       ← Unified login page
│   ├── admin/
│   │   ├── dashboard.html
│   │   ├── shops.html
│   │   ├── staff.html
│   │   ├── rationcards.html
│   │   ├── stock.html
│   │   ├── distribution.html
│   │   ├── complaints.html
│   │   └── reports.html
│   ├── staff/
│   │   ├── dashboard.html
│   │   ├── distribution.html
│   │   ├── stock.html
│   │   └── cardholders.html
│   └── user/
│       ├── dashboard.html
│       ├── family.html
│       ├── history.html
│       └── complaint.html
│
└── static/
    ├── css/style.css
    └── js/main.js
```

---

## Quick Setup

### 1 — MySQL database

```sql
-- Open MySQL Workbench or any MySQL client, then run:
SOURCE path/to/smart_ration_system/database.sql;
```

### 2 — Configure DB credentials

Edit `models/db.py`:

```python
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',       # your MySQL username
    'password': 'yourpass',   # your MySQL password
    'database': 'smart_ration_db',
}
```

### 3 — Install Python dependencies

```bash
cd smart_ration_system
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 4 — Run the app

```bash
python app.py
```

Open browser → `http://127.0.0.1:5000`

### 5 — First-time setup (seed admin)

Visit `http://127.0.0.1:5000/setup` once to create the default admin account.

---

## Default Login Credentials

| Role       | Username       | Password    |
|------------|----------------|-------------|
| Admin      | `admin`        | `admin123`  |
| Staff      | `staff1`       | `staff123`  |
| Card Holder | card number   | set on creation |

---

## Modules

### Admin Module
- Login authentication
- Add / Edit / Delete ration shops
- Add / Edit / Delete staff
- Manage ration card holders (CRUD + search)
- Monitor stock levels with low-stock alerts
- View all distribution records
- View and resolve complaints
- Dashboard with live statistics and Chart.js bar chart
- Printable reports (Distribution / Stock / Cards / Complaints)

### Staff Module
- Login with role-based access
- View assigned card holders
- Record ration distribution (auto-deducts stock)
- Update stock quantities
- Dashboard with today's stats and low-stock warnings

### Ration Card Holder Module
- Login via card number + password
- View card details with QR code
- View family members (add / remove)
- Check monthly entitlement by card type
- Full distribution history
- Submit and track complaints

### Stock Management
- Per-shop stock items (Rice, Wheat, Sugar, Kerosene, Dal, …)
- Min threshold alerts
- Real-time quantity updates

### Distribution Module
- Links card holder ↔ stock item ↔ staff
- Auto-deducts stock quantity on distribution
- Month/year indexed for report filtering

### Complaint System
- Citizens raise complaints from user portal
- Admin updates status + remarks
- Statuses: Pending → In Progress → Resolved / Rejected

---

## Extra Features

| Feature              | Implementation                          |
|----------------------|-----------------------------------------|
| QR Code              | `qrcode` library — base64 image in template |
| SMS Simulation       | `simulateSMS()` JS function with Bootstrap Toast |
| Low-stock Alerts     | Highlighted rows + dashboard counter    |
| Data Visualisation   | Chart.js monthly distribution bar chart |
| Print Reports        | CSS `@media print` — hide UI chrome     |
| Role-based Access    | Flask session + decorator guards        |

---

## API Endpoints (JSON)

| Endpoint              | Description                      |
|-----------------------|----------------------------------|
| `GET /api/stock/<id>` | Stock list for a shop            |
| `GET /api/cards/<id>` | Active card holders for a shop   |
| `GET /api/dashboard_chart` | Monthly distribution totals |

---

## License

This project is for educational/academic purposes.
