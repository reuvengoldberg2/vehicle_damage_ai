from app.database import get_connection
import json

connection=get_connection()
cursor=connection.cursor()


# 1. Show original messages

print("\n=======MESSAGES=======")
cursor.execute("select * from messages order by rowid desc")

for row in cursor.fetchall():
    print(dict(row))


# 2. Show extracyed damage reports

print("\n=======DAMAGE REPORTS=======")

cursor.execute("select * from damage_reports order by rowid desc")

for row in cursor.fetchall():
    print(dict(row))


# 3. Show embedding information

print("\n =====DAMAGE EMBEDINGS======")

cursor.execute("""
    select message_id,dimenssions,embedding
    from damage_embeddings
    order by rowid desc
    """
               )

for row in cursor.fetchall():
    vector=json.loads(row["embedding"])

    print("Message ID:",row["message_id"])
    print("Stored dimenssions:",row["dimenssions"])
    print("Actual vector length",len(vector))
    print("First 10 values:",vector[:10])
    print("-" *40)
connection.close()

