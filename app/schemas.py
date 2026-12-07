from typing import Literal
from pydantic import BaseModel, Field



class DamageReport(BaseModel):
    vehicle_number: str | None=None
    damage_type : Literal["BUMPER","TIRE","MIRROR","WINDSHIELD"]
    damage_location : str | None = None
    priority: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL"
    ]
    description:  str = Field(
        default = "",
        description = "Short  description of the reported damage"
)


