import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

print("=== ALL STAFF MEMBERS ===")
cursor.execute('SELECT staff_id, name, username, shop_id FROM Staff')
staff_list = cursor.fetchall()

for staff in staff_list:
    print(f"ID: {staff['staff_id']:3} | Name: {staff['name']:20} | Username: {staff['username']:15} | Shop: {staff['shop_id']}")

print(f"\nTotal staff: {len(staff_list)}")

# Get shop names
print("\n=== SHOPS ===")
cursor.execute('SELECT shop_id, shop_name FROM Shop ORDER BY shop_id LIMIT 10')
shops = cursor.fetchall()
for shop in shops:
    print(f"Shop {shop['shop_id']:2}: {shop['shop_name']}")

cursor.close()
conn.close()
