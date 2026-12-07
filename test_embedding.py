#import httpx
from langchain_ollama import OllamaEmbeddings


OLLAMA_URL = "http://localhost:11434"
#Initialize emmbeding model
EMBEDDING_MODEL = "nomic-embeded-text"
embedings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://localhost:11434"
)

text = "Bus 9386381 has a damaged right mirror."

#response = httpx.post(
#    f"{OLLAMA_URL}/app/embed",
#    json={
#        "model": EMBEDDING_MODEL,
#        "input": text
#    }
#   # ,
#  #  time_out=120
#)

#Generate embedding
vector = embedings.embed_query(text)
#response.raise_for_status()
#data = response.json()

#embedding = data["embedding"][0]

print("Original text:",text)
print("Vector type:",type("vector"))
print("Vector dimensions:",len(vector))
print("First 10 values:",vector[:10])
