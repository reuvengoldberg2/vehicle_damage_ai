from fastapi import FastAPI,Query
from app.search import search_similar_damage
from pydantic import BaseModel, Field
#from app.ollama_client import OllamaClient
from app.graph import damage_graph
from app.database import create_table,save_message,save_damage_report
from app.embedding_client import EmbeddingClient
from app.database import save_embedding
from typing import Literal

#Create the FastAPI application
app = FastAPI(
    title="Vehicle Damage AI",
    description="API for Manually submitting vehicle damage messages",
    version = "1.0.0"
)
embedding_client = EmbeddingClient()

@app.on_event("startup")
def startup():
    create_table()

#ollama = OllamaClient()

#Define the structure of an incoming message
class MessageRequest(BaseModel):
    message_id: str = Field(min_length=1, max_length=500)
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
    save_message(message_id=request.message_id,
                 message_text=request.message_text
                 )
    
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
        "notification_error": None
    }
    result = damage_graph.invoke(initial_state)
    print("PRIORITY:",result["priority"])
    print("ESCALATION TARGET:",result["escalation_target"])
    save_damage_report(
            message_id=request.message_id,
            report=result["damage_report"],
            is_valid=result["is_valid"],
            should_escalate=result["should_escalate"],
            validation_errors=result["validation_errors"],
            error=result["error"],
            department=result["department"],
            escalation_target=result["escalation_target"]
    
        )
    #Generate embedding from original message
    vector = embedding_client.embed_text(request.message_text)

    # Save embedding in SQlite

    save_embedding(
        message_id=request.message_id,
        vector=vector
    )
    #type(result)
    return {
        "status":"analyzed",
        "message_id": request.message_id,
        "original_message": request.message_text,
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
