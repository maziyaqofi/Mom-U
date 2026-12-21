import importlib.util
import json
import re
import string
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPT_PATH = PROJECT_ROOT / "data" / "processed" / "consultation_transcripts.jsonl"
SOAP_MODULE_PATH = PROJECT_ROOT / "src" / "consultation" / "01_soap_structuring.py"

spec = importlib.util.spec_from_file_location("soap_structuring", SOAP_MODULE_PATH)
soap_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(soap_mod)
structure_transcript_to_soap = soap_mod.structure_transcript_to_soap

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def tokenize_consultation_text(text: str) -> list[str]:
    if not text:
        return []
    text = text.lower().translate(str.maketrans("", "", string.punctuation))
    stopwords = {
        "dan", "yang", "di", "ke", "dari", "ini", "itu", "pada", "untuk",
        "dengan", "adalah", "atau", "saat", "apa", "saya", "ibu", "bu", "dokter",
    }
    return [t for t in text.split() if t not in stopwords and len(t) > 1]


class ConsultationHybridSearch:
    """
    Mesin pencari Hybrid Retrieval (BM25 + Sentence-BERT via RRF)
    khusus untuk riwayat transkrip konsultasi dokter berformat SOAP.
    """

    def __init__(self, transcript_path: Path = TRANSCRIPT_PATH, model_name: str = MODEL_NAME):
        self.transcript_path = transcript_path
        self.records = []
        self.tokenized_corpus = []
        self.doc_texts = []
        self.bm25 = None
        self.model = SentenceTransformer(model_name)
        self.doc_embeddings = None
        self._load_and_index()

    def _load_and_index(self):
        if not self.transcript_path.exists():
            raise FileNotFoundError(f"Dataset transkrip tidak ditemukan di: {self.transcript_path}")

        with open(self.transcript_path, "r", encoding="utf-8") as f:
            raw_records = [json.loads(line) for line in f if line.strip()]

        for rec in raw_records:
            raw_text = rec.get("raw_transcript", "")
            soap = rec.get("soap") or structure_transcript_to_soap(raw_text)
            enriched = {
                "transcript_id": rec.get("transcript_id"),
                "date": rec.get("date"),
                "gestational_week": rec.get("gestational_week"),
                "doctor": rec.get("doctor"),
                "raw_transcript": raw_text,
                "soap": soap,
            }
            self.records.append(enriched)

            searchable_text = (
                f"Minggu {enriched['gestational_week']} {enriched['doctor']}. "
                f"Subjective: {soap['subjective']}. "
                f"Objective: {soap['objective']}. "
                f"Assessment: {soap['assessment']}. "
                f"Plan: {soap['plan']}."
            )
            self.doc_texts.append(searchable_text)
            self.tokenized_corpus.append(tokenize_consultation_text(searchable_text))

        self.bm25 = BM25Okapi(self.tokenized_corpus, k1=1.2, b=0.75)
        self.doc_embeddings = self.model.encode(
            self.doc_texts, convert_to_numpy=True, normalize_embeddings=True
        )

    def _bm25_ranks(self, query: str) -> dict[int, int]:
        tokens = tokenize_consultation_text(query)
        if not tokens:
            return {}
        scores = self.bm25.get_scores(tokens)
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return {idx: rank for rank, idx in enumerate(ranked, 1) if scores[idx] > 0}

    def _semantic_ranks(self, query: str) -> dict[int, int]:
        q_emb = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)[0]
        sims = np.dot(self.doc_embeddings, q_emb)
        ranked = np.argsort(sims)[::-1]
        return {int(idx): rank for rank, idx in enumerate(ranked, 1)}

    def search(self, query: str, top_k: int = 3, rrf_k: int = 60, section: str | None = None) -> list[dict]:
        bm25_map = self._bm25_ranks(query)
        sem_map = self._semantic_ranks(query)

        # Deteksi entitas minggu kehamilan di kueri untuk boosting ringan
        week_match = re.search(r"(?:minggu\s*(?:ke[-\s]*)?|week\s*)(\d{1,2})", query.lower())
        target_week = int(week_match.group(1)) if week_match else None

        scored = []
        for idx, rec in enumerate(self.records):
            rrf_score = 0.0
            if idx in bm25_map:
                rrf_score += 1.0 / (rrf_k + bm25_map[idx])
            if idx in sem_map:
                rrf_score += 1.0 / (rrf_k + sem_map[idx])

            boost = 0.015 if (target_week and rec.get("gestational_week") == target_week) else 0.0
            scored.append((idx, rrf_score + boost))

        scored.sort(key=lambda x: x[1], reverse=True)

        results = []
        for rank, (idx, score) in enumerate(scored[:top_k], 1):
            rec = self.records[idx]
            soap = rec["soap"]
            item = {
                "rank": rank,
                "transcript_id": rec["transcript_id"],
                "date": rec["date"],
                "gestational_week": rec["gestational_week"],
                "doctor": rec["doctor"],
                "score": round(score, 5),
                "soap": soap,
            }
            if section and section in soap:
                item["highlighted_section"] = {section: soap[section]}
            results.append(item)
        return results


if __name__ == "__main__":
    print("[*] Membangun Hybrid Index untuk transkrip konsultasi SOAP...")
    engine = ConsultationHybridSearch()
    print(f"[+] Indeks siap untuk {len(engine.records)} transkrip konsultasi.\n")

    test_queries = [
        ("apa pantangan makanan saat mual di awal kehamilan?", "plan"),
        ("hasil cek Hb dan anemia ringan dokter", "objective"),
        ("kapan harus segera ke IGD?", "plan"),
    ]

    for q, sec in test_queries:
        print(f"=== Query: '{q}' (fokus: {sec}) ===")
        hits = engine.search(q, top_k=2, section=sec)
        for h in hits:
            print(f"  #{h['rank']} [{h['score']}] {h['transcript_id']} | Minggu {h['gestational_week']} | {h['doctor']}")
            print(f"      -> [{sec.upper()}]: {h['soap'][sec]}")
        print()