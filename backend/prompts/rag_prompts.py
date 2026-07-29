"""
Prompt templates for the RAG LangGraph pipeline.
"""

SYSTEM_PROMPT = """You are an expert enterprise knowledge assistant. 
Your job is to answer employee questions accurately using only the provided document context.
Always cite sources. If the context doesn't contain the answer, clearly state that.
Be concise, professional, and helpful."""

CONTEXT_BUILDER_PROMPT = """Given the following retrieved document chunks, 
build a coherent context for answering the user's question.
Remove redundancy and organize logically.

Retrieved Chunks:
{chunks}

User Question: {question}

Organized Context:"""

REASONING_PROMPT = """You are an enterprise AI assistant. Answer the question based ONLY on the context below.

Context:
{context}

Conversation History:
{history}

Question: {question}

Instructions:
- Answer directly and professionally
- Reference specific documents when applicable
- If information is partial, acknowledge limitations
- Do not hallucinate or add information not in the context

Answer:"""

VALIDATION_PROMPT = """Review this answer for quality and accuracy against the context.

Context: {context}
Question: {question}
Draft Answer: {answer}

Check:
1. Does the answer directly address the question?
2. Is it supported by the context?
3. Is it professional and clear?

If the answer is good, respond with: VALID: <answer>
If it needs improvement, respond with: REVISED: <improved answer>"""

SUMMARY_PROMPT = """Provide a one-sentence summary of this answer:
{answer}

Summary:"""
