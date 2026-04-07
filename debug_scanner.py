import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

print("=== CHECKING SHOP 4 STOCK ===")
cursor.execute('SELECT stock_id, item_name, quantity, unit FROM Stock WHERE shop_id = 4')
stocks = cursor.fetchall()

if not stocks or len(stocks) == 0:
    print("❌ NO STOCK FOUND IN SHOP 4!")
else:
    total = 0
    for stock in stocks:
        print(f"  {stock['item_name']:12} | Qty: {stock['quantity']:6} {stock['unit']}")
        total += stock['quantity']
    print(f"\nTotal items in stock: {total}")

print("\n=== CHECKING ALL SHOP 4 CARDS ===")
cursor.execute('SELECT card_id, card_number, holder_name, card_type FROM RationCard WHERE shop_id = 4')
cards = cursor.fetchall()
print(f"Total cards in Shop 4: {len(cards)}")
for card in cards:
    print(f"  {card['card_number']} - {card['holder_name']} ({card['card_type']})")

print("\n=== CHECKING STAFF MEMBER ===")
cursor.execute('SELECT staff_id, name, shop_id FROM Staff WHERE username = %s', ('muthuvel123',))
staff = cursor.fetchone()
if staff:
    print(f"Staff: {staff['name']} (Shop: {staff['shop_id']})")
else:
    print("❌ Staff member not found!")

cursor.close()
conn.close()
