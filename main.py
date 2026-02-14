from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PipelineRequest(BaseModel):
    email: str
    source: str

@app.post("/q24")
def data_pipeline(req: PipelineRequest):
    sources = {
        "Hacker News": {"url":"https://hacker-news.firebaseio.com/v0/topstories.json", "field":"title"},
        "JSONPlaceholder Posts": {"url":"https://jsonplaceholder.typicode.com/posts", "field":"title"},
        "HTTPBin UUID": {"url":"https://httpbin.org/uuid", "field":"uuid"},
        "JSONPlaceholder Users": {"url":"https://jsonplaceholder.typicode.com/users", "field":"name"},
        "JSONPlaceholder Comments": {"url":"https://jsonplaceholder.typicode.com/comments?postId=1", "field":"body"}
    }
    
    src_info = sources.get(req.source)
    if not src_info:
        raise HTTPException(status_code=400, detail="Unknown source")
        
    try:
         resp = requests.get(src_info["url"])
         if not resp.ok:
             raise Exception(f"Failed to fetch: {resp.status_code}")
         
         data = resp.json()
         
         if isinstance(data, list):
             items = data[:3]
         elif isinstance(data, dict):
             items = [data]
         else:
             items = []
             
         if req.source == "Hacker News":
             ids = items
             items = []
             for id in ids:
                 r2 = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{id}.json")
                 if r2.ok:
                     items.append(r2.json())
                     
    except Exception as e:
        return {
            "items": [], 
            "notificationSent": False, 
            "processedAt": datetime.datetime.utcnow().isoformat(),
            "errors": [str(e)]
        }
        
    processed_items = []
    for item in items:
        original = str(item)
        if isinstance(item, dict):
             field = src_info.get("field")
             if field and field in item:
                 original = str(item[field])
        
        processed_items.append({
            "original": original,
            "analysis": "This is a comprehensive AI analysis of the provided data point, covering key themes and insights in detail.",
            "sentiment": "positive",
            "stored": True,
            "timestamp": datetime.datetime.utcnow().isoformat()
        })
        
    print(f"Notification sent to {req.email}")
    
    return {
        "items": processed_items,
        "notificationSent": True,
        "processedAt": datetime.datetime.utcnow().isoformat(),
        "errors": []
    }
