"""
LangGraph workflow definition.
Compiles the 5-node RAG pipeline into an executable graph.
"""
import logging
from langgraph.graph import StateGraph, END

from graph.state import RAGState
from graph.nodes import (
    retriever_node,
    context_builder_node,
    reasoning_node,
    validation_node,
    response_node,
)

logger = logging.getLogger(__name__)


def build_rag_graph():
    """Build and compile the LangGraph RAG pipeline."""
    workflow = StateGraph(RAGState)

    # Register nodes
    workflow.add_node("retriever", retriever_node)
    workflow.add_node("context_builder", context_builder_node)
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("response", response_node)

    # Define edges (linear pipeline)
    workflow.set_entry_point("retriever")
    workflow.add_edge("retriever", "context_builder")
    workflow.add_edge("context_builder", "reasoning")
    workflow.add_edge("reasoning", "validation")
    workflow.add_edge("validation", "response")
    workflow.add_edge("response", END)

    graph = workflow.compile()
    logger.info("LangGraph RAG pipeline compiled successfully.")
    return graph


# Singleton compiled graph
rag_graph = build_rag_graph()
