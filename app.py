# ============================================================
#  app.py  –  Smart Ration Shop Distribution Monitoring System
#  Backend: Python Flask
#  Database: MySQL (via mysql-connector-python)
# ============================================================

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify, make_response)
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date, datetime
import qrcode, io, base64, os, socket

def get_local_ip():
    """Return the machine's LAN IP (e.g. 192.168.x.x) so QR codes work on phones."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'

from models.db import db_fetchall, db_fetchone, db_execute
from models.sms import send_distribution_sms

# ── App setup ────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'ration_system_secret_2026'   # Change in production

# ── Auth decorators ──────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def staff_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'staff':
            flash('Staff access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def user_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'user':
            flash('User access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ============================================================
# ROOT
# ============================================================

@app.route('/')
def index():
    return redirect(url_for('login'))

# ============================================================
# AUTH – Login / Logout
# ============================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role     = request.form.get('role')
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # ── Admin login ──
        if role == 'admin':
            user = db_fetchone("SELECT * FROM Admin WHERE username = %s", (username,))
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['admin_id']
                session['name']    = user['name']
                session['role']    = 'admin'
                flash(f"Welcome, {user['name']}!", 'success')
                return redirect(url_for('admin_dashboard'))

        # ── Staff login ──
        elif role == 'staff':
            user = db_fetchone("SELECT * FROM Staff WHERE username = %s", (username,))
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['staff_id']
                session['name']    = user['name']
                session['role']    = 'staff'
                session['shop_id'] = user['shop_id']
                flash(f"Welcome, {user['name']}!", 'success')
                return redirect(url_for('staff_dashboard'))

        # ── Ration card holder login ──
        elif role == 'user':
            user = db_fetchone(
                "SELECT * FROM RationCard WHERE card_number = %s", (username,))
            if user and check_password_hash(user['password'], password):
                session['user_id']     = user['card_id']
                session['name']        = user['holder_name']
                session['role']        = 'user'
                session['card_number'] = user['card_number']
                flash(f"Welcome, {user['holder_name']}!", 'success')
                return redirect(url_for('user_dashboard'))

        flash('Invalid credentials. Please try again.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ============================================================
# AUTH – Register
# ============================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    shops = db_fetchall("SELECT shop_id, shop_name, location FROM Shop ORDER BY shop_name")

    if request.method == 'POST':
        role = request.form.get('role', '').strip()

        # ── Admin registration ──
        if role == 'admin':
            name     = request.form.get('name', '').strip()
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            confirm  = request.form.get('confirm_password', '')

            if not all([name, username, password, confirm]):
                flash('All fields are required.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if password != confirm:
                flash('Passwords do not match.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if len(password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('register.html', shops=shops, role=role)

            existing = db_fetchone("SELECT admin_id FROM Admin WHERE username = %s", (username,))
            if existing:
                flash('Username already taken.', 'danger')
                return render_template('register.html', shops=shops, role=role)

            hashed = generate_password_hash(password)
            db_execute("INSERT INTO Admin (name, username, password) VALUES (%s,%s,%s)",
                       (name, username, hashed))
            flash(f'Admin account created! You can now login as {username}.', 'success')
            return redirect(url_for('login'))

        # ── Staff registration ──
        elif role == 'staff':
            name     = request.form.get('name', '').strip()
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            confirm  = request.form.get('confirm_password', '')
            shop_id  = request.form.get('shop_id', '')

            if not all([name, username, password, confirm, shop_id]):
                flash('All fields are required.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if password != confirm:
                flash('Passwords do not match.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if len(password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('register.html', shops=shops, role=role)

            existing = db_fetchone("SELECT staff_id FROM Staff WHERE username = %s", (username,))
            if existing:
                flash('Username already taken.', 'danger')
                return render_template('register.html', shops=shops, role=role)

            hashed = generate_password_hash(password)
            db_execute(
                "INSERT INTO Staff (name, role, username, password, shop_id) VALUES (%s,%s,%s,%s,%s)",
                (name, 'Staff', username, hashed, int(shop_id)))
            flash(f'Staff account created! You can now login as {username}.', 'success')
            return redirect(url_for('login'))

        # ── Ration Card Holder registration ──
        elif role == 'user':
            holder_name = request.form.get('holder_name', '').strip()
            phone       = request.form.get('phone', '').strip()
            address     = request.form.get('address', '').strip()
            card_type   = request.form.get('card_type', 'APL').strip()
            shop_id     = request.form.get('shop_id', '')
            password    = request.form.get('password', '')
            confirm     = request.form.get('confirm_password', '')

            if not all([holder_name, phone, address, card_type, shop_id, password, confirm]):
                flash('All fields are required.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if password != confirm:
                flash('Passwords do not match.', 'danger')
                return render_template('register.html', shops=shops, role=role)
            if len(password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('register.html', shops=shops, role=role)

            # Auto-generate unique card number: RC-YYYYMMDD-XXXX
            from datetime import datetime as dt
            import random, string
            suffix     = ''.join(random.choices(string.digits, k=4))
            card_number = f"RC-{dt.now().strftime('%Y%m%d')}-{suffix}"
            # Ensure uniqueness
            while db_fetchone("SELECT card_id FROM RationCard WHERE card_number=%s", (card_number,)):
                suffix      = ''.join(random.choices(string.digits, k=4))
                card_number = f"RC-{dt.now().strftime('%Y%m%d')}-{suffix}"

            hashed = generate_password_hash(password)
            db_execute(
                """INSERT INTO RationCard
                   (card_number, holder_name, address, phone, card_type, issue_date, status, shop_id, password)
                   VALUES (%s,%s,%s,%s,%s,%s,'Active',%s,%s)""",
                (card_number, holder_name, address, phone,
                 card_type, date.today(), int(shop_id), hashed))
            flash(
                f'Registration successful! Your Ration Card Number is <strong>{card_number}</strong>. '
                f'Use it to login under "Card Holder".', 'success')
            return redirect(url_for('login'))

        else:
            flash('Invalid role selected.', 'danger')

    return render_template('register.html', shops=shops, role='admin')


# ============================================================
# ADMIN – Dashboard
# ============================================================

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    stats = {
        'shops':        db_fetchone("SELECT COUNT(*) AS c FROM Shop")['c'],
        'staff':        db_fetchone("SELECT COUNT(*) AS c FROM Staff")['c'],
        'cards':        db_fetchone("SELECT COUNT(*) AS c FROM RationCard")['c'],
        'distributions':db_fetchone("SELECT COUNT(*) AS c FROM Distribution")['c'],
        'complaints':   db_fetchone("SELECT COUNT(*) AS c FROM Complaint WHERE status='Pending'")['c'],
        'low_stock':    db_fetchone(
            "SELECT COUNT(*) AS c FROM Stock WHERE quantity <= min_threshold")['c'],
    }

    # Get shop-wise low stock details
    low_stock_shops = db_fetchall(
        """SELECT s.shop_id, s.shop_name, 
                  GROUP_CONCAT(CONCAT(st.item_name, ' (', st.quantity, '/', st.min_threshold, ')') SEPARATOR ', ') AS low_items,
                  COUNT(*) AS low_count
           FROM Shop s
           JOIN Stock st ON s.shop_id = st.shop_id
           WHERE st.quantity <= st.min_threshold
           GROUP BY s.shop_id, s.shop_name
           ORDER BY low_count DESC""")

    # Monthly distribution chart data (last 6 months)
    chart_data = db_fetchall(
        """SELECT month, year, SUM(quantity_distributed) AS total
           FROM Distribution
           GROUP BY year, month
           ORDER BY year DESC, month DESC
           LIMIT 6""")

    # Recent distributions
    recent = db_fetchall(
        """SELECT d.distribution_id, rc.card_number, rc.holder_name,
                  s.item_name, d.quantity_distributed, d.date,
                  st.name AS staff_name
           FROM Distribution d
           JOIN RationCard rc ON d.card_id = rc.card_id
           JOIN Stock s       ON d.stock_id = s.stock_id
           JOIN Staff st      ON d.staff_id = st.staff_id
           ORDER BY d.created_at DESC LIMIT 10""")

    return render_template('admin/dashboard.html',
                           stats=stats,
                           chart_data=chart_data,
                           recent=recent,
                           low_stock_shops=low_stock_shops)


# ============================================================
# ADMIN – Shops  (CRUD)
# ============================================================

@app.route('/admin/shops')
@login_required
@admin_required
def admin_shops():
    shops = db_fetchall("SELECT * FROM Shop ORDER BY shop_id DESC")
    return render_template('admin/shops.html', shops=shops)

@app.route('/admin/shops/add', methods=['POST'])
@login_required
@admin_required
def admin_add_shop():
    name    = request.form['shop_name'].strip()
    loc     = request.form['location'].strip()
    contact = request.form['contact_no'].strip()
    db_execute("INSERT INTO Shop (shop_name, location, contact_no) VALUES (%s,%s,%s)",
               (name, loc, contact))
    flash('Shop added successfully.', 'success')
    return redirect(url_for('admin_shops'))

@app.route('/admin/shops/edit/<int:shop_id>', methods=['POST'])
@login_required
@admin_required
def admin_edit_shop(shop_id):
    name    = request.form['shop_name'].strip()
    loc     = request.form['location'].strip()
    contact = request.form['contact_no'].strip()
    db_execute("UPDATE Shop SET shop_name=%s, location=%s, contact_no=%s WHERE shop_id=%s",
               (name, loc, contact, shop_id))
    flash('Shop updated.', 'success')
    return redirect(url_for('admin_shops'))

@app.route('/admin/shops/delete/<int:shop_id>')
@login_required
@admin_required
def admin_delete_shop(shop_id):
    db_execute("DELETE FROM Shop WHERE shop_id=%s", (shop_id,))
    flash('Shop deleted.', 'warning')
    return redirect(url_for('admin_shops'))


# ============================================================
# ADMIN – Staff  (CRUD)
# ============================================================

@app.route('/admin/staff')
@login_required
@admin_required
def admin_staff():
    staff = db_fetchall(
        """SELECT st.*, sh.shop_name
           FROM Staff st JOIN Shop sh ON st.shop_id = sh.shop_id
           ORDER BY st.staff_id DESC""")
    shops = db_fetchall("SELECT * FROM Shop")
    return render_template('admin/staff.html', staff=staff, shops=shops)

@app.route('/admin/staff/add', methods=['POST'])
@login_required
@admin_required
def admin_add_staff():
    name     = request.form['name'].strip()
    role     = request.form['role'].strip()
    username = request.form['username'].strip()
    password = generate_password_hash(request.form['password'])
    shop_id  = request.form['shop_id']
    db_execute(
        "INSERT INTO Staff (name, role, username, password, shop_id) VALUES (%s,%s,%s,%s,%s)",
        (name, role, username, password, shop_id))
    flash('Staff member added.', 'success')
    return redirect(url_for('admin_staff'))

@app.route('/admin/staff/edit/<int:staff_id>', methods=['POST'])
@login_required
@admin_required
def admin_edit_staff(staff_id):
    name    = request.form['name'].strip()
    role    = request.form['role'].strip()
    shop_id = request.form['shop_id']
    db_execute("UPDATE Staff SET name=%s, role=%s, shop_id=%s WHERE staff_id=%s",
               (name, role, shop_id, staff_id))
    flash('Staff updated.', 'success')
    return redirect(url_for('admin_staff'))

@app.route('/admin/staff/delete/<int:staff_id>')
@login_required
@admin_required
def admin_delete_staff(staff_id):
    db_execute("DELETE FROM Staff WHERE staff_id=%s", (staff_id,))
    flash('Staff deleted.', 'warning')
    return redirect(url_for('admin_staff'))


# ============================================================
# ADMIN – Ration Cards  (CRUD)
# ============================================================

@app.route('/admin/rationcards')
@login_required
@admin_required
def admin_rationcards():
    search = request.args.get('search', '')
    if search:
        cards = db_fetchall(
            """SELECT rc.*, sh.shop_name FROM RationCard rc
               JOIN Shop sh ON rc.shop_id = sh.shop_id
               WHERE rc.card_number LIKE %s OR rc.holder_name LIKE %s
               ORDER BY rc.card_id DESC""",
            (f'%{search}%', f'%{search}%'))
    else:
        cards = db_fetchall(
            """SELECT rc.*, sh.shop_name FROM RationCard rc
               JOIN Shop sh ON rc.shop_id = sh.shop_id
               ORDER BY rc.card_id DESC""")
    shops = db_fetchall("SELECT * FROM Shop")
    return render_template('admin/rationcards.html', cards=cards, shops=shops, search=search)

@app.route('/admin/rationcards/add', methods=['POST'])
@login_required
@admin_required
def admin_add_rationcard():
    data = request.form
    password = generate_password_hash(data['password'])
    db_execute(
        """INSERT INTO RationCard
           (card_number, holder_name, address, phone, card_type, issue_date, status, shop_id, password)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (data['card_number'], data['holder_name'], data['address'],
         data['phone'], data['card_type'], data['issue_date'],
         data['status'], data['shop_id'], password))
    flash('Ration card added.', 'success')
    return redirect(url_for('admin_rationcards'))

@app.route('/admin/rationcards/edit/<int:card_id>', methods=['POST'])
@login_required
@admin_required
def admin_edit_rationcard(card_id):
    data = request.form
    db_execute(
        """UPDATE RationCard SET holder_name=%s, address=%s, phone=%s,
           card_type=%s, status=%s, shop_id=%s WHERE card_id=%s""",
        (data['holder_name'], data['address'], data['phone'],
         data['card_type'], data['status'], data['shop_id'], card_id))
    flash('Ration card updated.', 'success')
    return redirect(url_for('admin_rationcards'))

@app.route('/admin/rationcards/delete/<int:card_id>')
@login_required
@admin_required
def admin_delete_rationcard(card_id):
    db_execute("DELETE FROM RationCard WHERE card_id=%s", (card_id,))
    flash('Ration card deleted.', 'warning')
    return redirect(url_for('admin_rationcards'))


# ============================================================
# ADMIN – Stock Management
# ============================================================

@app.route('/admin/stock')
@login_required
@admin_required
def admin_stock():
    stock = db_fetchall(
        """SELECT s.*, sh.shop_name,
                  CASE WHEN s.quantity <= s.min_threshold THEN 1 ELSE 0 END AS low_alert
           FROM Stock s JOIN Shop sh ON s.shop_id = sh.shop_id
           ORDER BY s.shop_id, s.item_name""")
    shops = db_fetchall("SELECT * FROM Shop")
    return render_template('admin/stock.html', stock=stock, shops=shops)

@app.route('/admin/stock/add', methods=['POST'])
@login_required
@admin_required
def admin_add_stock():
    data = request.form
    db_execute(
        "INSERT INTO Stock (item_name, quantity, unit, min_threshold, shop_id) VALUES (%s,%s,%s,%s,%s)",
        (data['item_name'], data['quantity'], data['unit'], data['min_threshold'], data['shop_id']))
    flash('Stock item added.', 'success')
    return redirect(url_for('admin_stock'))

@app.route('/admin/stock/edit/<int:stock_id>', methods=['POST'])
@login_required
@admin_required
def admin_edit_stock(stock_id):
    data = request.form
    db_execute(
        "UPDATE Stock SET item_name=%s, quantity=%s, unit=%s, min_threshold=%s WHERE stock_id=%s",
        (data['item_name'], data['quantity'], data['unit'], data['min_threshold'], stock_id))
    flash('Stock updated.', 'success')
    return redirect(url_for('admin_stock'))

@app.route('/admin/stock/delete/<int:stock_id>')
@login_required
@admin_required
def admin_delete_stock(stock_id):
    db_execute("DELETE FROM Stock WHERE stock_id=%s", (stock_id,))
    flash('Stock item deleted.', 'warning')
    return redirect(url_for('admin_stock'))


# ============================================================
# ADMIN – Complaints
# ============================================================

@app.route('/admin/complaints')
@login_required
@admin_required
def admin_complaints():
    complaints = db_fetchall(
        """SELECT c.*, rc.card_number, rc.holder_name
           FROM Complaint c JOIN RationCard rc ON c.card_id = rc.card_id
           ORDER BY c.complaint_id DESC""")
    return render_template('admin/complaints.html', complaints=complaints)

@app.route('/admin/complaints/update/<int:complaint_id>', methods=['POST'])
@login_required
@admin_required
def admin_update_complaint(complaint_id):
    status = request.form['status']
    remark = request.form.get('admin_remark', '').strip()
    db_execute(
        "UPDATE Complaint SET status=%s, admin_remark=%s WHERE complaint_id=%s",
        (status, remark, complaint_id))
    flash('Complaint status updated.', 'success')
    return redirect(url_for('admin_complaints'))


# ============================================================
# ADMIN – Reports
# ============================================================

@app.route('/admin/reports')
@login_required
@admin_required
def admin_reports():
    month = request.args.get('month', datetime.now().month)
    year  = request.args.get('year',  datetime.now().year)

    dist_report = db_fetchall(
        """SELECT rc.card_number, rc.holder_name, sh.shop_name,
                  s.item_name, d.quantity_distributed, d.date, st.name AS staff_name
           FROM Distribution d
           JOIN RationCard rc ON d.card_id = rc.card_id
           JOIN Stock s       ON d.stock_id = s.stock_id
           JOIN Staff st      ON d.staff_id = st.staff_id
           JOIN Shop sh       ON s.shop_id  = sh.shop_id
           WHERE d.month=%s AND d.year=%s
           ORDER BY d.date DESC""",
        (month, year))

    stock_report = db_fetchall(
        """SELECT s.item_name, s.quantity, s.unit, s.min_threshold,
                  sh.shop_name,
                  CASE WHEN s.quantity <= s.min_threshold THEN 'Low' ELSE 'OK' END AS stock_status
           FROM Stock s JOIN Shop sh ON s.shop_id = sh.shop_id
           ORDER BY sh.shop_name, s.item_name""")

    card_report = db_fetchall(
        """SELECT rc.card_number, rc.holder_name, rc.card_type, rc.status,
                  sh.shop_name, COUNT(fm.member_id) AS member_count
           FROM RationCard rc
           JOIN Shop sh ON rc.shop_id = sh.shop_id
           LEFT JOIN FamilyMember fm ON rc.card_id = fm.card_id
           GROUP BY rc.card_id
           ORDER BY rc.card_id""")

    complaint_report = db_fetchall(
        """SELECT c.complaint_id, rc.card_number, rc.holder_name,
                  c.description, c.date, c.status, c.admin_remark
           FROM Complaint c JOIN RationCard rc ON c.card_id = rc.card_id
           ORDER BY c.date DESC""")

    return render_template('admin/reports.html',
                           dist_report=dist_report,
                           stock_report=stock_report,
                           card_report=card_report,
                           complaint_report=complaint_report,
                           month=int(month), year=int(year))


# ============================================================
# ADMIN – Distribution record
# ============================================================

@app.route('/admin/distribution')
@login_required
@admin_required
def admin_distribution():
    distributions = db_fetchall(
        """SELECT d.*, rc.card_number, rc.holder_name,
                  s.item_name, s.unit, st.name AS staff_name,
                  sh.shop_name
           FROM Distribution d
           JOIN RationCard rc ON d.card_id  = rc.card_id
           JOIN Stock s       ON d.stock_id = s.stock_id
           JOIN Staff st      ON d.staff_id = st.staff_id
           JOIN Shop sh       ON s.shop_id  = sh.shop_id
           ORDER BY d.date DESC LIMIT 200""")
    return render_template('admin/distribution.html', distributions=distributions)


# ============================================================
# STAFF – Dashboard
# ============================================================

@app.route('/staff/dashboard')
@login_required
@staff_required
def staff_dashboard():
    shop_id = session['shop_id']
    stats = {
        'stock_items':   db_fetchone(
            "SELECT COUNT(*) AS c FROM Stock WHERE shop_id=%s", (shop_id,))['c'],
        'today_dist':    db_fetchone(
            """SELECT COUNT(*) AS c FROM Distribution d
               JOIN Stock s ON d.stock_id = s.stock_id
               WHERE s.shop_id=%s AND d.date=%s""",
            (shop_id, date.today()))['c'],
        'low_stock':     db_fetchone(
            "SELECT COUNT(*) AS c FROM Stock WHERE shop_id=%s AND quantity<=min_threshold",
            (shop_id,))['c'],
        'card_holders':  db_fetchone(
            "SELECT COUNT(*) AS c FROM RationCard WHERE shop_id=%s", (shop_id,))['c'],
    }
    recent_dist = db_fetchall(
        """SELECT d.*, rc.card_number, rc.holder_name, s.item_name, s.unit
           FROM Distribution d
           JOIN RationCard rc ON d.card_id  = rc.card_id
           JOIN Stock s       ON d.stock_id = s.stock_id
           WHERE s.shop_id=%s
           ORDER BY d.date DESC LIMIT 10""",
        (shop_id,))
    low_stock = db_fetchall(
        "SELECT * FROM Stock WHERE shop_id=%s AND quantity<=min_threshold", (shop_id,))
    return render_template('staff/dashboard.html',
                           stats=stats,
                           recent_dist=recent_dist,
                           low_stock=low_stock)


# ============================================================
# STAFF – Record Distribution
# ============================================================

#################################################################
# API for dynamic QR code allocation
# Works with ANY card in the system (not just staff's shop)
#################################################################
@app.route('/api/card_allocation/<card_number>')
@login_required
def api_card_allocation(card_number):
    # Allow scanning ANY card in the system (not restricted to staff's shop)
    # Staff can serve cardholders from other shops too
    
    card = db_fetchone("SELECT * FROM RationCard WHERE card_number=%s AND status='Active'", (card_number,))
    if not card:
        return jsonify({'error': 'Card not found or inactive in the system'}), 404

    # Count family members (Assuming holder is 1 + FamilyMembers count)
    members_count = db_fetchone("SELECT COUNT(*) as c FROM FamilyMember WHERE card_id=%s", (card['card_id'],))['c']
    total_persons = members_count + 1

    # Get staff's shop to load stock from their shop only
    staff_shop_id = session.get('shop_id')
    
    # Basic Allocation Rules based on Tamil Nadu Public Distribution System
    # AAY (Antyodaya Anna Yojana): 35kg Rice
    # BPL / PHH: 5kg per person
    # APL / NPHH: 3kg per person
    # Dal: 1kg, Sugar: 0.5kg per person (max 2kg), Kerosene: 3ltr
    
    card_type = card['card_type']
    if card_type == 'AAY':
        rice_qty = 35.0
    elif card_type == 'BPL':
        rice_qty = total_persons * 5.0
    else:
        rice_qty = total_persons * 3.0

    sugar_qty = min(total_persons * 0.5, 2.0)
    wheat_qty = 10.0
    dal_qty = 1.0
    kerosene_qty = 3.0

    # Fetch available stock from STAFF'S shop (not cardholder's shop)
    stocks = db_fetchall("SELECT * FROM Stock WHERE shop_id=%s AND quantity > 0", (staff_shop_id,))
    stock_dict = {s['item_name'].lower(): s for s in stocks}

    allocations = []
    
    def add_alloc(name, qty):
        s = stock_dict.get(name.lower())
        if s and s['quantity'] > 0:
            allocations.append({
                'stock_id': s['stock_id'],
                'item_name': s['item_name'],
                'unit': s['unit'],
                'allocated_qty': float(qty),
                'available_qty': float(s['quantity'])
            })

    add_alloc('Rice', rice_qty)
    add_alloc('Wheat', wheat_qty)
    add_alloc('Sugar', sugar_qty)
    add_alloc('Dal', dal_qty)
    add_alloc('Kerosene', kerosene_qty)

    return jsonify({
        'card_id': card['card_id'],
        'card_number': card['card_number'],
        'holder_name': card['holder_name'],
        'card_type': card_type,
        'total_persons': total_persons,
        'shop_name': db_fetchone("SELECT shop_name FROM Shop WHERE shop_id=%s", (card['shop_id'],))['shop_name'],
        'allocations': allocations
    })


@app.route('/api/check_monthly_distribution/<card_number>')
@login_required
def api_check_monthly_distribution(card_number):
    """Check if cardholder already received distribution this month"""
    try:
        card = db_fetchone("SELECT card_id FROM RationCard WHERE card_number=%s AND status='Active'", (card_number,))
        if not card:
            return jsonify({'error': 'Card not found'}), 404
        
        # Get current month and year
        today = date.today()
        current_month = today.month
        current_year = today.year
        
        # Check if there's any distribution for this card this month
        distribution = db_fetchone(
            "SELECT COUNT(*) as count FROM Distribution WHERE card_id=%s AND month=%s AND year=%s",
            (card['card_id'], current_month, current_year)
        )
        
        already_distributed = distribution and distribution['count'] > 0
        
        return jsonify({
            'card_number': card_number,
            'already_distributed': already_distributed
        })
    except Exception as e:
        print(f"ERROR in check_monthly_distribution: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/staff/distribution', methods=['GET', 'POST'])
@login_required
@staff_required
def staff_distribution():
    shop_id  = session['shop_id']
    staff_id = session['user_id']

    if request.method == 'POST':
        card_id   = request.form.get('card_id')
        dist_date = request.form.get('date')
        
        # We might receive multiple stock_ids and quantities
        stock_ids  = request.form.getlist('stock_id[]')
        quantities = request.form.getlist('quantity[]')
        
        if not card_id:
             flash('Please select a ration card.', 'danger')
             return redirect(url_for('staff_distribution'))

        if stock_ids and quantities:
            # New multiple item process
            d = datetime.strptime(dist_date, '%Y-%m-%d')
            card_info = db_fetchone("SELECT rc.holder_name, rc.phone FROM RationCard rc WHERE rc.card_id=%s", (card_id,))
            
            success_items = []
            for s_id, qty_str in zip(stock_ids, quantities):
                qty = float(qty_str)
                if qty <= 0:
                    continue
                    
                stock = db_fetchone("SELECT * FROM Stock WHERE stock_id=%s", (s_id,))
                if not stock or stock['quantity'] < qty:
                    flash(f"Skipped {stock['item_name'] if stock else 'Unknown'} - Insufficient stock.", 'warning')
                    continue
                
                db_execute(
                    """INSERT INTO Distribution
                       (card_id, stock_id, staff_id, quantity_distributed, date, month, year)
                       VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                    (card_id, s_id, staff_id, qty, dist_date, d.month, d.year))
                db_execute("UPDATE Stock SET quantity = quantity - %s WHERE stock_id=%s", (qty, s_id))
                
                success_items.append(f"{qty} {stock['unit']} {stock['item_name']}")
            
            if success_items and card_info:
                sms_items = ", ".join(success_items)
                send_distribution_sms(
                    phone=card_info['phone'],
                    holder_name=card_info['holder_name'],
                    item_name="Items",
                    quantity=0,
                    unit="Mixed", # Customized SMS for multiple items might be better, parsing standard one
                    dist_date=dist_date
                )
                flash(f'Distribution recorded successfully! Distributed: {sms_items}', 'success')
            elif not success_items:
                flash('No items were distributed. Please check stock.', 'danger')
                
        else:
            # Fallback for old single item form just in case
            stock_id = request.form.get('stock_id')
            qty      = float(request.form.get('quantity', 0))
            if stock_id and qty > 0:
                stock = db_fetchone("SELECT * FROM Stock WHERE stock_id=%s", (stock_id,))
                if not stock:
                    flash('Stock item not found.', 'danger')
                elif stock['quantity'] < qty:
                    flash(f"Insufficient stock. Available: {stock['quantity']} {stock['unit']}", 'danger')
                else:
                    d = datetime.strptime(dist_date, '%Y-%m-%d')
                    db_execute(
                        """INSERT INTO Distribution
                           (card_id, stock_id, staff_id, quantity_distributed, date, month, year)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (card_id, stock_id, staff_id, qty, dist_date, d.month, d.year))
                    db_execute("UPDATE Stock SET quantity = quantity - %s WHERE stock_id=%s",
                               (qty, stock_id))

                    card_info = db_fetchone("SELECT rc.holder_name, rc.phone FROM RationCard rc WHERE rc.card_id=%s", (card_id,))
                    stock_info = db_fetchone("SELECT item_name, unit FROM Stock WHERE stock_id=%s", (stock_id,))
                    if card_info and stock_info:
                        send_distribution_sms(
                            phone=card_info['phone'],
                            holder_name=card_info['holder_name'],
                            item_name=stock_info['item_name'],
                            quantity=qty,
                            unit=stock_info['unit'],
                            dist_date=dist_date
                        )
                    flash('Distribution recorded successfully! SMS sent to cardholder.', 'success')

        return redirect(url_for('staff_distribution'))

    # Load active ration cards ONLY from this staff member's shop
    # Each staff can only distribute to their assigned shop's cardholders
    cards    = db_fetchall(
        "SELECT * FROM RationCard WHERE status='Active' AND shop_id=%s ORDER BY holder_name", (shop_id,))
    
    # Load stock from THIS shop only (staff distributes from their own shop)
    stock    = db_fetchall(
        "SELECT * FROM Stock WHERE shop_id=%s AND quantity > 0", (shop_id,))
    
    # Distribution history for THIS staff member only
    history  = db_fetchall(
        """SELECT d.*, rc.card_number, rc.holder_name, s.item_name, s.unit
           FROM Distribution d
           JOIN RationCard rc ON d.card_id  = rc.card_id
           JOIN Stock s       ON d.stock_id = s.stock_id
           WHERE d.staff_id=%s
           ORDER BY d.date DESC LIMIT 50""",
        (staff_id,))
    return render_template('staff/distribution.html',
                           cards=cards, stock=stock, history=history,
                           today=date.today().isoformat())


# ============================================================
# STAFF – Stock view
# ============================================================

@app.route('/staff/stock')
@login_required
@staff_required
def staff_stock():
    shop_id = session['shop_id']
    stock = db_fetchall(
        """SELECT s.*,
                  CASE WHEN s.quantity <= s.min_threshold THEN 1 ELSE 0 END AS low_alert
           FROM Stock s WHERE s.shop_id=%s ORDER BY s.item_name""",
        (shop_id,))
    return render_template('staff/stock.html', stock=stock)

@app.route('/staff/stock/update/<int:stock_id>', methods=['POST'])
@login_required
@staff_required
def staff_update_stock(stock_id):
    qty = request.form['quantity']
    db_execute("UPDATE Stock SET quantity=%s WHERE stock_id=%s AND shop_id=%s",
               (qty, stock_id, session['shop_id']))
    flash('Stock updated.', 'success')
    return redirect(url_for('staff_stock'))


# ============================================================
# STAFF – Ration card holders list
# ============================================================

@app.route('/staff/cardholders')
@login_required
@staff_required
def staff_cardholders():
    holders = db_fetchall(
        "SELECT * FROM RationCard WHERE shop_id=%s ORDER BY holder_name",
        (session['shop_id'],))
    return render_template('staff/cardholders.html', holders=holders)


# ============================================================
# USER – Dashboard (Ration card holder)
# ============================================================

@app.route('/user/dashboard')
@login_required
@user_required
def user_dashboard():
    card_id = session['user_id']
    card    = db_fetchone(
        """SELECT rc.*, sh.shop_name, sh.contact_no AS shop_contact
           FROM RationCard rc JOIN Shop sh ON rc.shop_id = sh.shop_id
           WHERE rc.card_id=%s""", (card_id,))
    members = db_fetchall(
        "SELECT * FROM FamilyMember WHERE card_id=%s ORDER BY member_id", (card_id,))
    recent_dist = db_fetchall(
        """SELECT d.*, s.item_name, s.unit, st.name AS staff_name
           FROM Distribution d
           JOIN Stock s  ON d.stock_id = s.stock_id
           JOIN Staff st ON d.staff_id = st.staff_id
           WHERE d.card_id=%s ORDER BY d.date DESC LIMIT 10""",
        (card_id,))

    # Monthly entitlement based on card type
    entitlement = get_entitlement(card['card_type'], len(members))

    # Generate QR code — encode just the card number for Staff scanner to parse
    # Staff can scan this QR and the scanner will auto-extract and load allocations
    qr_data = card['card_number']  # Just the card number, e.g., "RC-20260406-7992"
    qr_img  = generate_qr_base64(qr_data)

    return render_template('user/dashboard.html',
                           card=card, members=members,
                           recent_dist=recent_dist,
                           entitlement=entitlement,
                           qr_img=qr_img)


# ============================================================
# PUBLIC – QR Scan page (no login needed, for shop counter)
# ============================================================

@app.route('/scan/<card_number>')
def scan_card(card_number):
    card = db_fetchone(
        """SELECT rc.*, sh.shop_name, sh.contact_no AS shop_contact
           FROM RationCard rc JOIN Shop sh ON rc.shop_id = sh.shop_id
           WHERE rc.card_number=%s""", (card_number,))
    if not card:
        return render_template('scan.html', card=None, card_number=card_number,
                               members=[], entitlement={}, today_dist=[])
    members = db_fetchall(
        "SELECT * FROM FamilyMember WHERE card_id=%s ORDER BY member_id",
        (card['card_id'],))
    entitlement = get_entitlement(card['card_type'], len(members))
    today_dist = db_fetchall(
        """SELECT d.*, s.item_name, s.unit
           FROM Distribution d
           JOIN Stock s ON d.stock_id = s.stock_id
           WHERE d.card_id=%s AND DATE(d.date)=CURDATE()
           ORDER BY d.date DESC""",
        (card['card_id'],))
    return render_template('scan.html', card=card, members=members,
                           entitlement=entitlement, today_dist=today_dist)


# ============================================================
# USER – Family members
# ============================================================

@app.route('/user/family', methods=['GET', 'POST'])
@login_required
@user_required
def user_family():
    card_id = session['user_id']
    if request.method == 'POST':
        data = request.form
        db_execute(
            "INSERT INTO FamilyMember (name, age, gender, relation, card_id) VALUES (%s,%s,%s,%s,%s)",
            (data['name'], data['age'], data['gender'], data['relation'], card_id))
        flash('Family member added.', 'success')
        return redirect(url_for('user_family'))
    members = db_fetchall(
        "SELECT * FROM FamilyMember WHERE card_id=%s ORDER BY member_id", (card_id,))
    return render_template('user/family.html', members=members)

@app.route('/user/family/delete/<int:member_id>')
@login_required
@user_required
def user_delete_member(member_id):
    db_execute("DELETE FROM FamilyMember WHERE member_id=%s AND card_id=%s",
               (member_id, session['user_id']))
    flash('Member removed.', 'warning')
    return redirect(url_for('user_family'))


# ============================================================
# USER – Distribution history
# ============================================================

@app.route('/user/history')
@login_required
@user_required
def user_history():
    card_id = session['user_id']
    history = db_fetchall(
        """SELECT d.*, s.item_name, s.unit, st.name AS staff_name, sh.shop_name
           FROM Distribution d
           JOIN Stock s   ON d.stock_id  = s.stock_id
           JOIN Staff st  ON d.staff_id  = st.staff_id
           JOIN Shop sh   ON s.shop_id   = sh.shop_id
           WHERE d.card_id=%s ORDER BY d.date DESC""",
        (card_id,))
    return render_template('user/history.html', history=history)


# ============================================================
# USER – Complaints
# ============================================================

@app.route('/user/complaint', methods=['GET', 'POST'])
@login_required
@user_required
def user_complaint():
    card_id = session['user_id']
    if request.method == 'POST':
        desc = request.form['description'].strip()
        db_execute(
            "INSERT INTO Complaint (card_id, description, date, status) VALUES (%s,%s,%s,'Pending')",
            (card_id, desc, date.today()))
        flash('Complaint submitted successfully.', 'success')
        return redirect(url_for('user_complaint'))
    complaints = db_fetchall(
        "SELECT * FROM Complaint WHERE card_id=%s ORDER BY complaint_id DESC", (card_id,))
    return render_template('user/complaint.html', complaints=complaints)


# ============================================================
# SETUP – One-time admin seeder (only if no admin exists)
# ============================================================

@app.route('/setup')
def setup():
    existing = db_fetchone("SELECT * FROM Admin LIMIT 1")
    if existing:
        flash('Setup already done. Admin already exists.', 'info')
        return redirect(url_for('login'))
    hashed = generate_password_hash('admin123')
    db_execute("INSERT INTO Admin (name, username, password) VALUES (%s,%s,%s)",
               ('Super Admin', 'admin', hashed))
    # Seed a sample staff
    shop = db_fetchone("SELECT shop_id FROM Shop LIMIT 1")
    if shop:
        hashed_staff = generate_password_hash('staff123')
        db_execute(
            "INSERT INTO Staff (name, role, username, password, shop_id) VALUES (%s,%s,%s,%s,%s)",
            ('Staff User', 'Staff', 'staff1', hashed_staff, shop['shop_id']))
    flash('Setup complete! Admin: admin/admin123 | Staff: staff1/staff123', 'success')
    return redirect(url_for('login'))


# ============================================================
# API – JSON endpoints for AJAX
# ============================================================

@app.route('/api/stock/<int:shop_id>')
@login_required
def api_stock(shop_id):
    """Return stock items for a given shop as JSON."""
    stock = db_fetchall(
        "SELECT stock_id, item_name, quantity, unit FROM Stock WHERE shop_id=%s AND quantity>0",
        (shop_id,))
    return jsonify(stock or [])

@app.route('/api/cards/<int:shop_id>')
@login_required
def api_cards(shop_id):
    """Return active ration cards for a given shop."""
    cards = db_fetchall(
        "SELECT card_id, card_number, holder_name FROM RationCard WHERE shop_id=%s AND status='Active'",
        (shop_id,))
    return jsonify(cards or [])

@app.route('/api/dashboard_chart')
@login_required
@admin_required
def api_dashboard_chart():
    """Return monthly distribution totals for the last 12 months."""
    data = db_fetchall(
        """SELECT month, year, SUM(quantity_distributed) AS total
           FROM Distribution
           GROUP BY year, month
           ORDER BY year DESC, month DESC
           LIMIT 12""")
    return jsonify(data or [])


# ============================================================
# HELPERS
# ============================================================

def get_entitlement(card_type, member_count):
    """Calculate monthly ration entitlement (kg/ltr) based on card type."""
    base = {
        'APL': {'rice': 3, 'wheat': 2, 'sugar': 1, 'kerosene': 1},
        'BPL': {'rice': 5, 'wheat': 3, 'sugar': 2, 'kerosene': 2},
        'AAY': {'rice': 7, 'wheat': 5, 'sugar': 3, 'kerosene': 3},
    }.get(card_type, {'rice': 3, 'wheat': 2, 'sugar': 1, 'kerosene': 1})
    members = max(member_count, 1)
    return {k: round(v * members, 2) for k, v in base.items()}


def generate_qr_base64(data: str) -> str:
    """Generate a QR code image and return as base64 string."""
    try:
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color='black', back_color='white')
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        return base64.b64encode(buf.getvalue()).decode('utf-8')
    except Exception:
        return ''


# ============================================================
# Run
# ============================================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
