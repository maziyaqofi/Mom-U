from fastapi import APIRouter, HTTPException, Query
from app.services.pregnancy_service import pregnancy_service

router = APIRouter(prefix="/api/pregnancy", tags=["Smart Pregnancy Search"])


@router.get("/search")
def search_pregnancy(
    q: str = Query(..., min_length=1, description="Kata kunci atau pertanyaan kehamilan"),
    mode: str = Query("hybrid", pattern="^(hybrid|bm25)$", description="Mode retrieval: hybrid atau bm25"),
    top_k: int = Query(5, ge=1, le=20, description="Jumlah dokumen teratas"),
):
    return pregnancy_service.search_pregnancy_info(query=q, mode=mode, top_k=top_k)


@router.get("/documents/{document_id}")
def get_pregnancy_document(document_id: str):
    doc = pregnancy_service.get_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail=f"Dokumen '{document_id}' tidak ditemukan")
    return doc