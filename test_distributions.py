from models.db import db_fetchall, db_fetchone
from datetime import date

today = date.today()
first_day = date(today.year, today.month, 1)

# Get all distributions this month
dists = db_fetchall(
    'SELECT d.card_id, d.distribution_date, rc.card_number, rc.holder_name FROM Distribution d JOIN RationCard rc ON d.card_id = rc.card_id WHERE DATE(d.distribution_date) >= %s ORDER BY d.distribution_date DESC LIMIT 50',
    (first_day,)
)

print(f'\n=== Distributions in {today.year}-{today.month:02d} ===')
if dists:
    for d in dists:
        print(f'  {d["holder_name"]} ({d["card_number"]}) - {d["distribution_date"]}')
else:
    print('  No distributions found this month')

# Check specific cardholders
print(f'\n=== Checking specific cardholders ===')
navneeth_card = db_fetchone('SELECT card_id FROM RationCard WHERE card_number = %s', ('RC-20260406-7992',))
if navneeth_card:
    nav_dist = db_fetchone(
        'SELECT COUNT(*) as count FROM Distribution WHERE card_id=%s AND DATE(distribution_date) >= %s',
        (navneeth_card['card_id'], first_day)
    )
    print(f'Navneeth distributions this month: {nav_dist["count"]}')

priya_card = db_fetchone('SELECT card_id FROM RationCard WHERE card_number = %s', ('RC-20260407-1002',))
if priya_card:
    priya_dist = db_fetchone(
        'SELECT COUNT(*) as count FROM Distribution WHERE card_id=%s AND DATE(distribution_date) >= %s',
        (priya_card['card_id'], first_day)
    )
    print(f'Priya distributions this month: {priya_dist["count"]}')
