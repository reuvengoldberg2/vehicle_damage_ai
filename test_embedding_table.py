from app.database import create_table,get_connection,save_message

#Create the database and tables

create_table()


#Open database connection

connection = get_connection()
cursor = connection.cursor()

#Check that messages table exists

cursor.execute("""
select name
from sqlite_master
where  type='table' AND NAME='damage_embeddings'
""")

result = cursor.fetchone()

if result:
    print("damage_embedings table exists!")

else:
    print("damage_embeddings table does not exist!")

connection.close()