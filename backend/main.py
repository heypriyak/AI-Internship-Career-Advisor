from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
from rag_pipeline_demo import DemoRAGPipeline
from config import get_settings

# Initialize FastAPI app
app = FastAPI(
    title="AI Internship Career Chatbot",
    description="RAG-powered chatbot for internship and career guidance",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
settings = get_settings()
rag_pipeline = DemoRAGPipeline()


# Request/Response models
class ChatRequest(BaseModel):
    query: str
    conversation_history: Optional[List[Dict[str, str]]] = None
    stream: Optional[bool] = False


class ChatResponse(BaseModel):
    response: str
    sources: List[Dict]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str


# API Endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint with API information."""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for RAG-powered responses.
    
    Args:
        request: ChatRequest with query and optional conversation history
        
    Returns:
        ChatResponse with AI-generated answer and source documents
    """
    try:
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Generate response using RAG pipeline
        result = rag_pipeline.generate_response(
            query=request.query,
            conversation_history=request.conversation_history
        )
        
        return {
            "response": result["response"],
            "sources": result["sources"]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint for real-time responses.
    
    Args:
        request: ChatRequest with query and optional conversation history
        
    Returns:
        StreamingResponse with SSE events
    """
    try:
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        async def generate():
            for chunk in rag_pipeline.stream_response(
                query=request.query,
                conversation_history=request.conversation_history
            ):
                yield f"data: {json.dumps(chunk)}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@app.get("/stats")
async def get_stats():
    """Get basic statistics about the knowledge base."""
    try:
        # You can enhance this to query Azure AI Search for index stats
        return {
            "index_name": settings.azure_search_index_name,
            "top_k_results": settings.top_k_results,
            "chunk_size": settings.chunk_size,
            "status": "operational"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")


# Run the application
if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print(f"Starting {settings.app_name}")
    print("=" * 60)
    print(f"API docs: http://localhost:8000/docs")
    print(f"Health check: http://localhost:8000/health")
    print("=" * 60)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
