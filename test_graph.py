from app.graph import damage_graph
#Initial state passed to LangGraph
initial_stat = {
    "message":"Bus 3455567 has a damaged right mirror.",
    "damage_report": None,
    "Priority": None,
    "should_escalate": False,
    "error": None,
    "isvalid": False,
    "validation_errors": []
}
#Execute the graph
result = damage_graph.invoke(initial_stat),
if isinstance(result,tuple):
 result = result[0]

#Dislay the finale state

print("\nFinal Graph State:")
print(repr(result))
print("Result number",type(result))
print("\nVehicle number:",result["damage_report"].vehicle_number)
print("Damage type:",result["damage_report"].damage_type)
print("Priority:",result["priority"])
print("Is Valid:",result["is_valid"])
print("Validation errors:",result["validation_errors"])
print("Should escalate",result["should_escalate"])