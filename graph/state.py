# graph/state.py

from typing import TypedDict, Optional, Dict, Any


class AgentState(TypedDict):
    question: str
    country: Optional[str]
    api_data: Optional[Dict[str, Any]]
    answer: Optional[str]