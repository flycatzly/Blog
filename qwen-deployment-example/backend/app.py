from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import redis
import json
import uuid
from typing import Optional, Dict, Any

app = FastAPI(title="Qwen Model API", version="1.0.0")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# Model configuration
SUPPORTED_MODELS = {
    "qwen-7b": {
        "model_id": "Qwen/Qwen-7B-Chat",
        "max_length": 2048,
        "default_temperature": 0.7
    },
    "qwen-14b": {
        "model_id": "Qwen/Qwen-14B-Chat",
        "max_length": 4096,
        "default_temperature": 0.7
    },
    "qwen-72b": {
        "model_id": "Qwen/Qwen-72B-Chat",
        "max_length": 8192,
        "default_temperature": 0.7
    },
    "qwen3.5-plus": {
        "model_id": "Qwen/Qwen3.5-Plus",
        "max_length": 16384,
        "default_temperature": 0.7
    },
    "deepseek-v2": {
        "model_id": "deepseek-ai/DeepSeek-V2",
        "max_length": 16384,
        "default_temperature": 0.7
    },
    "deepseek-v2.5": {
        "model_id": "deepseek-ai/DeepSeek-V2.5",
        "max_length": 16384,
        "default_temperature": 0.7
    }
}

class ChatRequest(BaseModel):
    prompt: str
    model: str = "qwen-7b"
    max_tokens: int = 512
    temperature: float = 0.7

class ChatResponse(BaseModel):
    id: str
    model: str
    response: str
    tokens_used: int

# Global variables to store loaded model and tokenizer
current_model_name = None
tokenizer = None
model = None

def load_model(model_name: str):
    global tokenizer, model, current_model_name
    
    if model_name not in SUPPORTED_MODELS:
        raise ValueError(f"Model {model_name} is not supported")
    
    config = SUPPORTED_MODELS[model_name]
    model_id = config["model_id"]
    
    # Load tokenizer and model
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True
    ).eval()
    
    current_model_name = model_name
    print(f"Model {model_name} loaded successfully")

@app.get("/")
def read_root():
    return {"message": "Qwen Model API is running"}

@app.get("/models")
def get_supported_models():
    """Get list of supported models"""
    return {"models": list(SUPPORTED_MODELS.keys())}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Generate response using the specified model"""
    global current_model_name, tokenizer, model
    
    if request.model not in SUPPORTED_MODELS:
        raise HTTPException(status_code=400, detail=f"Model {request.model} is not supported")
    
    # Load model if not already loaded or if different model is requested
    if current_model_name != request.model:
        try:
            load_model(request.model)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error loading model: {str(e)}")
    
    try:
        # Tokenize input
        inputs = tokenizer(request.prompt, return_tensors="pt")
        
        # Generate response
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=request.max_tokens,
                temperature=request.temperature,
                pad_token_id=tokenizer.eos_token_id
            )
        
        # Decode output
        response_text = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
        
        # Create response
        response_id = str(uuid.uuid4())
        tokens_used = len(tokenizer.encode(response_text))
        
        response = ChatResponse(
            id=response_id,
            model=request.model,
            response=response_text,
            tokens_used=tokens_used
        )
        
        # Store in cache
        redis_client.setex(f"response:{response_id}", 3600, response.json())
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "loaded_model": current_model_name}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)