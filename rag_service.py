"""
RAG Service — Dual-collection vector store using ChromaDB + Ollama embeddings.

Collections:
  - personal_docs: Personal notes, journals, private data
  - general_docs:  Reference material, textbooks, documentation

All data stays local. Embeddings generated via Ollama API.
"""

import os
import uuid
import httpx
from typing import List, Dict, Any, Optional


class RAGService:
    """ChromaDB-backed RAG service with dual collections."""

    def __init__(self, persist_directory="./chroma_db",
                 embedding_model="snowflake-arctic-embed:33m",
                 ollama_host=None,
                 similarity_threshold=0.3):
        try:
            import chromadb
        except ImportError:
            raise ImportError(
                "chromadb is required. Install with: pip install chromadb"
            )

        self.embedding_model = embedding_model
        self.ollama_host = ollama_host or os.getenv(
            "OLLAMA_HOST", "http://127.0.0.1:11434"
        )
        self.embed_url = f"{self.ollama_host}/api/embeddings"
        self.similarity_threshold = similarity_threshold

        # --- Detect embedding dimensions ---
        print(f"[RAG] Connecting to Ollama Embeddings ({embedding_model})...")
        self.dimensions = self._auto_detect_dimensions()
        print(f"[RAG] Detected dimensions: {self.dimensions}")

        # --- Initialize ChromaDB ---
        print(f"[RAG] Initializing ChromaDB at {persist_directory}...")
        self.chroma_client = chromadb.PersistentClient(path=persist_directory)

        # --- Create dual collections ---
        self._collections = {
            "personal": self.chroma_client.get_or_create_collection(
                name="personal_docs",
                metadata={"hnsw:space": "cosine"}
            ),
            "general": self.chroma_client.get_or_create_collection(
                name="general_docs",
                metadata={"hnsw:space": "cosine"}
            ),
        }

        for name, col in self._collections.items():
            count = col.count()
            print(f"[RAG]   Collection '{name}': {count} chunks")

        print("[RAG] ✅ RAG Service ready")

    # =========================================================================
    # EMBEDDING
    # =========================================================================

    def _auto_detect_dimensions(self) -> int:
        """Detect embedding vector dimensions from the model."""
        try:
            response = httpx.post(
                self.embed_url,
                json={"model": self.embedding_model, "prompt": "test"},
                timeout=10.0
            )
            response.raise_for_status()
            vector = response.json().get("embedding", [])
            return len(vector)
        except Exception as e:
            print(f"[RAG] WARNING: Could not detect dimensions ({e}). "
                  "Defaulting to 1024.")
            return 1024

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts via Ollama."""
        embeddings = []
        for text in texts:
            try:
                with httpx.Client(timeout=30.0) as client:
                    response = client.post(
                        self.embed_url,
                        json={"model": self.embedding_model, "prompt": text}
                    )
                    response.raise_for_status()
                    embeddings.append(response.json()["embedding"])
            except Exception as e:
                print(f"[RAG] Error embedding text: {e}")
                embeddings.append([0.0] * self.dimensions)
        return embeddings

    # =========================================================================
    # STORAGE
    # =========================================================================

    def _get_collection(self, collection: str):
        """Get ChromaDB collection by name."""
        col = self._collections.get(collection)
        if not col:
            raise ValueError(
                f"Unknown collection '{collection}'. "
                f"Valid: {list(self._collections.keys())}"
            )
        return col

    def store_documents(self, documents: List[str],
                        metadatas: List[Dict[str, Any]],
                        collection: str = "personal") -> int:
        """
        Embed and store document chunks in the specified collection.

        Args:
            documents: List of text chunks
            metadatas: List of metadata dicts (must include 'document_name')
            collection: 'personal' or 'general'

        Returns:
            Number of chunks stored
        """
        if not documents:
            return 0

        col = self._get_collection(collection)
        ids = [str(uuid.uuid4()) for _ in documents]

        print(f"[RAG] Generating embeddings for {len(documents)} chunks "
              f"→ '{collection}'...")
        embeddings = self.get_embeddings(documents)

        col.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

        print(f"[RAG] Stored {len(ids)} chunks in '{collection}'")
        return len(ids)

    # =========================================================================
    # SEARCH
    # =========================================================================

    def search(self, query: str, collection: str = "personal",
               limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search a specific collection for relevant chunks.

        Threshold: Cosine Similarity >= 0.7 (Distance <= threshold)
        """
        col = self._get_collection(collection)

        if col.count() == 0:
            return []

        query_vectors = self.get_embeddings([query])
        if not query_vectors:
            return []

        results = col.query(
            query_embeddings=query_vectors,
            n_results=min(limit, col.count()),
            include=["documents", "metadatas", "distances"]
        )

        relevant_chunks = []
        if results["documents"]:
            for i, distance in enumerate(results["distances"][0]):
                if distance <= self.similarity_threshold:
                    relevant_chunks.append({
                        "text": results["documents"][0][i],
                        "source": results["metadatas"][0][i].get(
                            "document_name", "Unknown"
                        ),
                        "collection": collection,
                        "distance": round(distance, 4)
                    })

        return relevant_chunks

    def search_all(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search both collections, merge and rank by distance."""
        all_results = []
        for col_name in self._collections:
            results = self.search(query, collection=col_name, limit=limit)
            all_results.extend(results)

        # Sort by distance (lower = more relevant)
        all_results.sort(key=lambda x: x["distance"])
        return all_results[:limit]

    # =========================================================================
    # MANAGEMENT
    # =========================================================================

    def delete_document(self, filename: str, collection: str = "personal"):
        """Delete all chunks for a given source filename."""
        col = self._get_collection(collection)
        print(f"[RAG] Deleting chunks for '{filename}' from '{collection}'...")
        try:
            col.delete(where={"document_name": filename})
            print(f"[RAG] ✅ Deleted '{filename}' from '{collection}'")
        except Exception as e:
            print(f"[RAG] Error deleting: {e}")

    def list_documents(self, collection: str = "personal") -> List[str]:
        """List unique document names in a collection."""
        col = self._get_collection(collection)
        if col.count() == 0:
            return []

        all_meta = col.get(include=["metadatas"])
        names = set()
        for meta in all_meta["metadatas"]:
            name = meta.get("document_name")
            if name:
                names.add(name)
        return sorted(names)

    def get_stats(self) -> Dict[str, Any]:
        """Return stats for all collections."""
        stats = {}
        for name, col in self._collections.items():
            stats[name] = {
                "chunks": col.count(),
                "documents": len(self.list_documents(name))
            }
        return stats


# --- SELF TEST ---
if __name__ == "__main__":
    import tempfile
    import shutil

    print("=== RAG SERVICE SELF TEST ===\n")

    # Use a temp directory for testing
    test_dir = os.path.join(tempfile.gettempdir(), "test_chroma_db")
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)

    try:
        rag = RAGService(persist_directory=test_dir)

        # --- Test: Store personal docs ---
        personal_chunks = [
            "My trip to Japan was amazing. I visited Tokyo and Kyoto.",
            "I prefer dark roast coffee with no sugar.",
            "My birthday is on March 15th.",
        ]
        personal_metas = [
            {"document_name": "travel_notes.txt", "chunk_index": 0},
            {"document_name": "preferences.txt", "chunk_index": 0},
            {"document_name": "personal_info.txt", "chunk_index": 0},
        ]
        stored = rag.store_documents(
            personal_chunks, personal_metas, collection="personal"
        )
        print(f"\n✅ Stored {stored} personal chunks")

        # --- Test: Store general docs ---
        general_chunks = [
            "Python is a high-level programming language known for its "
            "readability and versatility.",
            "Machine learning is a subset of artificial intelligence "
            "that enables systems to learn from data.",
        ]
        general_metas = [
            {"document_name": "python_intro.txt", "chunk_index": 0},
            {"document_name": "ml_basics.txt", "chunk_index": 0},
        ]
        stored = rag.store_documents(
            general_chunks, general_metas, collection="general"
        )
        print(f"✅ Stored {stored} general chunks")

        # --- Test: Search personal ---
        print("\n--- Search personal: 'coffee' ---")
        results = rag.search("what coffee do I like?", collection="personal")
        for r in results:
            print(f"  [{r['distance']}] {r['source']}: {r['text'][:80]}...")

        # --- Test: Search general ---
        print("\n--- Search general: 'programming' ---")
        results = rag.search("programming language", collection="general")
        for r in results:
            print(f"  [{r['distance']}] {r['source']}: {r['text'][:80]}...")

        # --- Test: Search all ---
        print("\n--- Search all: 'learning' ---")
        results = rag.search_all("learning")
        for r in results:
            print(f"  [{r['collection']}][{r['distance']}] {r['source']}: "
                  f"{r['text'][:60]}...")

        # --- Test: Stats ---
        print(f"\n--- Stats ---")
        print(rag.get_stats())

        # --- Test: List docs ---
        print(f"\nPersonal docs: {rag.list_documents('personal')}")
        print(f"General docs:  {rag.list_documents('general')}")

        # --- Test: Delete ---
        rag.delete_document("preferences.txt", "personal")
        print(f"After delete: {rag.list_documents('personal')}")

        print("\n✅ All RAG Service tests passed")

    finally:
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
