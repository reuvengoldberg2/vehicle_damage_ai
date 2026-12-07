from app.embedding_client import  EmbeddingClient
client =  EmbeddingClient()

text= " Bus 9386381 has a damaged right mirror."
vector = client.embed_text(text)

print("Vector dimensions:",len(vector))
print("First 10 values:",vector[:10])