"""Simple unified retrieval (dense + BM25 + RRF)."""

import re
from typing import Any

from knowledgehub.ingestion.indexer import ChromaIndexer
from knowledgehub.retrieval.dense import DenseRetriever
from knowledgehub.retrieval.filters import validate_filters
from knowledgehub.retrieval.fusion import reciprocal_rank_fusion
from knowledgehub.retrieval.lexical import LexicalRetriever
from knowledgehub.schemas.documents import RetrievalResult


def normalize_query(query: str) -> str:
    """Normalize policy IDs regardless of capitalization."""
    return re.sub(
        r"\bpol[\s-]*(\d+)\b",
        lambda match: f"POL-{match.group(1)}",
        query,
        flags=re.IGNORECASE
    )


class UnifiedRetriever:
    def __init__(self, indexer: ChromaIndexer) -> None:
        self.dense = DenseRetriever(indexer=indexer)

        raw = indexer.collection.get(
            include=["documents", "metadatas"]
        )

        chunks = [
            {
                "chunk_id": cid,
                "text": doc,
                "metadata": meta or {}
            }
            for cid, doc, meta in zip(
                raw.get("ids", []),
                raw.get("documents", []),
                raw.get("metadatas", [])
            )
        ]

        self.lexical = LexicalRetriever(chunks=chunks)

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        mode: str = "hybrid",
        role: str = "public",
        filters: dict[str, Any] | None = None,
        use_reranker: bool = False
    ) -> tuple[list[RetrievalResult], bool]:

        # Normalize policy IDs before retrieval
        query = normalize_query(query)

        clean = validate_filters(filters)

        if mode == "dense":
            return self.dense.retrieve(
                query, top_k=top_k, role=role, filters=clean
            ), False

        if mode == "lexical":
            return self.lexical.retrieve(
                query, top_k=top_k, role=role, filters=clean
            ), False

        dense_res = self.dense.retrieve(
            query, top_k=top_k * 2, role=role, filters=clean
        )

        bm25_res = self.lexical.retrieve(
            query, top_k=top_k * 2, role=role, filters=clean
        )

        return reciprocal_rank_fusion(
            [dense_res, bm25_res],
            top_k=top_k
        ), False