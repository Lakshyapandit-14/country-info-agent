# llm/answer.py

import json
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from logger import get_logger

logger = get_logger(__name__)

# Lazy-load a separate LLM instance for answer generation
_answer_llm = None


def _get_answer_llm():
    global _answer_llm
    if _answer_llm is None:
        logger.info("_get_answer_llm | Initialising ChatGroq LLM for answer generation")
        _answer_llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=os.getenv("GROQ_API_KEY"),
        )
    return _answer_llm


ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful country information assistant.
You will receive:
1. A user's question about a country
2. A JSON object containing ALL available data for that country (fetched from an API)

Your task:
- Find the fields in the data that are relevant to the user's question
- Compose a clear, concise, human-friendly answer using ONLY the provided data
- If the question asks about something not present in the data, say the information is unavailable
- Do NOT make up any facts — use only what is in the data
- Keep the answer short and to the point
- Do NOT output JSON; respond in plain natural language
"""),
    ("human", """Question: {question}

Available country data:
{country_data}""")
])


def generate_answer(question: str, api_data: dict | None) -> str:
    """
    Use the LLM to generate a natural-language answer by matching the
    user's question against whatever fields the API returned.

    Fully dynamic — no hardcoded field list, labels, or formatters.
    """
    logger.info(
        "generate_answer | question=%r | api_data_present=%s",
        question, api_data is not None,
    )

    if not api_data:
        logger.warning("generate_answer | api_data is None — returning fallback")
        return "Sorry, I couldn't find information for that country."

    # Convert the flat dict to a readable JSON string for the LLM
    data_str = json.dumps(api_data, indent=2, ensure_ascii=False, default=str)

    chain = ANSWER_PROMPT | _get_answer_llm()
    response = chain.invoke({
        "question": question,
        "country_data": data_str,
    })

    answer = response.content.strip()
    logger.info("generate_answer | LLM answer generated (%d chars)", len(answer))
    logger.debug("generate_answer | answer=%s", answer)

    return answer