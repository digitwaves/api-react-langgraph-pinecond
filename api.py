# ============================================
# FASTAPI LAYER FOR RAG SYSTEM
# ============================================
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from pydantic import BaseModel
from lgdemo import LangGraphService

# Create FastAPI app
app = FastAPI()

# Initialize RAG service (runs once)
rag = LangGraphService()

# Request format
class QueryRequest(BaseModel):
    question: str

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow React
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#use this for production with specific origins
#allow_origins=[
#    "http://localhost:3000",
#    "https://yourdomain.com"
#]

# Root test endpoint
@app.get("/")
def home():
    return {"message": "RAG API is running"}

# Main endpoint
@app.post("/ask")
def ask_question(request: QueryRequest):
    answer = rag.ask(request.question)

    return {
        "question": request.question,
        "answer": answer
    }