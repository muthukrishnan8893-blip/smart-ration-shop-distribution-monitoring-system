import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

print("=== STAFF MEMBER DETAILS ===")
cursor.execute('SELECT staff_id, name, username, shop_id FROM Staff WHERE username = %s', ('staff',))
staff = cursor.fetchone()

if staff:
    print(f"Staff ID: {staff['staff_id']}")
    print(f"Name: {staff['name']}")
    print(f"Username: {staff['username']}")
    print(f"Assigned Shop ID: {staff['shop_id']}")
    
    # Get shop details
    cursor.execute('SELECT shop_id, shop_name FROM Shop WHERE shop_id = %s', (staff['shop_id'],))
    shop = cursor.fetchone()
    if shop:
        print(f"Shop Name: {shop['shop_name']}")
else:
    print("Staff member not found")

print("\n=== STOCK AVAILABLE AT STAFF'S SHOP ===")
if staff:
    cursor.execute('SELECT stock_id, item_name, quantity, unit FROM Stock WHERE shop_id = %s', (staff['shop_id'],))
    stocks = cursor.fetchall()
    for stock in stocks:
        print(f"  {stock['item_name']:12} | Qty: {stock['quantity']:6} {stock['unit']}")

cursor.close()
conn.close()
