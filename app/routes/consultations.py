from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.services.consultation_service import consultation_service

router = APIRouter(prefix="/api/consultations", tags=["Consultation Transcript Retrieval"])


class RawTranscriptRequest(BaseModel):
    raw_transcript: str


@router.get("/search")
def search_consultations(
    q: str = Query(..., min_length=1, description="Pertanyaan tentang riwayat konsultasi dokter"),
    top_k: int = Query(3, ge=1, le=10, description="Jumlah transkrip teratas"),
    section: Optional[str] = Query(
        None,
        pattern="^(subjective|objective|assessment|plan)$",
        description="Fokus bagian SOAP: subjective, objective, assessment, atau plan",
    ),
):
    return consultation_service.search_transcripts(query=q, top_k=top_k, section=section)


@router.get("")
def get_all_consultations():
    records = consultation_service.list_transcripts()
    return {"total": len(records), "records": records}


@router.get("/{transcript_id}")
def get_consultation_detail(transcript_id: str):
    rec = consultation_service.get_transcript_by_id(transcript_id)
    if not rec:
        raise HTTPException(status_code=404, detail=f"Transkrip '{transcript_id}' tidak ditemukan")
    return rec


@router.post("/parse-soap")
def parse_transcript_to_soap(payload: RawTranscriptRequest):
    if not payload.raw_transcript.strip():
        raise HTTPException(status_code=400, detail="Teks transkrip tidak boleh kosong")
    return consultation_service.parse_raw_to_soap(payload.raw_transcript)