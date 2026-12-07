from app.ollama_client import OllamaClient

ollama = OllamaClient()

report = ollama.analyze(
"Bus 9386381 has a damage rigth mirror."
)
print("\nStructure damage Report:")
print(report.model_dump_json(indent=2))
print("Returned object:",report)
#print(report.model_dump())
print("\n Vehicle number:",report.vehicle_number)
print("Damage Type:",report.damage_type)
print("Priority:",report.priority)
