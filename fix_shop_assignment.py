import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

print("=== REASSIGNING TEST CARDS TO SHOP 4 ===\n")

# Update test cards to Shop 4 to match MUTHUVEL MUKESH's shop
test_card_numbers = ['RC-20260407-1001', 'RC-20260407-1002', 'RC-20260407-1003', 'RC-20260407-1004']

for card_num in test_card_numbers:
    cursor.execute('UPDATE RationCard SET shop_id = 4 WHERE card_number = %s', (card_num,))
    cursor.execute('SELECT holder_name FROM RationCard WHERE card_number = %s', (card_num,))
    result = cursor.fetchone()
    if result:
        print(f"✓ Reassigned {card_num} ({result['holder_name']}) to Shop 4 (Chennai District Ration Shop)")

conn.commit()
cursor.close()
conn.close()

print("\n✅ All test cards reassigned to Shop 4!")
print("\nNow all cards are on the same shop as MUTHUVEL MUKESH")
print("QR Scanner should work for all cardholders!")
