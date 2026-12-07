import json
from app.database import get_connection

connection = get_connection()
cursor=connection.cursor()

message_id="MSG_SQLITE_001"
cursor.execute("""
    select message_id,embedding,dimenssions
    from damage_embeddings
    where message_id=?
""", (message_id,)
)

row = cursor.fetchone()

if row:
    vector = json.loads(row["embedding"])
    print("Stored Message ID:",row["message_id"])
    print("Stored dimenssions:",row["dimenssions"])
    print("Recovered dimenssions:",len(vector))
    print("First 10 values:",vector[:10])

else:
    print("Embedding not fownd:")


connection.close()