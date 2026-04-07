import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

print("=== ALL RATION CARDS IN DATABASE ===")
cursor.execute('SELECT card_id, card_number, holder_name, card_type, status, shop_id FROM RationCard ORDER BY card_id')
cards = cursor.fetchall()

for card in cards:
    print(f"ID: {card['card_id']:3} | Card: {card['card_number']:20} | Name: {card['holder_name']:12} | Type: {card['card_type']:3} | Status: {card['status']:6} | Shop: {card['shop_id']}")

print(f"\nTotal cards: {len(cards)}")

print("\n=== CHECK CARD HOLDERS IN DISTRIBUTION PAGE ===")
cursor.execute('SELECT rc.card_id, rc.card_number, rc.holder_name FROM RationCard rc ORDER BY rc.card_id')
all_cards = cursor.fetchall()
print(f"Cards available for dropdown: {len(all_cards)}")

cursor.close()
conn.close()
