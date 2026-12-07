from langchain_ollama import OllamaEmbeddings

class EmbeddingClient:

    def __init__(self):
        self.embeddings = OllamaEmbeddings(
            model="nomic-embed-text",
            base_url="http://localhost:11434"
        )

    def embed_text(self,text: str)-> list[float]:
        vector = self.embeddings.embed_query(text)
        return vector