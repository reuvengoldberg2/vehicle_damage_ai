from typing import TypedDict
from app.schemas import DamageReport
from app.ollama_client import OllamaClient
from langgraph.graph import StateGraph,START,END
from app.routing import get_department
from app.email_service import send_email 
from app.database import save_email_notification
#1. Defined the share graph state
class DamageState(TypedDict):
    #Original incoming message
    message_id: str
    message: str
    # Strubcture damagre Report from Qwen
    damage_report : DamageReport | None
    #Final Priority
    priority:str | None
    #Whether the report needs escalation
    should_escalate: bool
    #Error information
    error: str |None
    is_valid: bool
    validation_errors: list[str]
    department:str | None
    escalation_target: str|None
    notification_status:str |None
    notification_error:str|None


#2.Create one Ollama client
ollama = OllamaClient()

def send_notification(state: DamageState)-> dict:
    priority = state["priority"]
    escalation_target = state["escalation_target"]
    message_id = state["message_id"]


    if not escalation_target:
        print("No email notification required.")
        return{
            "notification_status":"SKIPPED",
            "notification_error":None
        }

    recipient = None

    if escalation_target == "FLEET_OPERATIONS_MANAGER":
        recipient="reuevngoldberg2@gmail.com"
    elif escalation_target == "DEPARTMENT_MANAGER":
        recipient ="reuvengoldberg2@gmail.com"
    if recipient is None:
        return{}
    report=state["damage_report"]
    subject= f"Vehicle Damage Alert - {priority}"

    body=f"""
Vehicle damage requires atention.

vehicle:{report.vehicle_number}
Damage type: {report.damage_type}
Location: {report.damage_location}
Priority: {priority}
Department:{state["department"]}
Description;{report.description}

Escalation target: {escalation_target}

"""
    
    try:
        send_email(recipient,subject,body)

        save_email_notification(
            message_id=message_id,
            recipient=recipient,
            escalation_target=escalation_target,
            priority=priority,
            subject=subject,
            status="SENT"
        )
        print(f"Emaiul notification sent to {escalation_target}")

        return {
         "notification_status": "SENT",
            "notification_error": None
        }

    except Exception as exc:
        error_message = str(exc)
        save_email_notification(
            message_id=message_id,
            recipient=recipient,
            escalation_target=escalation_target,
            priority=priority,
            subject=subject,
            status="SENT"
        )

        print(f"Email notification failed: {error_message}")

        return {
            "notification_status": "FAILED",
            "notification_error": error_message
                }



def validate_report(state: DamageState)->dict:
    
    report = state["damage_report"]
    print("ERROR IN VALIDATION;",state["error"])
    validation_errors = []

    if report is None:
        validation_errors.append("Damage report is mising")

    else:
        if not report.vehicle_number:
            validation_errors.append("Vehicle number is missing")
        if not report.damage_type:
            validation_errors.append("Damage type is missing")    
    return {
        "is_valid":len(validation_errors)==0,
        "validation_errors": validation_errors
    }

def route_after_validation(state: DamageState)->str:
    if state["error"]:
        return "error"
    if state["is_valid"]:
       return "valid"

    return"invalid"

def  decide_escalation(state:DamageState)->dict:
    priority = state["priority"]
    should_escalate = priority in ["HIGH","CRITICAL"]

    return{
        "should_escalate": should_escalate
    }

#3. Defined the first graph node
def analyze_message(state: DamageState)-> dict:

    message = state["message"]
    try:
        #raise ConnectionError("Simulated Ollama connection failure")
        report = ollama.analyze(message)

        return{
            "damage_report": report,
            "priority": report.priority,
            "error": None

    }
    except Exception as e:
         print("CAUGHT ERROR:",str(e))
         return{
                    "damage_report": None,
                    "priority": None,
                    "error": str(e)
        
            }
    
def assign_department (state: DamageState)-> dict:

    report = state["damage_report"]

    department = get_department(report.damage_type if report else None)

    return{
        "department": department
    }

def assign_escalation_target(state: DamageState)->dict:
    priority = state["priority"]

    if priority == "CRITICAL":
        target = "FLEET_OPERATIONS_MANAGER"
    elif priority == "HIGH":
        target = "DEPARTMENT_MANAGER"
    else:
        target = None

    return{"escalation_target": target}
# 4 . Create the graph builder
builder = StateGraph(DamageState)

# 5. Register our node
builder.add_node("analyze_message",analyze_message)
builder.add_node("validate_report",validate_report)
builder.add_node("decide_escalation",decide_escalation)
builder.add_node("assign_department",assign_department)
builder.add_node("assign_escalation_target",assign_escalation_target)
builder.add_node("send_notification",send_notification)
# 6.Define the execution flow
builder.add_edge(START,"analyze_message")
builder.add_edge("analyze_message","validate_report")

#Condition routing
builder.add_conditional_edges(
    "validate_report",
    route_after_validation,
    {
        "error": END,
        "valid":"decide_escalation",
        "invalid": END
    }


)
#builder.add_edge("validate_report","decide_escalation")
builder.add_edge("decide_escalation","assign_department")
builder.add_edge("assign_department","assign_escalation_target")
#builder.add_edge("assign_escalation_target",END)
builder.add_edge("assign_escalation_target","send_notification")
builder.add_edge("send_notification",END)

#7. Compile the graph

damage_graph = builder.compile()


