# main.py

from dotenv import load_dotenv
load_dotenv()

from logger import get_logger
from graph.graph import build_graph

logger = get_logger(__name__)


def main():
    logger.info("Country Agent CLI starting up")

    # Build the LangGraph agent
    app = build_graph()
    logger.debug("Graph built successfully")

    # Get user input
    question = input("Ask a question about a country: ")
    logger.info("User question received: %s", question)

    # Initial state
    state = {
        "question": question,
        "country": None,
        "api_data": None,
        "answer": None
    }

    # Run the graph
    logger.debug("Invoking graph with initial state")
    result = app.invoke(state)
    logger.info("Graph execution completed")

    # Print final answer
    print("\nAnswer:")
    print(result["answer"])
    logger.info("Final answer delivered to user")


if __name__ == "__main__":
    main()
