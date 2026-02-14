import google.generativeai as genai
import json
import PIL.Image
from io import BytesIO
#python -m streamlit run ta_da_app.py
def extract_bill_details(api_key, image_bytes):
    """
    Uses multiple API keys and models to bypass quota limits.
    """
    # List of all keys provided by the user
    keys = [
        "AIzaSyCV3APUXj3EWftk-6IFFms9YZFp2RppxRI",
        "AIzaSyA1GTdt_v5bSD5u77ZXED13G7lcr2XfbEI",
        "AIzaSyC9C1JbkzWQsfCeu4ii1w16182eUScOK9s"
    ]
    
    # Models to try in order
    candidate_models = ['gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-2.5-flash', 'gemini-1.5-flash-8b']
    
    last_error = ""
    attempt_log = []
    
    for current_key in keys:
        key_suffix = current_key[-4:]
        try:
            genai.configure(api_key=current_key)
            
            for model_name in candidate_models:
                try:
                    # Some models might need the full path
                    model_id = model_name if "/" in model_name else f"models/{model_name}"
                    model = genai.GenerativeModel(model_id)
                    img = PIL.Image.open(BytesIO(image_bytes))
                    
                    prompt = """
                    You are an expert at reading travel/expense bills for TA/DA claims in India.
                    Extract the following from the image and return ONLY a JSON object.
                    
                    Fields:
                    - "bill_type": "Journey" (for travel, rides, fuel) or "Food" (for restaurant, food, feeding).
                    - "day": Integer (1-31).
                    - "month": Integer (1-12).
                    - "year": Integer (e.g. 2026).
                    - "from_loc": Starting location (only for Journey).
                    - "mid_stop": Any intermediate stop (only for Journey).
                    - "final_dest": Final destination (only for Journey).
                    - "purpose": Reason for trip or meal.
                    - "vehicle_type": Bike, Car, Auto, Taxi, Bus, or Train (only for Journey).
                    - "rate_per_km": Numeric rate per KM (only if mentioned).
                    - "distance": Numeric distance in KM (only if mentioned).
                    - "food_amt": Amount for food/feeding (if bill_type is "Food" or food mentioned).
                    - "rent_amt": Room rent amount.
                    - "ticket_amt": Air/Train ticket cost.
                    - "local_mode": Mode of local transport (e.g. Rickshaw, Auto).
                    - "local_amt": Amount for local transport.
                    - "amount": Total bill amount.
                    
                    Important: 
                    1. Categorize correctly as "Journey" or "Food".
                    2. If it's a Rapido/Uber/Ola ride, it's a "Journey". 
                    3. If it's a restaurant bill, it's "Food".
                    4. Return ONLY the JSON object.
                    """
                    
                    response = model.generate_content([prompt, img])
                    text = response.text.strip()
                    
                    # If we got here, it worked!
                    if text.startswith("```"):
                        text = text.split("```")[1]
                        if text.startswith("json"):
                            text = text[4:].strip()
                    
                    return json.loads(text)
                    
                except Exception as e:
                    err_msg = str(e)
                    attempt_log.append(f"Key ..{key_suffix} Node {model_name}: {err_msg[:60]}")
                    # Try next model regardless of error type
                    continue 
                    
        except Exception as e:
            attempt_log.append(f"Key ..{key_suffix} Config Error: {str(e)[:60]}")
            continue

    return {"error": "All attempts failed.", "details": attempt_log}
