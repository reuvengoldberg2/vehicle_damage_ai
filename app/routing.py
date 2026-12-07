DEPARTMENT_ROUTING = {
    "BUMPER":"BODYWORK",
    "TIRE":"TIRE_MAINTENANCE",
    "MIRROR": "BODYWORK",
    "WINDSHIELD":"GLASS_MAINTENANCE"
}

def get_department(damage_type: str |None) ->str:
    if damage_type is None:
        return "UNASSIGNED"

    return DEPARTMENT_ROUTING.get(
        damage_type.upper(),
        "UNASSIGNED"
)

#damage=get_department("TIRE")
#print(damage)