import httpx 
import json
import re
from app.schemas import DamageReport

def extract_vehicle_number(message: str) -> str|None:
    match = re.search(
        r'\b(?:bus|vehicle)\s+(\d{5,10})\b',
        message,
        re.IGNORECASE
    )

    if match:
        return(match.group(1))
    return None

class OllamaClient:

    def __init__(
            self,
            base_url="http://localhost:11434",
            model_name="qwen2.5:1.5b"
            #model_name="qwen3.5:2b"
    ):

        # Initialize the client configuration
        self.base_url = base_url
        self.model_name = model_name

    def analyze(self,message):

        #Ollama API endpoint

        url = f"{self.base_url}/api/chat"

        prompt = f"""
        You are vehicle damage information extraction assistant system.

        Extract the following information from message according to these rules::
        1. vehicle_number:
           Extract the bus or vehicle identification number.
           Example : "Bus 9386381"  means vehicle_number = "9386381"
        2. damage_type
           Identify the damaged component.
           Example ; "damage  right mirror" means damage_type = "mirror"
        3. damaage_location
           Identify which  side or position is damaged.
           Example : "damaged rigth mirror" means damage_location = "right side".
        4. priority
           Use Medium for ordinary physical damage.
           Use HIGH for damage that may effect vehicle safety.
           Use CCRYTICAL only for immediate serious danger.
           Use LOW only for minor cosmetic damage.
        5. description:
           Provide a short description of the damage.

        6. Priority must be one of:
           LOW,MEDIUM,HIGH,CRITICAL.
        
        7. DAMAGE TYPE CLASSIFICATION:
        You must classify the damage into exactly one of these categories:

        - BUMPER
        - TIRE
        - MIRROR
        - WINDSHIELD
        Examples:
        "bumper damage" --> BUMPER
        "front bumper is broken" _> BUMPER
        "damaged side mirror" -> MIRROR
        "cracked winshield" -> WINDSHIELD
        Return only category name.
        if damage doesnot match any category,return null.

        If information is missing , use null for optional fields.
        Do not invent information.

        Return only valid JSON.
        
        Message:
        {message}
        """
        payload = {
             "model": self.model_name,
             "messages": [
             {
                 "role": "user",
                 "content": prompt
             }
        ],
        "format": DamageReport.model_json_schema(),
        "stream": False,
        "options" : {
            "temperature" : 0
        }
        }
        #Request body

       

        #Send HTTP Post request to Ollama
        response = httpx.post(url,json=payload,timeout=300.0)
    
        #Raise an error if Ollama returns anHTTP error

        response.raise_for_status()

        #Extract AI response

        result = response.json()
        
        ai_json = result["message"]["content"]
        if isinstance(ai_json,str):
            data = json.loads(ai_json)
        elif isinstance(ai_json,dict):
            data = ai_json
        else:
            raise  TypeError(
                f"Unexpected AI response type: {type(ai_json).__name__}"

            )
        #Parse json into a Python dictionary
        #data = json.loads(ai_json)

        #Validate the dictionbary using Pydantic
        report = DamageReport.model_validate(data)
        if  report.vehicle_number is None:
            report.vehicle_number = extract_vehicle_number(message)
        return report
        # result["message"]["content"]
#if __name__ == "__main__":
#    test_message = "Bus 9386381 has a damageed right mirror."
#    result = extract_vehicle_number(test_message)
#    print("Test message:",test_message)
#    print("Extract vehicle number:",result)