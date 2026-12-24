# Mom-U

**Intelligent Maternal Health Information Retrieval System**

Mom-U is an academic information retrieval project designed to help pregnant users find trustworthy, understandable, English-language pregnancy education resources using natural-language questions.

## Research objective
Compare BM25 (lexical), Sentence-Transformer embeddings (semantic), and Reciprocal Rank Fusion (hybrid) for retrieving relevant pregnancy education documents.

## Scope (MVP)
- English questions and English source documents.
- Retrieve and rank evidence-based educational documents, with title, snippet, source, URL, and review date when available.
- Display source links and safety disclaimers; do not diagnose or provide personalized treatment.
- Evaluate retrieval against human-reviewed query-document relevance judgments.
- Optional answer synthesis is **out of scope for MVP** and requires separate groundedness and clinical-safety review.

## Planned stack
Python 3.11, pandas, rank-bm25, sentence-transformers, FAISS (optional for scale), ir-measures, Streamlit.

## Repository guide
- [Project plan](docs/PROJECT_PLAN.md)
- [Dataset collection protocol](docs/DATASET_COLLECTION.md)
- [Research and evaluation plan](docs/RESEARCH_PLAN.md)
- [Decision log](docs/DECISIONS.md)
- [Progress log](docs/PROGRESS_LOG.md)
- [Dataset example](data/README.md)

## Current status
**Planning stage.** No real corpus has been collected or validated yet. Example records are synthetic and for illustration only.

## Getting started
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ethical and content-use principles
Check license and permitted reuse per document. Cite original sources. Do not commit copyrighted full text without permission, private health data, or API credentials. Research articles are evidence sources, not automatically patient-facing guidance.


## running

uvicorn app.main:app --reload
--> http://127.0.0.1:8000



## Narasi Presentasi — Medication Information Retrieval

Penelitian ini berfokus pada pengembangan sistem temu kembali informasi obat untuk kehamilan yang menggunakan database Australian Therapeutic Goods Administration atau TGA sebagai sumber informasi utama.

Tahap pertama dimulai dengan pengumpulan dataset obat dari TGA. Dataset tersebut kemudian melalui proses preprocessing, meliputi pembersihan teks, normalisasi nama obat, pemberian document ID, dan pembentukan retrieval text. Hasilnya adalah corpus yang terdiri dari 1.778 dokumen obat dalam format CSV dan JSONL.

Selanjutnya, saya mengembangkan tiga pendekatan utama untuk mencari dokumen, yaitu BM25 sebagai lexical retrieval, Sentence-BERT sebagai semantic retrieval, serta Hybrid Retrieval yang menggabungkan keduanya menggunakan Reciprocal Rank Fusion.

Setelah itu, saya mengembangkan Entity Recognition dan Entity-Aware Reranking agar sistem dapat memprioritaskan dokumen yang sesuai dengan nama obat yang disebutkan secara eksplisit oleh pengguna.

Untuk menghindari kesalahan identifikasi, sistem juga dilengkapi Candidate Resolution dan Medication Identity Verification. Pengguna perlu mengonfirmasi kandidat obat sebelum sistem mengambil informasi dari database TGA.

Selain pencarian berbasis teks, saya mengembangkan jalur pencarian melalui foto kemasan obat menggunakan Tesseract OCR. Eksperimen dilakukan melalui beberapa teknik preprocessing, batch evaluation, recovery, dan pengembangan automatic multi-pass OCR.

Hasil evaluasi pada 36 query pengembangan menunjukkan bahwa Hybrid Retrieval memperoleh Hit@1 sebesar 86,11%, lebih tinggi daripada BM25 sebesar 83,33% dan Sentence-BERT sebesar 55,56%. Setelah Entity-Aware Reranking diterapkan, Hit@1 mencapai 100% pada dataset query pengembangan tersebut.

Dengan demikian, penelitian ini menunjukkan bahwa penggabungan lexical retrieval, semantic retrieval, dan informasi entitas obat berpotensi meningkatkan relevansi hasil pencarian informasi obat. Namun, hasil tersebut masih memerlukan pengujian pada dataset independen dan validasi lebih lanjut sebelum dapat digunakan sebagai sistem klinis.