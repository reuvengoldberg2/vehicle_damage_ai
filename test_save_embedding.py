from app.embedding_client import EmbeddingClient
from app.database import save_embedding

# 1. Initialize embedding client
client = EmbeddingClient()

# 2. Text to convert into an embedding

text = "Bus 9386381 has a damaged rigth mirrod."

# 3. Generate embedding

vector = client.embed_text(text)


print("Vector dimensions:",len(vector))

# 4. Save embedding

message_id="MSG_SQLITE_001"

save_embedding(
    message_id=message_id,
    vector=vector
)
print ("Embeding saved succesfully")
