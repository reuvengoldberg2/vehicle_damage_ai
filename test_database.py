from app.database import create_table,get_connection,save_message
import uuid
#Create the database and tables

create_table()

save_message(
    str(uuid.uuid4()),
    "Bus 9386381 has a damage right mirror'"
)
#Open database connection

connection = get_connection()
cursor = connection.cursor()


#Check that messages table exists

cursor.execute("""
select name
from sqlite_master
where  type='table'
""")

tables = cursor.fetchall()


print("Tables in database:")

for table in tables:
    print(table["name"])

connection.close()
