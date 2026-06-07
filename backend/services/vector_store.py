"""
LexGuard Vector Store Service
ChromaDB HNSW-based vector store for clause similarity search.
Handles both the standard clause library and contract-specific clauses.
"""

import os
from typing import Optional

import chromadb


class LexGuardVectorStore:
    """
    Vector store using ChromaDB with HNSW indexing for fast similarity search.
    Manages two collections:
    - standard_clauses: Pre-built 500-clause Indian contract library
    - contract_clauses: Per-contract uploaded clauses (cleared after analysis)
    """

    def __init__(self, chroma_path: str = "./chroma_data"):
        self.chroma_path = chroma_path
        self._client: Optional[chromadb.PersistentClient] = None
        self._standard_collection = None
        self._contract_collection = None

    @property
    def client(self) -> chromadb.PersistentClient:
        """Lazy-initialize the ChromaDB client."""
        if self._client is None:
            os.makedirs(self.chroma_path, exist_ok=True)
            self._client = chromadb.PersistentClient(path=self.chroma_path)
        return self._client

    @property
    def standard_collection(self):
        """Get or create the standard clauses collection."""
        if self._standard_collection is None:
            self._standard_collection = self.client.get_or_create_collection(
                name="standard_clauses",
                metadata={
                    "hnsw:space": "cosine",
                }
            )
        return self._standard_collection

    @property
    def contract_collection(self):
        """Get or create the contract clauses collection."""
        if self._contract_collection is None:
            self._contract_collection = self.client.get_or_create_collection(
                name="contract_clauses",
                metadata={
                    "hnsw:space": "cosine",
                }
            )
        return self._contract_collection

    def upsert_standard_clauses(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict]
    ):
        """
        Upsert clauses into the standard library.
        Used by preload_library.py to build the knowledge base.
        """
        # ChromaDB has a max batch size; split if needed
        batch_size = 100
        for i in range(0, len(ids), batch_size):
            batch_ids = ids[i:i + batch_size]
            batch_embeddings = embeddings[i:i + batch_size]
            batch_documents = documents[i:i + batch_size]
            batch_metadatas = metadatas[i:i + batch_size]

            self.standard_collection.upsert(
                ids=batch_ids,
                embeddings=batch_embeddings,
                documents=batch_documents,
                metadatas=batch_metadatas,
            )

    def query_standard(
        self,
        embedding: list[float],
        n_results: int = 3
    ) -> list[dict]:
        """
        Query the standard clause library for similar clauses.
        Returns list of dicts with text, type, risk_tier, and similarity score.
        """
        if self.standard_collection.count() == 0:
            return []

        results = self.standard_collection.query(
            query_embeddings=[embedding],
            n_results=min(n_results, self.standard_collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        if not results or not results["documents"] or not results["documents"][0]:
            return []

        matches = []
        for i in range(len(results["documents"][0])):
            doc = results["documents"][0][i]
            metadata = results["metadatas"][0][i] if results["metadatas"][0] else {}
            distance = results["distances"][0][i] if results["distances"][0] else 1.0

            # Convert cosine distance to similarity score
            # ChromaDB cosine distance: 0 = identical, 2 = opposite
            similarity = max(0.0, 1.0 - (distance / 2.0))

            matches.append({
                "text": doc,
                "type": metadata.get("clause_type", "other"),
                "risk_tier": metadata.get("risk_tier", "STANDARD"),
                "risk_explanation": metadata.get("risk_explanation", ""),
                "similarity": round(similarity, 4),
            })

        # Sort by similarity descending
        matches.sort(key=lambda x: x["similarity"], reverse=True)
        return matches

    def upsert_contract_clauses(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict]
    ):
        """Upsert clauses from the currently-analyzed contract."""
        batch_size = 100
        for i in range(0, len(ids), batch_size):
            self.contract_collection.upsert(
                ids=ids[i:i + batch_size],
                embeddings=embeddings[i:i + batch_size],
                documents=documents[i:i + batch_size],
                metadatas=metadatas[i:i + batch_size],
            )

    def clear_contract_clauses(self):
        """Clear all contract-specific clauses (call between analyses)."""
        try:
            self.client.delete_collection("contract_clauses")
            self._contract_collection = None
        except Exception:
            pass

    def get_standard_count(self) -> int:
        """Return the number of clauses in the standard library."""
        try:
            return self.standard_collection.count()
        except Exception:
            return 0

    def health_check(self) -> str:
        """Check if ChromaDB is accessible."""
        try:
            count = self.standard_collection.count()
            return f"ok ({count} clauses)"
        except Exception as e:
            return f"error: {str(e)}"
        
    # Singleton instance
_vector_store_instance = None

def get_vector_store():
    """Get or create the global vector store instance."""
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = LexGuardVectorStore()
    return _vector_store_instance

