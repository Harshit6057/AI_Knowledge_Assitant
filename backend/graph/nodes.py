"""
LangGraph pipeline nodes for the RAG workflow.
Each node performs a specific step in the pipeline.

Optimized for free-tier API limits: only 2 LLM calls per query.
  - Retriever:       FAISS semantic search (no LLM)
  - ContextBuilder:  formats raw chunks (no LLM)
  - Reasoning:       LLM call #1 — generates answer
  - Validation:      rule-based check (no LLM)
  - Response:        LLM call #2 — generates summary
"""
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from graph.state import RAGState
from prompts.rag_prompts import (
    SYSTEM_PROMPT,
    REASONING_PROMPT,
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
        max_retries=2,
    )


# ─────────────────────────────────────────────
# NODE 1: Document Retrieval  (no LLM)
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
# NODE 2: Context Builder  (no LLM — saves quota)
# ─────────────────────────────────────────────
def context_builder_node(state: RAGState) -> RAGState:
    """Format retrieved chunks into structured context without an LLM call."""
    logger.info("[ContextBuilder] Building context from chunks...")
    chunks = state.get("retrieved_chunks", [])

    if not chunks:
        return {**state, "context": "No relevant documents found.", "sources": []}

    # Build formatted context string
    context = "\n\n".join(
        f"[Source: {c['filename']} | Page {c['page']}]\n{c['text']}"
        for c in chunks
    )

    # Deduplicated sources list
    seen: set = set()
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

    return {**state, "context": context, "sources": sources}


# ─────────────────────────────────────────────
# NODE 3: Reasoning  (LLM call #1)
# ─────────────────────────────────────────────
def reasoning_node(state: RAGState) -> RAGState:
    """Generate answer using context and conversation history."""
    logger.info("[Reasoning] Generating answer...")

    history_text = "\n".join(
        f"User: {h['user']}\nAssistant: {h['assistant']}"
        for h in state.get("history", [])[-3:]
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
        logger.error(f"[Reasoning] LLM error: {e}")
        draft = f"I was unable to generate an answer. Error: {str(e)[:200]}"

    return {**state, "draft_answer": draft}


# ─────────────────────────────────────────────
# NODE 4: Validation  (rule-based — no LLM)
# ─────────────────────────────────────────────
def validation_node(state: RAGState) -> RAGState:
    """Rule-based validation — no LLM call to preserve quota."""
    logger.info("[Validation] Validating answer...")

    draft = state.get("draft_answer", "")
    passed = bool(draft and len(draft.strip()) > 10)

    # If draft is an error message, mark low confidence
    if draft.startswith("I was unable"):
        return {**state, "final_answer": draft, "validation_passed": False}

    return {**state, "final_answer": draft, "validation_passed": passed}


# ─────────────────────────────────────────────
# NODE 5: Response Generation  (LLM call #2)
# ─────────────────────────────────────────────
def response_node(state: RAGState) -> RAGState:
    """Generate a one-sentence summary of the final answer."""
    logger.info("[Response] Generating summary...")

    try:
        llm = get_llm()
        summary_prompt = SUMMARY_PROMPT.format(answer=state["final_answer"])
        response = llm.invoke([HumanMessage(content=summary_prompt)])
        summary = response.content.strip()
    except Exception as e:
        logger.warning(f"[Response] Summary failed, using truncated answer: {e}")
        # Graceful fallback — don't fail the whole pipeline
        answer = state["final_answer"]
        summary = answer[:150].rstrip() + ("..." if len(answer) > 150 else "")

    return {**state, "summary": summary}
