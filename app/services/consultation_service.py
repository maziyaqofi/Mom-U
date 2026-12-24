import importlib.util
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SEARCH_MODULE_PATH = PROJECT_ROOT / "src" / "consultation" / "03_transcript_hybrid_search.py"

spec = importlib.util.spec_from_file_location("consultation_search", SEARCH_MODULE_PATH)
search_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search_mod)

ConsultationHybridSearch = search_mod.ConsultationHybridSearch
structure_transcript_to_soap = search_mod.structure_transcript_to_soap


class ConsultationService:
    """Service wrapper untuk menghubungkan fitur transkrip konsultasi SOAP ke FastAPI."""

    def __init__(self):
        self.search_engine = ConsultationHybridSearch()

    def search_transcripts(
        self, query: str, top_k: int = 3, section: Optional[str] = None
    ) -> dict:
        clean_query = (query or "").strip()
        if not clean_query:
            return {"query": query, "total": 0, "results": []}

        results = self.search_engine.search(
            query=clean_query, top_k=top_k, section=section
        )
        return {
            "query": clean_query,
            "section_filter": section,
            "total": len(results),
            "results": results,
        }

    def list_transcripts(self) -> list[dict]:
        return self.search_engine.records

    def get_transcript_by_id(self, transcript_id: str) -> Optional[dict]:
        for rec in self.search_engine.records:
            if rec.get("transcript_id") == transcript_id:
                return rec
        return None

    def parse_raw_to_soap(self, raw_text: str) -> dict:
        return {
            "raw_transcript": raw_text,
            "soap": structure_transcript_to_soap(raw_text),
        }


consultation_service = ConsultationService()