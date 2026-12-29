import importlib.util
import re
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BM25_MODULE_PATH = PROJECT_ROOT / "src" / "pregnancy" / "03_bm25_pregnancy_search.py"

spec = importlib.util.spec_from_file_location("bm25_preg", BM25_MODULE_PATH)
bm25_preg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm25_preg)
PregnancyBM25Search = bm25_preg.PregnancyBM25Search

CORPUS_PATH = PROJECT_ROOT / "data" / "processed" / "pregnancy_corpus.jsonl"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"



def extract_gestational_entities(text: str) -> dict:
    """Extract gestational week and trimester entities from text."""
    text_lower = text.lower()
    entities = {"weeks": set(), "trimesters": set()}

    week_patterns = [
        # 12 weeks, 12 week, 12-week, 12 weeks pregnant
        r"\b(\d{1,2})\s*[-]?\s*(?:weeks?|minggu)\b",

        # week 12, week 12 pregnant
        r"\bweeks?\s*(?:of\s*)?(\d{1,2})\b",

        # minggu ke-12, minggu 12
        r"\bminggu\s*(?:ke[-\s]*)?(\d{1,2})\b",
    ]

    for pattern in week_patterns:
        for match in re.findall(pattern, text_lower):
            week = int(match)
            if 1 <= week <= 42:
                entities["weeks"].add(str(week))

    if re.search(r"trimester\s*(?:1|pertama|awal|i\b)", text_lower):
        entities["trimesters"].add("1")

    if re.search(r"trimester\s*(?:2|kedua|tengah|ii\b)", text_lower):
        entities["trimesters"].add("2")

    if re.search(r"trimester\s*(?:3|ketiga|akhir|iii\b)", text_lower):
        entities["trimesters"].add("3")

    for week_str in entities["weeks"]:
        week = int(week_str)

        if 1 <= week <= 13:
            entities["trimesters"].add("1")
        elif 14 <= week <= 27:
            entities["trimesters"].add("2")
        elif 28 <= week <= 42:
            entities["trimesters"].add("3")

    return entities


class EntityAwareHybridPregnancySearch:
    def __init__(self, corpus_path: Path = CORPUS_PATH, model_name: str = MODEL_NAME):
        self.bm25_engine = PregnancyBM25Search(corpus_path)
        self.documents = self.bm25_engine.documents
        self.model = SentenceTransformer(model_name)
        self.doc_texts = []
        self.doc_entities = []

        for doc in self.documents:
            title = doc.get("title") or ""
            category = doc.get("category") or ""
            content = doc.get("content") or ""
            full_text = f"{title}. {category}. {content}".strip()
            self.doc_texts.append(full_text)
            self.doc_entities.append(extract_gestational_entities(full_text))

        self.doc_embeddings = self.model.encode(
            self.doc_texts, convert_to_numpy=True, normalize_embeddings=True
        )

    def _semantic_ranks(self, query: str) -> dict[int, int]:
        query_emb = self.model.encode(
            [query], convert_to_numpy=True, normalize_embeddings=True
        )[0]
        similarities = np.dot(self.doc_embeddings, query_emb)
        ranked_indices = np.argsort(similarities)[::-1]
        return {int(idx): rank for rank, idx in enumerate(ranked_indices, 1)}

    def _bm25_ranks(self, query: str) -> dict[int, int]:
        tokens = bm25_preg.tokenize_pregnancy_text(query)
        if not tokens:
            return {}
        scores = self.bm25_engine.bm25.get_scores(tokens)
        ranked_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )
        return {
            idx: rank
            for rank, idx in enumerate(ranked_indices, 1)
            if scores[idx] > 0
        }

    def search(self, query: str, top_k: int = 5, rrf_k: int = 60, entity_boost: float = 0.015) -> list[dict]:
        bm25_rank_map = self._bm25_ranks(query)
        sem_rank_map = self._semantic_ranks(query)
        query_entities = extract_gestational_entities(query)

        scored_docs = []
        for idx, doc in enumerate(self.documents):
            rrf_score = 0.0
            if idx in bm25_rank_map:
                rrf_score += 1.0 / (rrf_k + bm25_rank_map[idx])
            if idx in sem_rank_map:
                rrf_score += 1.0 / (rrf_k + sem_rank_map[idx])

            doc_ent = self.doc_entities[idx]
            matched_entities = []
            boost = 0.0

            week_overlap = query_entities["weeks"] & doc_ent["weeks"]
            trim_overlap = query_entities["trimesters"] & doc_ent["trimesters"]

            if week_overlap:
                boost += entity_boost * 1.5
                matched_entities.append(f"week:{','.join(sorted(week_overlap))}")
            elif trim_overlap:
                boost += entity_boost
                matched_entities.append(f"trimester:{','.join(sorted(trim_overlap))}")

            final_score = rrf_score + boost
            scored_docs.append({
                "idx": idx,
                "final_score": final_score,
                "rrf_score": rrf_score,
                "entity_boost": boost,
                "matched_entities": matched_entities,
            })

        
        if query_entities["weeks"]:
            requested_weeks = query_entities["weeks"]

            scored_docs.sort(
                key=lambda x: (
                    bool(
                        requested_weeks
                        & self.doc_entities[x["idx"]]["weeks"]
                    ),
                    x["final_score"],
                ),
                reverse=True,
            )
        else:
            scored_docs.sort(
                key=lambda x: x["final_score"],
                reverse=True,
            )


        results = []
        for rank, item in enumerate(scored_docs[:top_k], 1):
            doc = self.documents[item["idx"]]
            results.append({
                "rank": rank,
                "document_id": doc.get("document_id", f"doc_{item['idx']}"),
                "title": doc.get("title", "Untitled"),
                "category": doc.get("category", "General"),
                "source": doc.get("source", "Unknown"),
                "final_score": round(item["final_score"], 5),
                "matched_entities": item["matched_entities"],
            })
        return results


if __name__ == "__main__":
    print("[*] Memuat model Sentence-BERT multilingual & membangun Hybrid Index...")
    hybrid_engine = EntityAwareHybridPregnancySearch()
    print(f"[+] Hybrid Index siap untuk {len(hybrid_engine.documents)} dokumen.\n")

    test_queries = [
        "pemeriksaan USG minggu ke 12 kehamilan",
        "perkembangan janin usia 20 minggu",
        "nutrisi dan makanan sehat untuk ibu hamil trimester 1",
    ]

    for q in test_queries:
        print(f"=== Query (ID/EN): '{q}' ===")
        hits = hybrid_engine.search(q, top_k=3)
        for h in hits:
            ent_info = f" | Entity Match: {h['matched_entities']}" if h["matched_entities"] else ""
            print(f"  #{h['rank']} [{h['final_score']}] {h['title']} ({h['category']}){ent_info}")
        print()