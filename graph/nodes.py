# graph/nodes.py

from llm.intent_parser import parse_intent
from tools.country_api import get_country_data
from llm.answer import generate_answer
from logger import get_logger

logger = get_logger(__name__)


def intent_node(state):
    """
    Step 1: Identify the country from the user's question.
    """
    question = state["question"]
    logger.info("intent_node | Parsing intent for question: %r", question)

    intent = parse_intent(question)

    state["country"] = intent.get("country")

    logger.info("intent_node | Parsed => country=%r", state["country"])

    return state


def tool_node(state):
    """
    Step 2: Call the REST Countries API and get all available data (fully dynamic).
    """
    country = state.get("country")
    logger.info("tool_node | Fetching API data for country: %r", country)

    if not country:
        logger.warning("tool_node | No country found in state — skipping API call")
        state["api_data"] = None
        return state

    data = get_country_data(country)

    state["api_data"] = data

    if data:
        logger.info("tool_node | API data retrieved successfully for %r (%d keys)", country, len(data))
    else:
        logger.warning("tool_node | API returned no data for %r", country)

    return state


def answer_node(state):
    """
    Step 3: Use the LLM to generate an answer from the question + all API data.
    """
    question = state["question"]
    api_data = state.get("api_data")

    logger.info(
        "answer_node | Generating answer | question=%r | api_data_present=%s",
        question, api_data is not None
    )

    answer = generate_answer(question, api_data)

    state["answer"] = answer

    logger.info("answer_node | Answer generated successfully")
    logger.debug("answer_node | Answer content: %s", answer)

    return state