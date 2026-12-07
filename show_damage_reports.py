from app.database import get_connection
connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
select *
from damage_reports order by rowid desc
""")

reports = cursor.fetchall()

for report in reports:
    print("-"*60)
    print("Vehicle:",report["vehicle_number"])
    print("Damage type",report["damage_type"])
    print("Location:",report["damage_location"])
    print("Valid",report["is_valid"])
    print("Escalate:",report["should_escalate"])
    print("Description:",report["description"])

connection.close()
