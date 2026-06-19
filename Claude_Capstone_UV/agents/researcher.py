import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from backend.vector_store import search_chunks


def researcher_agent(state: AgentState) -> AgentState:
    """
    Research Agent: retrieves relevant evidence from the knowledge base.
    """
    start = time.time()
    print("\n[Research Agent] Retrieving evidence...")

    query = state["query"]
    results = search_chunks(query, top_k=5)

    chunks = []
    if results and results["documents"]:
        for i, doc in enumerate(results["documents"][0]):
            metadata = results["metadatas"][0][i]
            chunks.append({
                "source": metadata["file_name"],
                "chunk": metadata["chunk_number"],
                "content": doc
            })

    state["retrieved_chunks"] = chunks
    state["execution_trace"].append({
        "agent": "Research Agent",
        "status": "completed",
        "chunks_retrieved": len(chunks),
        "duration": round(time.time() - start, 2)
    })

    print(f"[Research Agent] Retrieved {len(chunks)} chunks.")
    return state