# api.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from graph.graph import build_graph
from logger import get_logger

load_dotenv()

logger = get_logger(__name__)

app = FastAPI(
    title="Country Info Agent API",
    description="Ask questions about any country - capital, population, currency & more!",
    version="1.0.0"
)

# Build graph once
logger.info("Building LangGraph workflow at startup")
graph = build_graph()
logger.info("LangGraph workflow ready")


class QuestionRequest(BaseModel):
    question: str

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is the capital of India?"
            }
        }


class AnswerResponse(BaseModel):
    question: str
    country: str | None
    api_data: dict | None
    answer: str | None


@app.get("/")
def root():
    logger.debug("Root endpoint called")
    return {"message": "Country Info Agent API is running!", "docs": "/docs"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    """
    Ask a question about any country.
    Returns country info like capital, population, currency.
    """
    logger.info("POST /ask received | question=%r", request.question)

    if not request.question.strip():
        logger.warning("Empty question received — rejecting with 400")
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        state = {
            "question": request.question,
            "country": None,
            "api_data": None,
            "answer": None
        }

        logger.debug("Invoking graph for question: %r", request.question)
        result = graph.invoke(state)
        logger.info(
            "Graph completed | country=%r",
            result.get("country")
        )

        return AnswerResponse(
            question=request.question,
            country=result.get("country"),
            api_data=result.get("api_data"),
            answer=result.get("answer")
        )

    except Exception as e:
        logger.exception("Unhandled error while processing question: %r", request.question)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health_check():
    logger.debug("Health check endpoint called")
    return {"status": "healthy"}
