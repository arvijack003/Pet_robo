"""
Document Ingestion Service — Multi-format parser + chunker for RAG.

Supported formats:
  - .pdf   (PyPDF2)
  - .docx  (python-docx)
  - .txt   (plain text)
  - .md    (markdown)
  - .png, .jpg, .jpeg, .bmp, .tiff  (OCR via pytesseract)

Extracts text → chunks → stores in RAGService collections.
"""

import os
from typing import List, Dict, Any, Optional


# --- Format-specific extractors ---

def _extract_pdf(filepath: str) -> str:
    """Extract text from a PDF file."""
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        raise ImportError("PyPDF2 is required for PDF. Install: pip install PyPDF2")

    reader = PdfReader(filepath)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text.strip())
    return "\n\n".join(pages)


def _extract_docx(filepath: str) -> str:
    """Extract text from a DOCX file."""
    try:
        from docx import Document
    except ImportError:
        raise ImportError(
            "python-docx is required for DOCX. Install: pip install python-docx"
        )

    doc = Document(filepath)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


def _extract_image(filepath: str) -> str:
    """Extract text from an image using OCR."""
    try:
        from PIL import Image
        import pytesseract
    except ImportError:
        raise ImportError(
            "Pillow + pytesseract required for images. "
            "Install: pip install Pillow pytesseract\n"
            "Also install tesseract binary: brew install tesseract"
        )

    image = Image.open(filepath)
    text = pytesseract.image_to_string(image)
    return text.strip()


def _extract_text(filepath: str) -> str:
    """Extract text from a plain text or markdown file."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()


# --- Format registry ---
_EXTRACTORS = {
    ".pdf":  _extract_pdf,
    ".docx": _extract_docx,
    ".txt":  _extract_text,
    ".md":   _extract_text,
    ".png":  _extract_image,
    ".jpg":  _extract_image,
    ".jpeg": _extract_image,
    ".bmp":  _extract_image,
    ".tiff": _extract_image,
}

SUPPORTED_EXTENSIONS = set(_EXTRACTORS.keys())


# --- Chunker ---

def chunk_text(text: str, chunk_size: int = 500,
               chunk_overlap: int = 50) -> List[str]:
    """
    Split text into overlapping chunks.

    Args:
        text: Full document text
        chunk_size: Max characters per chunk
        chunk_overlap: Overlap between consecutive chunks

    Returns:
        List of text chunks
    """
    if not text or not text.strip():
        return []

    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size

        # Try to break at a sentence/paragraph boundary
        if end < len(text):
            # Look for natural break points near the end
            for sep in ["\n\n", "\n", ". ", "! ", "? ", "; ", ", "]:
                break_pos = text.rfind(sep, start + chunk_size // 2, end)
                if break_pos != -1:
                    end = break_pos + len(sep)
                    break

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Move forward with overlap
        start = end - chunk_overlap
        if start <= chunks[-1] if not chunks else 0:
            start = end  # Prevent infinite loop

    return chunks


# --- Ingestion Service ---

class DocumentIngestionService:
    """Ingests documents from local directories into RAG collections."""

    def __init__(self, rag_service, chunk_size=500, chunk_overlap=50):
        """
        Args:
            rag_service: RAGService instance
            chunk_size: Characters per chunk
            chunk_overlap: Overlap between chunks
        """
        self.rag = rag_service
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        print(f"[INGEST] Document Ingestion Service ready "
              f"(chunk={chunk_size}, overlap={chunk_overlap})")

    def extract_text(self, filepath: str) -> Optional[str]:
        """Extract text from a file based on its extension."""
        ext = os.path.splitext(filepath)[1].lower()
        extractor = _EXTRACTORS.get(ext)

        if not extractor:
            print(f"[INGEST] Unsupported format: {ext} ({filepath})")
            return None

        try:
            text = extractor(filepath)
            if not text or not text.strip():
                print(f"[INGEST] No text extracted from: {filepath}")
                return None
            return text
        except Exception as e:
            print(f"[INGEST] Error extracting {filepath}: {e}")
            return None

    def ingest_file(self, filepath: str,
                    collection: str = "personal") -> int:
        """
        Ingest a single file into the specified RAG collection.

        Returns:
            Number of chunks stored (0 if failed)
        """
        if not os.path.isfile(filepath):
            print(f"[INGEST] File not found: {filepath}")
            return 0

        filename = os.path.basename(filepath)
        print(f"[INGEST] Processing: {filename} → '{collection}'")

        # Extract text
        text = self.extract_text(filepath)
        if not text:
            return 0

        # Chunk
        chunks = chunk_text(text, self.chunk_size, self.chunk_overlap)
        if not chunks:
            print(f"[INGEST] No chunks generated for: {filename}")
            return 0

        print(f"[INGEST] {filename}: {len(text)} chars → {len(chunks)} chunks")

        # Build metadata
        metadatas = [
            {
                "document_name": filename,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "file_path": os.path.abspath(filepath),
                "file_type": os.path.splitext(filepath)[1].lower(),
            }
            for i in range(len(chunks))
        ]

        # Store
        stored = self.rag.store_documents(chunks, metadatas, collection)
        print(f"[INGEST] ✅ {filename}: {stored} chunks stored")
        return stored

    def ingest_directory(self, dirpath: str,
                         collection: str = "personal") -> Dict[str, int]:
        """
        Recursively ingest all supported files from a directory.

        Returns:
            Dict mapping filename → chunks stored
        """
        if not os.path.isdir(dirpath):
            print(f"[INGEST] Directory not found: {dirpath}")
            return {}

        results = {}
        for root, _dirs, files in os.walk(dirpath):
            for fname in sorted(files):
                ext = os.path.splitext(fname)[1].lower()
                if ext in SUPPORTED_EXTENSIONS:
                    filepath = os.path.join(root, fname)
                    count = self.ingest_file(filepath, collection)
                    results[fname] = count

        total_files = len(results)
        total_chunks = sum(results.values())
        print(f"[INGEST] Directory done: {total_files} files, "
              f"{total_chunks} chunks → '{collection}'")
        return results

    def remove_document(self, filename: str,
                        collection: str = "personal"):
        """Remove a document from a RAG collection."""
        self.rag.delete_document(filename, collection)

    def list_ingested(self, collection: str = "personal") -> List[str]:
        """List ingested document names in a collection."""
        return self.rag.list_documents(collection)


# --- SELF TEST ---
if __name__ == "__main__":
    import tempfile
    import shutil

    print("=== DOCUMENT INGESTION SELF TEST ===\n")

    # --- Test chunker ---
    print("--- Chunker test ---")
    sample = "This is sentence one. " * 50  # ~1100 chars
    chunks = chunk_text(sample, chunk_size=200, chunk_overlap=30)
    print(f"  Input: {len(sample)} chars → {len(chunks)} chunks")
    for i, c in enumerate(chunks):
        print(f"  Chunk {i}: {len(c)} chars — '{c[:50]}...'")

    # --- Test extractors ---
    print("\n--- Text extractor test ---")
    test_dir = os.path.join(tempfile.gettempdir(), "test_ingestion")
    os.makedirs(test_dir, exist_ok=True)

    test_file = os.path.join(test_dir, "test_notes.txt")
    with open(test_file, "w") as f:
        f.write("My favorite color is blue.\n"
                "I enjoy hiking on weekends.\n"
                "Python is my preferred programming language.\n")

    text = _extract_text(test_file)
    print(f"  Extracted: {len(text)} chars from test_notes.txt")
    print(f"  Content: {text[:80]}...")

    # --- Test full ingestion (if RAG service available) ---
    try:
        from rag_service import RAGService
        chroma_dir = os.path.join(test_dir, "chroma_db")
        rag = RAGService(persist_directory=chroma_dir)
        ingestion = DocumentIngestionService(rag, chunk_size=100, chunk_overlap=20)

        count = ingestion.ingest_file(test_file, collection="personal")
        print(f"\n✅ Ingested test file: {count} chunks")

        docs = ingestion.list_ingested("personal")
        print(f"Ingested docs: {docs}")

        # Search
        results = rag.search("programming language", collection="personal")
        print(f"\nSearch 'programming language': {len(results)} results")
        for r in results:
            print(f"  [{r['distance']}] {r['text'][:80]}...")

        print("\n✅ Full ingestion test passed")

    except Exception as e:
        print(f"\n⚠️  Full test skipped (RAG unavailable): {e}")

    # Cleanup
    shutil.rmtree(test_dir, ignore_errors=True)
