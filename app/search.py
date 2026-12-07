import math
import json
from app.database import get_connection
from app.embedding_client import EmbeddingClient


def cosine_similarity(
        a: list[float],
        b:list[float]

)-> float:

    dot_product = sum(x*y for x,y in zip(a,b))

    norm_a = math.sqrt(sum(x*x for x in a))
    norm_b = math.sqrt(sum(y*y  for y in b))

    if norm_a == 0 or norm_b == 0 :
        return 0.0

    return dot_product/(norm_a* norm_b)

def search_similar_damage(
        query: str,
        limit: int=5,
        threshold: float=0.70,
        vehicle_number:str |None = None,
        priority:str |None=None,
        damage_type:str|None=None,
        department:str|None=None
)-> list[dict]:

    # 1. Convert search query into an emmbedding
    embedding_client = EmbeddingClient()
    query_vector =embedding_client.embed_text(query)

    # 2. Connect ro SQLite
    connection = get_connection()
    cursor = connection.cursor()

    # 3 . Retrieve stored emmbedings and damage reports

    cursor.execute("""
        select e.message_id,
            e.embedding,
            d.vehicle_number,
            d.damage_type,
            d.damage_location,
            d.priority,
            d.description,
            d.department
            from damage_embeddings e
            join damage_reports d
            on e.message_id = d.message_id
            where (? is null or d.vehicle_number=?)
            and (? is null or d.priority =?)
            and (? is null or  lower(d.damage_type)=lower(?))
            and (? is null or  lower(d.department)=lower(?))
            """,(vehicle_number,vehicle_number,priority,priority,damage_type,damage_type,department,department))
    rows = cursor.fetchall()
    connection.close()

    #W 4. Calculate similarity for every stored embedding
    results = []

    for row in rows:
        stored_vector = json.loads(row["embedding"])
        score = cosine_similarity(query_vector,stored_vector)

        print(
            f"DEBUG: {row['damage_type']} |"
            f"Similarity: {score:4f} |"
            f"Threshold: {threshold}"
        )


    # 5. Keep only results above the threshold

        if score >= threshold :
             results.append({
              "message_id": row["message_id"],
             "vehicle_number": row["vehicle_number"],
             "damage_type": row["damage_type"],
             "damage_location": row["damage_location"],
             "priority": row["priority"],
             "description": row["description"],
             "department": row["department"],
             "similarity" : score                          
                            })

    # 6. Sort from Highest similarity to lowest

    results.sort(key=lambda item: item["similarity"],
                 reverse=True)
      
    #7.Return only the requested  number of results
    return results[:limit]



