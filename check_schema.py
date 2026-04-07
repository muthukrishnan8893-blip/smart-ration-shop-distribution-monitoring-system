from models.db import db_fetchall

schema = db_fetchall('DESCRIBE Distribution')
print('\n=== Distribution Table Schema ===')
for col in schema:
    print(f'{col["Field"]}: {col["Type"]}')
