"""LangGraph multi-agent orchestration graph.

Flow:
  START → summarizer → classifier → emoji_mapper → reasoner → evaluator
    ├─ accuracy >= threshold  → END
    └─ accuracy < threshold   → summarizer  (retry, up to MAX_RETRIES)
"""

from typing import Any

from langgraph.graph import END, StateGraph

from app.agent.agents.summarizer import SummarizerAgent
from app.agent.agents.classifier import ClassifierAgent
from app.agent.agents.emoji_mapper import EmojiMapperAgent
from app.agent.agents.reasoner import ReasonerAgent
from app.agent.agents.evaluator import EvaluatorAgent
from app.agent.state import EmotionGraphState
from app.core.config import get_settings

_settings = get_settings()

_summarizer = SummarizerAgent()
_classifier = ClassifierAgent()
_emoji_mapper = EmojiMapperAgent()
_reasoner = ReasonerAgent()
_evaluator = EvaluatorAgent()


def _should_retry(state: dict[str, Any]) -> str:
    score = state.get("accuracy_score", 0)
    retries = state.get("retry_count", 0)

    if score >= _settings.ACCURACY_THRESHOLD:
        return "end"
    if retries >= _settings.MAX_RETRIES:
        return "end"
    return "retry"


def build_graph() -> StateGraph:
    graph = StateGraph(EmotionGraphState)

    graph.add_node("summarizer", _summarizer.execute)
    graph.add_node("classifier", _classifier.execute)
    graph.add_node("emoji_mapper", _emoji_mapper.execute)
    graph.add_node("reasoner", _reasoner.execute)
    graph.add_node("evaluator", _evaluator.execute)

    graph.set_entry_point("summarizer")
    graph.add_edge("summarizer", "classifier")
    graph.add_edge("classifier", "emoji_mapper")
    graph.add_edge("emoji_mapper", "reasoner")
    graph.add_edge("reasoner", "evaluator")

    graph.add_conditional_edges(
        "evaluator",
        _should_retry,
        {"end": END, "retry": "summarizer"},
    )

    return graph.compile()


emotion_graph = build_graph()
