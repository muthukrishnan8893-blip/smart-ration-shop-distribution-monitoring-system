# Setup & Installation Guide

## ⚙️ Prerequisites

Before starting, ensure you have installed:

### Required Software
- **Python 3.8 or higher** - [Download](https://www.python.org/downloads/)
- **MySQL 8.0 or higher** - [Download](https://dev.mysql.com/downloads/mysql/)
- **Git** (optional) - [Download](https://git-scm.com/downloads)
- **VS Code** (recommended IDE)

### Verify Installations
```bash
# Check Python version
python --version

# Check MySQL version
mysql --version
```

---

## 📥 Step 1: Clone/Download Project

### Option A: Clone from GitHub
```bash
git clone https://github.com/muthukrishnan8893-blip/smart-ration-shop-distribution-monitoring-system.git
cd smart_ration_system
```

### Option B: Manual Download
1. Download project ZIP from GitHub
2. Extract to desired location
3. Open in VS Code

---

## 🗄️ Step 2: MySQL Database Setup

### 2.1 Create Database

Open MySQL Workbench or MySQL command line:

```bash
# For command line users
mysql -u root -p
```

### 2.2 Create Database and Import Schema

```sql
-- Create database
CREATE DATABASE smart_ration_db CHARACTER SET utf8 COLLATE utf8_general_ci;

-- Use the database
USE smart_ration_db;

-- Import schema (run the SQL file)
SOURCE /path/to/smart_ration_system/database.sql;
```

### 2.3 Verify Tables Created

```sql
-- Check all tables
SHOW TABLES;

-- Should show: users, shops, staff, ration_cards, family_members, 
-- stock_items, stock_allocation, card_allocations, distributions, complaints
```

---

## 🔧 Step 3: Configure Database Connection

### 3.1 Edit Database Configuration

Open `models/db.py`:

```bash
# Windows
code models/db.py

# Mac/Linux
nano models/db.py
```

### 3.2 Update Database Credentials

Find and update this section:

```python
DB_CONFIG = {
    'host': 'localhost',           # MySQL server address
    'user': 'root',                # MySQL username (change if needed)
    'password': 'yourpassword',    # MySQL password (change if needed)
    'database': 'smart_ration_db', # Database name
}
```

**Example for different credentials:**
```python
# If you created a specific MySQL user for this project
DB_CONFIG = {
    'host': 'localhost',
    'user': 'ration_app',
    'password': 'SecurePassword123!',
    'database': 'smart_ration_db',
}
```

### 3.3 Test Connection

```bash
python -c "from models.db import create_connection; conn = create_connection(); print('Connected!' if conn else 'Failed')"
```

---

## 🐍 Step 4: Python Virtual Environment

### 4.1 Create Virtual Environment

**Windows:**
```bash
python -m venv venv
```

**Mac/Linux:**
```bash
python3 -m venv venv
```

### 4.2 Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

**Expected**: Terminal should show `(venv)` prefix

### 4.3 Deactivate (When Done)
```bash
deactivate
```

---

## 📦 Step 5: Install Python Dependencies

### 5.1 Install from requirements.txt

With virtual environment activated:

```bash
pip install -r requirements.txt
```

### 5.2 Required Packages

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 2.0+ | Web framework |
| mysql-connector-python | 8.0+ | MySQL connection |
| Werkzeug | 2.0+ | Password hashing |

### 5.3 Verify Installation

```bash
pip list
```

---

## 🚀 Step 6: Run the Application

### 6.1 Start Flask Server

With virtual environment activated:

```bash
python app.py
```

**Expected output:**
```
WARNING in app.run_simple function - This is a development server. Do not use it in a production deployment.
* Running on http://127.0.0.1:5000
* Restarting with reloader
```

### 6.2 Access Application

Open browser and navigate to:
```
http://127.0.0.1:5000
```

or 

```
http://localhost:5000
```

---

## 🔐 Step 7: Default Login Credentials

### Test User Accounts (After DB Import)

The `database.sql` includes seed data with these accounts:

#### Admin Account
```
Username: admin
Password: admin123
Role: Admin
```

#### Staff Account
```
Username: staff1
Password: staff123
Role: Staff
Shop: Shop 1
```

#### Customer Account
```
Username: user1
Password: user123
Role: User
Ration Card: RAT001
```

### ⚠️ Important: Change Default Passwords
For production deployment, change all default passwords immediately!

---

## 📁 Project Directory Structure After Setup

```
smart_ration_system/
├── venv/                           ← Virtual environment (auto-created)
├── app.py                          ← Main application
├── requirements.txt
├── database.sql
│
├── models/
│   ├── __init__.py
│   ├── db.py                       ← DB config here ⚙️
│   └── sms.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── admin/
│   ├── staff/
│   └── user/
│
├── static/
│   ├── css/style.css
│   └── js/main.js
│
├── IMPLEMENTATION_DOCS/            ← Documentation
│   ├── 01_PROJECT_OVERVIEW.md
│   ├── 02_DATABASE_SCHEMA.md
│   ├── 03_API_ENDPOINTS.md
│   ├── 04_FEATURES_IMPLEMENTED.md
│   ├── 05_SETUP_INSTALLATION.md
│   ├── 06_DEPLOYMENT_GUIDE.md
│   └── 07_TROUBLESHOOTING.md
│
└── database/
    └── database.sql
```

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] MySQL database created and populated
- [ ] Virtual environment activated
- [ ] All Python packages installed
- [ ] Database credentials in `models/db.py` correct
- [ ] Flask server starts without errors
- [ ] Can access http://localhost:5000
- [ ] Can login with admin account
- [ ] Admin dashboard displays without errors
- [ ] No red error messages in browser console

---

## 🐛 Common Issues & Solutions

### Issue 1: MySQL Connection Failed
**Symptom**: "Connection refused" error
**Solution**:
1. Verify MySQL is running
2. Check credentials in `models/db.py`
3. Ensure database exists

```bash
# Verify MySQL is running
mysql -u root -p -e "SHOW DATABASES;"
```

### Issue 2: Package Import Error
**Symptom**: `ModuleNotFoundError: No module named 'flask'`
**Solution**:
1. Verify virtual environment is activated (should show `(venv)` in terminal)
2. Run `pip install -r requirements.txt` again

```bash
# Check if venv is active
which python  # Should show venv path
```

### Issue 3: Port 5000 Already in Use
**Symptom**: "Address already in use"
**Solution**:
```bash
# Run on different port
python -c "from app import app; app.run(port=5001)"
```

### Issue 4: Database Schema Missing Tables
**Symptom**: "Table 'smart_ration_db.users' doesn't exist"
**Solution**:
1. Verify you ran the SQL import
2. Check database exists: `USE smart_ration_db; SHOW TABLES;`
3. Re-import if needed

```bash
mysql -u root -p smart_ration_db < database.sql
```

### Issue 5: Login Not Working
**Symptom**: "Invalid credentials" for default accounts
**Solution**:
1. Verify database imported correctly
2. Check if seed data was inserted
3. Manually verify user exists:

```sql
SELECT id, username, role FROM users LIMIT 5;
```

---

## 🔄 Updating the Application

### Update from GitHub
```bash
cd smart_ration_system
git pull origin main
pip install -r requirements.txt  # If new packages added
```

### Backup Data Before Update
```bash
# Export current database
mysqldump -u root -p smart_ration_db > backup_$(date +%Y%m%d).sql
```

---

## 📚 Next Steps After Setup

1. **Explore the application** - Navigate through different roles
2. **Test distribution workflow** - Create distributions as staff
3. **Check admin dashboard** - View system stats and low-stock alerts
4. **Review code** - See `app.py` for route implementation
5. **Read documentation** - Check `IMPLEMENTATION_DOCS/` folder

---

## 🚀 Production Deployment (Future)

For production deployment, see `IMPLEMENTATION_DOCS/06_DEPLOYMENT_GUIDE.md`

Key steps:
1. Use production WSGI server (Gunicorn/uWSGI)
2. Configure reverse proxy (Nginx/Apache)
3. Set up HTTPS/SSL certificates
4. Use environment variables for secrets
5. Set Flask debug mode to False
6. Use production MySQL instance

---

## 📞 Getting Help

If you encounter issues:

1. Check **Troubleshooting** section above
2. Review **IMPLEMENTATION_DOCS** files
3. Check Flask/MySQL error messages in terminal
4. Visit official docs:
   - [Flask Documentation](https://flask.palletsprojects.com/)
   - [MySQL Documentation](https://dev.mysql.com/doc/)

---

**Setup Guide Version**: 1.0
**Last Updated**: April 7, 2026
**Estimated Setup Time**: 15-20 minutes
