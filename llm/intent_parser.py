# llm/intent_parser.py

import json
import os
from typing import Dict

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from logger import get_logger

logger = get_logger(__name__)

# Lazy-load LLM to ensure env variables are loaded first
_llm = None


def get_llm():
    global _llm
    if _llm is None:
        logger.info("get_llm | Initialising ChatGroq LLM (lazy load)")
        _llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=os.getenv("GROQ_API_KEY")
        )
        logger.debug("get_llm | ChatGroq LLM instance created")
    else:
        logger.debug("get_llm | Reusing existing LLM instance")
    return _llm


INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intent parser for a country information assistant.
Your ONLY task is to extract the country name from the user's question.

Rules:
- Extract the country name exactly as it should be used in an API call
  (e.g. "United States" not "USA", "United Kingdom" not "UK")
- If no country is mentioned, return an empty string for the country

Respond ONLY with valid JSON in this exact format:
{{"country": "<country_name>"}}

Examples:
- "What is the capital of France?" -> {{"country": "France"}}
- "Tell me about India" -> {{"country": "India"}}
- "Population of Brazil?" -> {{"country": "Brazil"}}
- "What are the colors of the Australian flag?" -> {{"country": "Australia"}}
- "What currency does Japan use?" -> {{"country": "Japan"}}
"""),
    ("human", "{question}")
])


def parse_intent(question: str) -> Dict:
    """
    Use Groq LLM to extract the country name from the user question.
    No field extraction — fields are resolved dynamically from the API response.
    """
    logger.info("parse_intent | Received question: %r", question)

    chain = INTENT_PROMPT | get_llm()

    logger.debug("parse_intent | Invoking LLM chain")
    response = chain.invoke({"question": question})

    content = response.content.strip()
    logger.debug("parse_intent | Raw LLM response: %s", content)

    # Handle markdown code blocks
    if content.startswith("```"):
        logger.debug("parse_intent | Stripping markdown code block from response")
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    result = json.loads(content)
    logger.debug("parse_intent | Parsed JSON result: %s", result)

    parsed = {
        "country": result.get("country", ""),
    }

    logger.info("parse_intent | Result => country=%r", parsed["country"])

    return parsed
