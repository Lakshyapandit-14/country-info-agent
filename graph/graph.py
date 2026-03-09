# graph/graph.py

from langgraph.graph import StateGraph, END

from .state import AgentState
from .nodes import intent_node, tool_node, answer_node
from logger import get_logger

logger = get_logger(__name__)


def build_graph():
    """
    Builds and compiles the LangGraph workflow for the Country AI Agent.
    """
    logger.info("Building LangGraph StateGraph")

    # Create graph with shared state
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("intent_identification", intent_node)
    workflow.add_node("tool_invocation", tool_node)
    workflow.add_node("answer_synthesis", answer_node)
    logger.debug("Nodes added: intent_identification, tool_invocation, answer_synthesis")

    # Define flow
    workflow.set_entry_point("intent_identification")

    workflow.add_edge("intent_identification", "tool_invocation")
    workflow.add_edge("tool_invocation", "answer_synthesis")
    workflow.add_edge("answer_synthesis", END)
    logger.debug("Edges defined and entry point set")

    # Compile graph
    app = workflow.compile()
    logger.info("LangGraph workflow compiled successfully")

    return app
