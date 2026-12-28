"""SOP retrieval. Every answer must cite document and section (increment 2.3).

`KeywordRetriever` is a local stand-in so the agent runs offline and in tests.
`BedrockKBRetriever` queries a Bedrock Knowledge Base once one exists.
"""

from dataclasses import dataclass
from typing import Any, Protocol

import boto3

from sdc.config import get_settings
from sdc.domain.models import Citation


@dataclass
class SopChunk:
    document: str
    section: str
    text: str


class Retriever(Protocol):
    def retrieve(self, query: str, k: int = 3) -> list[Citation]: ...


class KeywordRetriever:
    """Naive term-overlap retriever over an in-memory list of SOP chunks."""

    def __init__(self, chunks: list[SopChunk]) -> None:
        self.chunks = chunks

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        terms = set(query.lower().split())
        scored = [(len(terms & set(c.text.lower().split())), c) for c in self.chunks]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: s[0], reverse=True)
        return [
            Citation(document=c.document, section=c.section, snippet=c.text[:200])
            for _, c in scored[:k]
        ]


class BedrockKBRetriever:
    def __init__(self, knowledge_base_id: str | None = None, client: Any = None) -> None:
        settings = get_settings()
        self.kb_id = knowledge_base_id or settings.knowledge_base_id
        if not self.kb_id:
            raise ValueError("SDC_KNOWLEDGE_BASE_ID is not set")
        self._client = client or boto3.client(
            "bedrock-agent-runtime", region_name=settings.aws_region
        )

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        resp = self._client.retrieve(
            knowledgeBaseId=self.kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": k}},
        )
        out = []
        for r in resp.get("retrievalResults", []):
            uri = r.get("location", {}).get("s3Location", {}).get("uri", "unknown")
            out.append(
                Citation(
                    document=uri,
                    section=str(r.get("metadata", {}).get("section", "")),
                    snippet=r.get("content", {}).get("text", "")[:200],
                )
            )
        return out


# Placeholder SOP snippets until the data pack's 40 SOPs are ingested.
DEFAULT_SOP_CHUNKS = [
    SopChunk(
        "SOP-01 SSI Mismatch",
        "3.1",
        "Verify counterparty ssi against the golden ssi record before contacting the counterparty.",
    ),
    SopChunk(
        "SOP-02 Allocation",
        "2.4",
        "Missing allocation: request allocation details from the investment manager.",
    ),
    SopChunk(
        "SOP-03 Price Quantity",
        "4.2",
        "Price or quantity mismatch: compare confirmation to booked trade; "
        "escalate if above tolerance.",
    ),
    SopChunk(
        "SOP-04 Unmatched Confirmation",
        "1.3",
        "Unmatched confirmation: chase the counterparty to affirm before cut-off.",
    ),
]
