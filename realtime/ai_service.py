from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis
import json
import os
import time
import google.generativeai as genai
from pymongo import MongoClient

app = FastAPI()

# Config
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
MONGO_HOST = os.getenv("MONGO_HOST", "mongodb")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemma-3-27b-it') 

# Connect to Redis & Mongo
r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)
mongo_client = MongoClient(f"mongodb://{MONGO_HOST}:27017/")
db = mongo_client["ecotwin"]
collection = db["telemetry"]

class ChatRequest(BaseModel):
    query: str
    context_type: str  # "live" or "history"
    building_id: str
    time_range_hours: int = 4

@app.post("/ask")
async def ask_gemini(req: ChatRequest):
    try:
        context_data = ""
        
        if req.context_type == "live":
            # Fetch latest data from Redis
            raw = r.get(f"live:{req.building_id}")
            context_data = f"Current Live Snapshot: {raw}" if raw else "No live data available."
                
        elif req.context_type == "history":
            # 1. Calculate the cutoff timestamp
            current_time = time.time()
            cutoff_timestamp = current_time - (req.time_range_hours * 3600)

            # 2. Query MongoDB
            limit = 30
            cursor = collection.find({
                "building_id": req.building_id,
                "timestamp_gen": {"$gte": cutoff_timestamp}
            }).sort("timestamp_gen", -1).limit(limit)
            
            docs = list(cursor)
            
            if not docs:
                context_data = f"No historical data found for {req.building_id} in the last {req.time_range_hours} hours."
            else:
                # Clean up the documents
                for doc in docs:
                    doc.pop('_id', None)      # Remove MongoDB ObjectId
                    doc.pop('raw_json', None) # Remove raw string data to save tokens
                
                # --- THE FIX IS HERE ---
                # default=str converts datetime objects to strings automatically
                context_data = (
                    f"Historical Telemetry (Last {req.time_range_hours} hours).\n"
                    f"Record Count: {len(docs)}\n"
                    f"Data Points: {json.dumps(docs, default=str)}" 
                )

        # Prompt Engineering
        system_prompt = """
        You are EcoBot, an AI Facility Manager.
        Analyze the provided telemetry data.
        1. Identify anomalies (Temp > 24C, CO2 > 1000ppm).
        2. Suggest energy saving actions.
        3. Be concise and specific to the building context provided.
        """
        
        full_prompt = f"{system_prompt}\n\nDATA CONTEXT:\n{context_data}\n\nUSER QUESTION:\n{req.query}"

        response = model.generate_content(full_prompt)
        return {"answer": response.text}

    except Exception as e:
        print(f"Error: {e}")
        # Return the actual error to the UI for debugging
        raise HTTPException(status_code=500, detail=str(e))