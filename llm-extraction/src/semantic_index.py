from __future__ import annotations

from typing import Dict, List

import requests

from .config import (
    ENABLE_SEMANTIC_INDEXING,
    PINECONE_API_KEY,
    PINECONE_HOST,
    PINECONE_NAMESPACE,
    VOYAGE_API_KEY,
    VOYAGE_EMBED_MODEL,
)
from .models import CaseMetadata


def _embed_texts(texts: List[str]) -> List[List[float]]:
    if not VOYAGE_API_KEY:
        raise ValueError("VOYAGE_API_KEY is required when semantic indexing is enabled")

    response = requests.post(
        "https://api.voyageai.com/v1/embeddings",
        headers={
            "Authorization": f"Bearer {VOYAGE_API_KEY}",
            "Content-Type": "application/json",
        },
        json={"model": VOYAGE_EMBED_MODEL, "input": texts},
        timeout=60,
    )
    response.raise_for_status()

    body = response.json()
    return [item["embedding"] for item in body.get("data", [])]


def _case_to_chunks(case: CaseMetadata) -> List[str]:
    base = [
        f"Court: {case.court}",
        f"Case Number: {case.case_number}",
        f"Case Title: {case.case_title}",
        f"Filing Date: {case.filing_date}",
        f"Status: {case.status}",
    ]

    parties = [f"Party: {p.name} ({p.role})" for p in case.parties]
    events = [
        f"Event {event.date}: {event.description}"
        + (f" [Doc {event.document_number}]" if event.document_number else "")
        for event in case.events
    ]

    return ["\n".join(base)] + parties + events


def _build_vectors(case: CaseMetadata, source_id: str) -> List[Dict[str, object]]:
    chunks = _case_to_chunks(case)
    embeddings = _embed_texts(chunks)

    vectors = []
    for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        vectors.append(
            {
                "id": f"{source_id}:{idx}",
                "values": embedding,
                "metadata": {
                    "source_id": source_id,
                    "chunk_index": idx,
                    "text": chunk,
                    "case_number": case.case_number,
                },
            }
        )

    return vectors


def _upsert_pinecone(vectors: List[Dict[str, object]]) -> None:
    if not PINECONE_API_KEY or not PINECONE_HOST:
        raise ValueError(
            "PINECONE_API_KEY and PINECONE_HOST are required when semantic indexing is enabled"
        )

    response = requests.post(
        f"https://{PINECONE_HOST}/vectors/upsert",
        headers={
            "Api-Key": PINECONE_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json={"namespace": PINECONE_NAMESPACE, "vectors": vectors},
        timeout=60,
    )
    response.raise_for_status()


def maybe_index_case(case: CaseMetadata, source_id: str) -> None:
    if not ENABLE_SEMANTIC_INDEXING:
        return

    vectors = _build_vectors(case=case, source_id=source_id)
    _upsert_pinecone(vectors=vectors)
