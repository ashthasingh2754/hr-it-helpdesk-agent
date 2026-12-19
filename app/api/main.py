
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent.graph import run_helpdesk_agent


app = FastAPI(
    title="HR-IT Helpdesk Agent API",
    description=(
        "An AI-powered HR and IT helpdesk using RAG, "
        "LangGraph, PostgreSQL, MCP and guardrails."
    ),
    version="1.0.0",
)


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Employee's HR or IT question",
    )


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]
    tool_used: str
    allowed: bool


@app.get("/")
def home():
    return {
        "message": "HR-IT Helpdesk Agent API is running.",
        "status": "healthy",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = run_helpdesk_agent(request.message)
        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="The helpdesk agent could not process your request.",
        )
