from app.ollama_client import OllamaClient

#Create an Ollama client Object
ollama = OllamaClient()
#Send a test message to Qwen

answer = ollama.analyze(
    " A bus with vehicle number 986381 has a damaaged rigth mirror. "
   "Explain what damage was reported."
)
print("\nQwen response:")
print(answer)
#" A bus with vehicle number 986381 has a damaaged rigth mirror. "
#    "Explain what damage was reported."
