import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
HYBRID_MODULE_PATH = PROJECT_ROOT / "src" / "pregnancy" / "04_hybrid_pregnancy_search.py"

spec = importlib.util.spec_from_file_location("hybrid_preg", HYBRID_MODULE_PATH)
hybrid_preg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hybrid_preg)

EntityAwareHybridPregnancySearch = hybrid_preg.EntityAwareHybridPregnancySearch
PregnancyBM25Search = hybrid_preg.PregnancyBM25Search


class PregnancySearchService:
    """Service wrapper untuk menghubungkan mesin pencari kehamilan ke FastAPI routes."""

    def __init__(self):
        self.hybrid_engine = EntityAwareHybridPregnancySearch()
        self.bm25_engine = self.hybrid_engine.bm25_engine

    def search_pregnancy_info(self, query: str, mode: str = "hybrid", top_k: int = 5) -> dict:
        clean_query = (query or "").strip()
        if not clean_query:
            return {"query": query, "mode": mode, "total": 0, "results": []}

        if mode == "bm25":
            results = self.bm25_engine.search(clean_query, top_k=top_k)
        else:
            results = self.hybrid_engine.search(clean_query, top_k=top_k)

        return {
            "query": clean_query,
            "mode": mode,
            "total": len(results),
            "results": results,
        }

    def get_document_by_id(self, document_id: str) -> dict | None:
        for doc in self.hybrid_engine.documents:
            if doc.get("document_id") == document_id:
                return doc
        return None


# Singleton instance agar model SBERT hanya dimuat sekali saat server menyala
pregnancy_service = PregnancySearchService()