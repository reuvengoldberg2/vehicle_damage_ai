from fastapi import FastAPI,Query,HTTPException
from app.search import search_similar_damage
from pydantic import BaseModel, Field
#from app.ollama_client import OllamaClient
from app.graph import damage_graph
from app.database import create_table,save_message,save_damage_report
from app.embedding_client import EmbeddingClient
from app.database import save_embedding
from typing import Literal
from app.vehicle_lookup import (extract_vehicle_number,check_vehicle_number)

#Create the FastAPI application
app = FastAPI(
    title="Vehicle Damage AI",
    description="API for Manually submitting vehicle damage messages",
    version = "1.0.0"
)
embedding_client = EmbeddingClient()

# Temporary storage for conversations waiting for vehicle correction

#pending_conversations: dict[str,dict ]= {}

@app.on_event("startup")
def startup():
    create_table()

#ollama = OllamaClient()

#Define the structure of an incoming message
class MessageRequest(BaseModel):
    message_id: str = Field(min_length=1, max_length=500)
    thread_id: str = Field(min_length=1,max_length=100000000)
    message_text:str = Field(min_length=1)

#Test endpoint
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "application":"Vehicle Damage AI"
    }

#Receive a mannualy entered message
@app.post("/messages")
def receive_messages(request: MessageRequest):
    #return {
    #    "status": "received",
    #    "message_id": request.message_id,
    #    "message_text": request.message_text
    #}
    #Send Message to Ollama for Analysis
    #report = ollama.analyze(request.message_text)

    #Return Structure Damage report

    #return {
    #    "status":"analyzed",
    #    "message_id": request.message_id,
    #    "original_message": request.message_text,
    #    "damage_report": report.model_dump()
    #}
    try:
        save_message(
            message_id=request.message_id,
            message_text=request.message_text
        )
    except ValueError as e:
        raise HTTPException(
            status_code=409,
            detail=str((e))
        )
    # Check whether this thread already has a pending conversation
    #pending_state = pending_conversations.get(request.thread_id)
    # if pending_state:
    #     print("CONTINUING EXISTING CONVERSATION:",request.thread_id)
    #     print("PREVIOUS RETRY COUNT:",pending_state.get("retry_count"))
    # else:
    #     print("STARTING NEW CONVERSATION:",request.thread_id)


    #Identify this Langraph  conversation

    config = { 
        "configurable": {
            "thread_id": request.thread_id
        }
    }
# Retrieve the latest save checkpoint

    snapshot = damage_graph.get_state(config)
    saved_state = snapshot.values if snapshot.values else {}
    #Is this conversation waiting for vehicle correction?

    is_correction = (
        saved_state.get("conversation_status") == "WAITING_FOR_CORRECTION"
    )

    if is_correction:
        print("CONTINUING EXISTING CONVERSATION:",request.thread_id)
        print("PREVIOUS RETRY COUNT:",saved_state.get("retry_count"))
    else:
        print("STARTING NEW CONVERSATION:",request.thread_id)

    # Step 1. Extract and  verify vehicle number
    vehicle_number = extract_vehicle_number(request.message_text)

    if vehicle_number:
        verification = check_vehicle_number(vehicle_number)
    else:
        verification = {
            "status": "INVALID",
            "message": "Vehicle number was not found in the message"
        }
    print("VEHICLE NUMBER",vehicle_number)
    print("VERIFICATION",verification)

    # if pending_state:
    #     #Continue the original damage 
    #     initial_state = pending_state.copy()

    #     #Update Only the incoming message and vehicle verification details
    #     initial_state["vehicle_number"] = vehicle_number
    #     initial_state["verification_status"] = verification["status"]

    #     # Preserve the original message and original message id
    #     initial_state["conversation_status"] = "PROCESSING"
    # else:
    #     #Start a new damage Report

    #     initial_state = {
    #         "message_id": request.message_id,
    #         "message":request.message_text,
    #         "damage_report": None,
    #         "priority": None,
    #         "should_escalate": False,
    #         "error": None,
    #         "is_valid": False,
    #         "validation_errors": [],
    #         "department": None,
    #         "escalation_target": None,
    #         "notification_status": None,
    #         "notification_error": None,
    #         "vehicle_number": vehicle_number,
    #         "verification_status": verification["status"],
    #         "retry_count": 0,
    #         "conversation_status": "NEW"

    # }

    if is_correction:
        #Send only the corrected vehicle information
        #LangGraph restores the original damage information from its checkpoint

        initial_state = {
            "vehicle_number" : vehicle_number,
            "verification_status": verification["status"]
        }

    else:
        #Start a damage conversaion
        initial_state = {
            "message_id": request.message_id,
            "message":request.message_text,
            "damage_report": None,
            "priority": None,
            "should_escalate": False,
            "error": None,
            "is_valid": False,
            "validation_errors": [],
            "department": None,
            "escalation_target": None,
            "notification_status": None,
            "notification_error": None,
            "vehicle_number": vehicle_number,
            "verification_status": verification["status"],
            "retry_count": 0,
            "conversation_status": "NEW",
            "correction_message":  None
        
             }
        
    result = damage_graph.invoke(initial_state,config=config)
    if result.get("verification_status") == "VALID":
        damage_report = result.get("damage_report")

        if damage_report is not None:
            result["damage_report"] = damage_report.model_copy(
                update = {"vehicle_number": result.get("vehicle_number")
                            
                          } 
            )
            
            #damage_report.vehicle_number = result.get("vehicle_number")
    
    print("ORIGINAL_MESSAGE:",initial_state.get("message"))
    print("GRAPH_MESSAGE:",result.get("message"))
    print("VEHICLE NUMBER:",result.get("vehicle_number"))
    print("DAMAGE REPORT:",result.get("damage_report"))
    original_message_id= result["message_id"] #initial_state["message_id"]
    original_message = result["message"] #initial_state["message"]
    # Save conversation state when waiting for vehicle correction
    # if result.get("conversation_status") == "WAITING_FOR_CORRECTION":
    #    pending_conversations[request.thread_id]= result
    #    print("PENDING CONVERSATION SAVED:",request.thread_id)
    #    print("SAVED RETRY COUNT:",result.get("retry_count"))

    print("GRAPH RESULT STATUS:",result.get("conversation_status"))
    print("GRAPTH RESULT RETRY:",result.get("retry_count"))
    print("Graph RESULT MESSAGE:",result.get("correct_message"))
    verification_status = result.get("verification_status")

    if verification_status =="INVALID":
        if result.get("conversation_status") == "MAX_ATTEMPTS_REACHED":
            pending_conversations.pop(request.thread_id,None)
        return{
            "status": result.get("conversation_status"),
            "vehicle_number": vehicle_number,
            "retry_count": result.get("retry_count",0),
            "message": result.get("correction_message"),
            "verification_status":result.get("verification_status"),
            "conversation_status": result.get("conversation_status")   
        }
    if verification_status =="LOOKUP_ERROR":
        return {
            "status": "LOOKUP_ERROR",
            "message": "Vehicle verification is temporarily unavailable."
        }
    
    print("PRIORITY:",result["priority"])
    print("ESCALATION TARGET:",result["escalation_target"])
    save_damage_report(
            message_id=original_message_id, #request.message_id,
            report=result["damage_report"],
            is_valid=result["is_valid"],
            should_escalate=result["should_escalate"],
            validation_errors=result["validation_errors"],
            error=result["error"],
            department=result["department"],
            escalation_target=result["escalation_target"]
    
        )
    #Generate embedding from original message
    vector = embedding_client.embed_text(original_message)

    # Save embedding in SQlite

    save_embedding(
        message_id=original_message_id,
        vector=vector
    )
    #type(result)
    # Remove completed cpnversation from pending storage
    #pending_conversations.pop(request.thread_id,None)
    return {
        "status":"analyzed",
        "message_id":  original_message_id, #request.message_id,
        "original_message": original_message, #request.message_text,
        "vehicle_number": vehicle_number,
        "verification": {"status": verification["status"],"vehicle_number": verification["vehicle_number"],"dataset": verification.get("dataset"),"message":verification["message"]},
        "damage_report": (result["damage_report"].model_dump()
         if result["damage_report"] is not None 
         else None                 
    ),
    "is_valid": result["is_valid"],
    "validation_errors": result["validation_errors"],
    "should_escalate": result["should_escalate"],
    "error": result["error"],
    "department": result["department"],
    "escalation_target": result["escalation_target"]
    }


@app.get("/search")
def search_damage(
    query: str,
    threshold: float = Query(default=0.50,ge=-1.0,le=1.0),
    limit: int = Query(default=5,ge=1,le=100),
    vehicle_number: str| None=None,
    priority: Literal["HIGH","MEDIUM","LOW"]| None=None,
    damage_type: str| None=None,
    department:str|None=None
):
    results = search_similar_damage(
        query=query,
        threshold=threshold,
        limit=limit,
        vehicle_number=vehicle_number,
        priority=priority,
        damage_type=damage_type,
        department=department
    )

    return{
        "query": query,
        "threshold": threshold,
        "limit": limit,
        "vehicle_number": vehicle_number,
        "priority": priority,
        "damage_type": damage_type,
        "department" : department,
        "results_count": len(results),
        "results": results
    }
