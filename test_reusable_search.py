from app.search import search_similar_damage
import sys

# Read command line arguments
query = sys.argv[1] if len(sys.argv) >  1 else "broken mirror"

thershold = float(sys.argv[2] if len(sys.argv)>2 else 0.70)
query = "Vehiucle with broken side mirror"


results= search_similar_damage(
    query=query,
    limit=5,
    threshold= thershold  #0.50
)

print("\n====Search Results=====")

for result in results:
    print("-"*50)
    print("Message ID:",result["message_id"])
    print("Vehicle:",result["vehicle_number"])
    print("Damage:",result["damage_type"])
    print("Location:",result["damage_location"])
    print("Priority:",result["priority"])
    print("Similarity:",round(result["similarity"],4))
