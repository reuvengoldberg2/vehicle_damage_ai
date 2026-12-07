from app.database import create_table,save_message,save_damage_report
from app.schemas import DamageReport
import uuid
#1. Create Database tables
create_table()


#2. Insert original message
message_id = str(uuid.uuid4())
message_text = "Bus 9386381 has a damaged right mirror ."
save_message(message_id,message_text)

#3. Create a sample Pydantic report
report = DamageReport(
    vehicle_number="9386381",
    damage_type="Mirror",
    damage_location="Right side",
    priority="LOW",
    description="Right mirror is damaged."
)
print("Report type:",type(report))
print("Report fields:",report.model_fields if hasattr(report,"model_fields") else report.__class__.model_fields)
print("Report data:",report.model_dump())
#4. Save  the damage report
save_damage_report(
    message_id=message_id,
    report=report,
    is_valid=True,
    should_escalate=False,
    validation_errors=[],
    error=None

)
print("Damage report saved succesfully")