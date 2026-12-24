import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPT_PATH = PROJECT_ROOT / "data" / "processed" / "consultation_transcripts.jsonl"


def structure_transcript_to_soap(raw_text: str) -> dict:
    """
    Memecah transkrip percakapan dokter menjadi struktur medis SOAP
    (Subjective, Objective, Assessment, Plan) berbasis aturan kalimat klinis.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_text.strip()) if s.strip()]

    soap = {
        "subjective": [],
        "objective": [],
        "assessment": [],
        "plan": [],
    }

    subjective_kw = ("keluhan", "mengeluh", "terasa", "sering", "sakit", "nyeri", "mual", "pusing", "pegal", "bengkak", "napas")
    objective_kw = ("tekanan darah", "tensi", "berat badan", "usg", "detak jantung", "bpm", "tinggi fundus", "hasil lab", "hb", "gula darah", "kepala janin", "ketuban")
    assessment_kw = ("masuk", "mengalami", "kondisi", "wajar", "kontraksi palsu", "braxton hicks", "anemia", "hiperemesis", "peregangan", "sehat")
    plan_kw = ("saran", "hindari", "istirahat", "lanjutkan", "konsumsi", "jangan", "lakukan", "kompres", "kurangi", "tinggikan", "perbanyak", "tingkatkan", "siapkan", "pantau", "segera ke igd")

    for sent in sentences:
        s_low = sent.lower()
        if any(kw in s_low for kw in plan_kw):
            soap["plan"].append(sent)
        elif any(kw in s_low for kw in objective_kw):
            soap["objective"].append(sent)
        elif any(kw in s_low for kw in assessment_kw):
            soap["assessment"].append(sent)
        elif any(kw in s_low for kw in subjective_kw):
            soap["subjective"].append(sent)
        else:
            soap["plan"].append(sent)

    return {
        "subjective": " ".join(soap["subjective"]) or "-",
        "objective": " ".join(soap["objective"]) or "-",
        "assessment": " ".join(soap["assessment"]) or "-",
        "plan": " ".join(soap["plan"]) or "-",
    }


def process_all_transcripts():
    if not TRANSCRIPT_PATH.exists():
        print(f"[-] File transkrip belum ditemukan: {TRANSCRIPT_PATH}")
        return

    with open(TRANSCRIPT_PATH, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]

    print(f"[+] Memproses {len(records)} transkrip konsultasi ke format SOAP:\n")
    for rec in records:
        soap = structure_transcript_to_soap(rec["raw_transcript"])
        print(f"=== {rec['transcript_id']} | Minggu ke-{rec['gestational_week']} ({rec['doctor']}) ===")
        print(f"  [S] Subjective : {soap['subjective']}")
        print(f"  [O] Objective  : {soap['objective']}")
        print(f"  [A] Assessment : {soap['assessment']}")
        print(f"  [P] Plan       : {soap['plan']}\n")


if __name__ == "__main__":
    process_all_transcripts()