import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'smart_ration_db',
}

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor(dictionary=True)

# Get card IDs
cursor.execute('SELECT card_id, card_number, holder_name FROM RationCard WHERE card_number LIKE %s', ('RC-20260407-%',))
cards = cursor.fetchall()

for card in cards:
    card_id = card['card_id']
    holder = card['holder_name']
    
    # Add family members for each card
    if 'RAJESH' in holder:
        members = [('RAGAVENDRA', 'Son'), ('REVATHI', 'Daughter')]
    elif 'PRIYA' in holder:
        members = [('ARYAN', 'Son')]
    elif 'KUMAR' in holder:
        members = [('ANJALI', 'Wife'), ('VIKRAM', 'Son'), ('DIVYA', 'Daughter')]
    else:  # LAKSHMI
        members = [('RAMESH', 'Husband')]
    
    for member_name, relation in members:
        cursor.execute(
            'INSERT IGNORE INTO FamilyMember (card_id, name, relation) VALUES (%s, %s, %s)',
            (card_id, member_name, relation)
        )
        print(f'✓ Added {member_name} ({relation}) to {holder}')

conn.commit()
cursor.close()
conn.close()
print('✅ All family members added!')
