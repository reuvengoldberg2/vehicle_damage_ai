import json
import httpx
import re


API_URL = "https://data.gov.il/api/3/action/datastore_search"

DATASETS = [
    {
        "name": "public_transport",
        "resource_id": "cf29862d-ca25-4691-84f6-1be60dcb4a1e"
    },
    {
        "name": "private_commercial",
        "resource_id": "053cea08-09bc-40ec-8f7a-156f0677aff3"
    }
]


def extract_vehicle_number(message: str) -> str|None:
    """
    Extract an israeli vehicle number from message.
    """

    #pattern = r"(?:bus|vehicle|car|רכב|אוטובוס)\s*(?:is\s*)?[:#-]?\s*(\d{7,8})"
    pattern = r"(?:bus|vehicle|car|אוטובוס|רכב)(?:\s+number)?\s*(?:is\s*)?[:#-]?\s*(\d{7,8})"
    match = re.search(pattern,message,re.IGNORECASE)

    if match:
        return match.group(1)


    return None



def check_vehicle_number(vehicle_number: str) -> dict:
    """
    Check whether a vehicle registration number
    exists in the Ministry of Transport database.
    """

    normalized_number = "".join(
        char for char in str(vehicle_number)
        if char.isdigit()
    )

    if not normalized_number:
        return {
            "status": "INVALID",
            "vehicle_number": normalized_number,
            "message": "Vehicle number is empty or invalid."
        }

    errors = []

    with httpx.Client(timeout=15.0) as client:

        for dataset in DATASETS:

            params = {
                "resource_id": dataset["resource_id"],
                "filters": json.dumps({
                    "mispar_rechev": int(normalized_number)
                }),
                "limit": 1
            }
            print("REQUEST URL:",API_URL)
            print("Request PARAMS",params)

            try:
                response = client.get(
                    API_URL,
                    params=params
                )

                print("FINAL URL:",response.url)
                print("HTTP STATUS:",response.status_code)
                print("RESPONSE TEXT:",response.text[:500])
                response.raise_for_status()

                data = response.json()

                if data.get("success") is not True:
                    raise RuntimeError("API request was unsuccessful")

                records = data.get("result", {}).get("records", [])

                if records:
                    return {
                        "status": "VALID",
                        "vehicle_number": normalized_number,
                        "dataset": dataset["name"],
                        "vehicle": records[0],
                        "message": "Vehicle number found."
                    }

            except (httpx.HTTPError, ValueError, RuntimeError) as exc:
                print(f"DATASET ERROR:", dataset["name"])
                print(f"ERROR TYPE:",type(exc).__name__)
                print("ERROR DETAILS:",str(exc))
                print("ERROR REPR:",repr(exc))
                errors.append(f"{dataset['name']}: {exc}")

    if errors:
        return {
            "status": "LOOKUP_ERROR",
            "vehicle_number": normalized_number,
            "errors": errors,
            "message": "Could not verify vehicle number. Please try again."
        }

    return {
        "status": "INVALID",
        "vehicle_number": normalized_number,
        "message": "Vehicle number was not found."
    }

#from app.vehicle_lookup import check_vehicle_number
#result = check_vehicle_number("9386")
#print ("\nVehicle verification result:")
#print(result)
#print(extract_vehicle_number("Bus 9386381 has a damage error"))
