import json
from app.database import get_connection
from app.embedding_client import EmbeddingClient
from test_similarity import cosine_similarity

# 1. Create embedding for the search query
client = EmbeddingClient()

query = "Vehicle with broken mirror."

query_vector = client.embed_text(query)


# 2.Read stored embedding from SQLite

connection= get_connection()
cursor = connection.cursor()

cursor.execute("""
    select message_id,embedding
    from damage_embeddings
""")

rows = cursor.fetchall()

# 3. Compare query against embeddings
results = []
for row in rows:
    stored_vector = json.loads(row["embedding"])

    score = cosine_similarity(query_vector, stored_vector)

    results.append({"message_id": row["message_id"],
                     "similarity": score})

    #Sort from Highest similarity to lowest
    results.sort(
        key=lambda item:item["similarity"],
        reverse=True
    )

    #Display Results
    for result in results:
        print("Message ID:",result["message_id"])
        print("Similarity:",round(result["similarity"],4))

connection.close()