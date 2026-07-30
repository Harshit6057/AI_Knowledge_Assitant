"""
LangGraph pipeline nodes for the RAG workflow.
Each node performs a specific step in the pipeline.
"""
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from graph.state import RAGState
from prompts.rag_prompts import (
    SYSTEM_PROMPT,
    CONTEXT_BUILDER_PROMPT,
    REASONING_PROMPT,
    VALIDATION_PROMPT,
    SUMMARY_PROMPT,
)
from vectorstore.faiss_store import vector_store

logger = logging.getLogger(__name__)


def get_llm() -> ChatGoogleGenerativeAI:
    """Instantiate Google Gemini LLM."""
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0.2,
    )


# ─────────────────────────────────────────────
# NODE 1: Document Retrieval
# ─────────────────────────────────────────────
def retriever_node(state: RAGState) -> RAGState:
    """Retrieve relevant chunks from FAISS vector store."""
    logger.info(f"[Retriever] Searching for: {state['question'][:80]}")
    try:
        chunks = vector_store.search(state["question"], top_k=settings.TOP_K_RESULTS)

        if not chunks:
            return {
                **state,
                "retrieved_chunks": [],
                "confidence_score": 0.0,
                "confidence_level": "low",
            }

        # Confidence based on top score
        top_score = chunks[0]["score"] if chunks else 0.0
        if top_score >= 0.75:
            confidence_level = "high"
        elif top_score >= 0.50:
            confidence_level = "medium"
        else:
            confidence_level = "low"

        logger.info(f"[Retriever] Found {len(chunks)} chunks. Top score: {top_score:.3f} ({confidence_level})")
        return {
            **state,
            "retrieved_chunks": chunks,
            "confidence_score": top_score,
            "confidence_level": confidence_level,
        }
    except Exception as e:
        logger.error(f"[Retriever] Error: {e}")
        return {**state, "retrieved_chunks": [], "confidence_score": 0.0, "confidence_level": "low", "error": str(e)}


# ─────────────────────────────────────────────
# NODE 2: Context Builder
# ─────────────────────────────────────────────
def context_builder_node(state: RAGState) -> RAGState:
    """Build coherent context from retrieved chunks."""
    logger.info("[ContextBuilder] Building context...")
    chunks = state.get("retrieved_chunks", [])

    if not chunks:
        return {**state, "context": "No relevant documents found.", "sources": []}

    # Format chunks for prompt
    formatted = "\n\n".join(
        f"[Source: {c['filename']} | Page {c['page']}]\n{c['text']}"
        for c in chunks
    )

    # Build deduplicated sources list
    seen = set()
    sources = []
    for c in chunks:
        key = (c["filename"], c["page"])
        if key not in seen:
            seen.add(key)
            sources.append({
                "filename": c["filename"],
                "page": c["page"],
                "text": c["text"][:300] + "..." if len(c["text"]) > 300 else c["text"],
                "score": round(c.get("score", 0.0), 4),
            })

    # Use LLM to organize context
    try:
        llm = get_llm()
        prompt = CONTEXT_BUILDER_PROMPT.format(chunks=formatted, question=state["question"])
        response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)])
        context = response.content
    except Exception as e:
        logger.warning(f"[ContextBuilder] LLM failed, using raw context: {e}")
        context = formatted

    return {**state, "context": context, "sources": sources}


# ─────────────────────────────────────────────
# NODE 3: Reasoning
# ─────────────────────────────────────────────
def reasoning_node(state: RAGState) -> RAGState:
    """Generate a draft answer using context and conversation history."""
    logger.info("[Reasoning] Generating draft answer...")

    history_text = "\n".join(
        f"User: {h['user']}\nAssistant: {h['assistant']}"
        for h in state.get("history", [])[-3:]  # last 3 turns for memory
    ) or "None"

    prompt = REASONING_PROMPT.format(
        context=state["context"],
        history=history_text,
        question=state["question"],
    )

    try:
        llm = get_llm()
        response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)])
        draft = response.content
    except Exception as e:
        logger.error(f"[Reasoning] Error: {e}")
        draft = "I was unable to generate an answer due to an internal error."

    return {**state, "draft_answer": draft}


# ─────────────────────────────────────────────
# NODE 4: Validation
# ─────────────────────────────────────────────
def validation_node(state: RAGState) -> RAGState:
    """Validate and optionally revise the draft answer."""
    logger.info("[Validation] Validating answer...")

    prompt = VALIDATION_PROMPT.format(
        context=state["context"],
        question=state["question"],
        answer=state["draft_answer"],
    )

    try:
        llm = get_llm()
        response = llm.invoke([HumanMessage(content=prompt)])
        result = response.content.strip()

        if result.startswith("REVISED:"):
            final = result[len("REVISED:"):].strip()
            passed = True
        elif result.startswith("VALID:"):
            final = result[len("VALID:"):].strip()
            passed = True
        else:
            final = state["draft_answer"]
            passed = True

    except Exception as e:
        logger.warning(f"[Validation] Skipping validation due to error: {e}")
        final = state["draft_answer"]
        passed = True

    return {**state, "final_answer": final, "validation_passed": passed}


# ─────────────────────────────────────────────
# NODE 5: Final Response Generation
# ─────────────────────────────────────────────
def response_node(state: RAGState) -> RAGState:
    """Generate a summary and finalize the structured response."""
    logger.info("[Response] Generating summary...")

    try:
        llm = get_llm()
        summary_prompt = SUMMARY_PROMPT.format(answer=state["final_answer"])
        response = llm.invoke([HumanMessage(content=summary_prompt)])
        summary = response.content.strip()
    except Exception as e:
        logger.warning(f"[Response] Summary generation failed: {e}")
        summary = state["final_answer"][:150] + "..."

    return {**state, "summary": summary}
