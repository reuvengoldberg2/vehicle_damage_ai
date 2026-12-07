from app.database import get_connection

connection = get_connection()

cursor = connection.cursor()

cursor.execute("""
    SELECT sql
    FROM sqlite_master
    WHERE type = 'table'
      AND name = 'damage_reports'
""")

row = cursor.fetchone()

if row:
    print(row["sql"])
else:
    print("Table not found")

connection.close()