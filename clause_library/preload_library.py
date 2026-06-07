"""
LexGuard Preload Library Script
Embeds all standard clauses into ChromaDB for fast similarity search.
Sources: SEBI (India) model agreements + SEC (USA) EDGAR filings, adapted for Indian law.
Run once before the hackathon: python preload_library.py
"""

import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.embedder import ClauseEmbedder
from backend.services.vector_store import LexGuardVectorStore


def load_all_clauses():
    """Load standard_clauses.json (sourced from SEBI/SEC) as the primary library."""
    json_path = os.path.join(os.path.dirname(__file__), "standard_clauses.json")
    with open(json_path, "r", encoding="utf-8") as f:
        clauses = json.load(f)

    print(f"Loaded {len(clauses)} quality-sourced clauses from SEBI/SEC")
    return clauses


def preload():
    """Load standard_clauses.json, embed all clauses, and store in ChromaDB."""
    clauses = load_all_clauses()

    # Initialize services
    chroma_path = os.getenv("CHROMA_PATH", "./chroma_data")
    # Make chroma_path relative to the project root, not this script
    if not os.path.isabs(chroma_path):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        chroma_path = os.path.join(project_root, chroma_path)

    embedder = ClauseEmbedder()
    vector_store = LexGuardVectorStore(chroma_path)

    # Embed all clauses in batches
    print("Embedding clauses...")
    clause_texts = [c["text"] for c in clauses]
    embeddings = embedder.embed_batch(clause_texts, batch_size=32)

    # Prepare data for upsert
    ids = [c["id"] for c in clauses]
    documents = [c["text"] for c in clauses]
    metadatas = [
        {
            "clause_type": c["clause_type"],
            "risk_tier": c["risk_tier"],
            "risk_explanation": c["risk_explanation"][:500],  # ChromaDB metadata value length limit
            "contract_type": c["contract_type"],
            "source": c.get("source", "")[:200],
        }
        for c in clauses
    ]

    # Upsert to ChromaDB
    print("Upserting to ChromaDB...")
    vector_store.upsert_standard_clauses(ids, embeddings, documents, metadatas)

    # Verify
    count = vector_store.get_standard_count()
    print(f"\nSuccessfully preloaded {count} clauses into ChromaDB")
    print(f"ChromaDB path: {chroma_path}")
    print(f"Sources: SEBI India + SEC USA (EDGAR filings)")

    # Test query
    print("\nTesting similarity search...")
    test_embedding = embeddings[0]
    results = vector_store.query_standard(test_embedding, n_results=3)
    for r in results:
        print(f"  [{r['risk_tier']}] sim={r['similarity']:.4f}: {r['text'][:80]}...")

    return count


if __name__ == "__main__":
    preload()
