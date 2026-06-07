"""
Script to preload the standard clause library into ChromaDB.
Run this during Docker build or as a startup task.

Loads standard_clauses.json, creates a ChromaDB collection with HNSW
settings (space=cosine, ef_construction=200, m=16), embeds all clauses
using sentence-transformers, adds them with metadata, and prints stats.
"""

import json
import os
import sys
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CLAUSE_FILE = Path(__file__).parent / "data" / "standard_clauses.json"
PERSIST_DIR = os.environ.get("CHROMA_PERSIST_DIR", "/app/chroma_data")
COLLECTION_NAME = "standard_clauses"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# HNSW index parameters
HNSW_SPACE = "cosine"
HNSW_EF_CONSTRUCTION = 200
HNSW_M = 16


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_clauses(filepath: Path) -> list[dict]:
    """Load standard clauses from the JSON file.
    
    Supports both v1 (dict with category-keyed clauses) and v2 (list of 500 clauses)
    formats from standard_clauses.json.
    """
    if not filepath.exists():
        print(f"[WARN] Clause file not found at {filepath} — skipping preload.")
        return []

    with open(filepath, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    # v2 format: list of clause objects under "standard_clauses" key
    if isinstance(data, dict) and "standard_clauses" in data:
        sc = data["standard_clauses"]
        if isinstance(sc, list):
            return sc
        elif isinstance(sc, dict):
            # v1 format: dict with category keys
            clauses = []
            for cat_key, clause_data in sc.items():
                if isinstance(clause_data, dict):
                    clause_data.setdefault("category", cat_key)
                    clauses.append(clause_data)
            return clauses

    # Flat list format
    if isinstance(data, list):
        return data

    print(f"[WARN] Unexpected structure in {filepath}.")
    return []


def build_documents_and_metadata(clauses: list[dict]):
    """
    Convert raw clause dicts into parallel lists of documents, metadatas,
    and ids suitable for ChromaDB's add() method.
    """
    documents: list[str] = []
    metadatas: list[dict] = []
    ids: list[str] = []

    for idx, clause in enumerate(clauses):
        # The text to embed — prefer an explicit "text" field, fall back to
        # "clause_text", then "content".
        text = (
            clause.get("text")
            or clause.get("clause_text")
            or clause.get("content")
            or ""
        ).strip()

        if not text:
            print(f"[WARN] Clause at index {idx} has no embeddable text — skipping.")
            continue

        documents.append(text)
        ids.append(clause.get("id", f"clause_{idx}"))

        metadata: dict = {}
        for field in ("contract_type", "category", "label", "risk_level", "jurisdiction", "source", "title"):
            value = clause.get(field)
            if value is not None:
                metadata[field] = str(value)
        
        # Store applicable_laws as JSON string
        if "applicable_laws" in clause:
            metadata["applicable_laws"] = json.dumps(clause["applicable_laws"])
        if "risk_reason" in clause:
            metadata["risk_reason"] = clause["risk_reason"]
        if "suggested_fix" in clause:
            metadata["suggested_fix"] = clause["suggested_fix"]

        metadatas.append(metadata)

    return documents, metadatas, ids


def embed_and_store(documents: list[str], metadatas: list[dict], ids: list[str]) -> int:
    """Embed documents with sentence-transformers and upsert into ChromaDB."""
    if not documents:
        return 0

    # Initialise the embedding model
    print(f"[INFO] Loading embedding model '{EMBEDDING_MODEL}'...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    print(f"[INFO] Embedding {len(documents)} clause(s)...")
    embeddings = model.encode(documents, show_progress_bar=True, batch_size=64).tolist()

    # Initialise ChromaDB with persistent storage
    print(f"[INFO] Initialising ChromaDB at '{PERSIST_DIR}'...")
    client = chromadb.PersistentClient(
        path=PERSIST_DIR,
        settings=Settings(anonymized_telemetry=False),
    )

    # Create or get the collection with HNSW configuration
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": HNSW_SPACE,
            "hnsw:construction_ef": HNSW_EF_CONSTRUCTION,
            "hnsw:M": HNSW_M,
        },
    )

    # Upsert documents (safe to re-run)
    print(f"[INFO] Adding {len(documents)} clause(s) to collection '{COLLECTION_NAME}'...")
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return collection.count()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print(" LexGuard — Standard Clause Library Preloader")
    print("=" * 60)

    # 1. Load clauses
    clauses = load_clauses(CLAUSE_FILE)
    if not clauses:
        print("[INFO] No clauses to preload. Exiting gracefully.")
        return

    print(f"[INFO] Loaded {len(clauses)} clause(s) from {CLAUSE_FILE}")

    # 2. Prepare documents, metadata, ids
    documents, metadatas, ids = build_documents_and_metadata(clauses)
    if not documents:
        print("[INFO] No valid clauses with text found. Exiting gracefully.")
        return

    print(f"[INFO] Prepared {len(documents)} document(s) for embedding.")

    # 3. Embed and store
    count = embed_and_store(documents, metadatas, ids)

    # 4. Print statistics
    print()
    print("-" * 60)
    print(f"  Collection : {COLLECTION_NAME}")
    print(f"  Total items: {count}")
    print(f"  Persist dir: {PERSIST_DIR}")
    print(f"  HNSW config: space={HNSW_SPACE}, ef_construction={HNSW_EF_CONSTRUCTION}, m={HNSW_M}")
    print(f"  Embed model: {EMBEDDING_MODEL}")
    print("-" * 60)
    print("[INFO] Preload complete.")


if __name__ == "__main__":
    main()
