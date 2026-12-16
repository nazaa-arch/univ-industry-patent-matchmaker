"""Core data models for the University-to-Industry Research & Patent Matchmaker."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


VALID_ASSET_TYPES = ("patent", "research", "prototype")
VALID_LICENSING_STATUSES = ("available", "co_development", "licensed_non_exclusive", "open_research")


def validate_trl(trl: int, field_name: str = "trl") -> int:
    """Validate Technology Readiness Level (1..9)."""
    if not isinstance(trl, int) or isinstance(trl, bool) or not (1 <= trl <= 9):
        raise ValueError(f"{field_name} must be an integer between 1 and 9, got {trl!r}")
    return trl


@dataclass(frozen=True)
class ResearchAsset:
    """Represents a university patent, research output, or lab prototype."""

    id: str
    title: str
    asset_type: str  # "patent" | "research" | "prototype"
    university: str
    lab_or_faculty: str
    inventors: list[str]
    trl: int  # Technology Readiness Level (1..9)
    sectors: list[str]
    keywords: list[str]
    abstract: str
    claims_or_findings: list[str]
    patent_number: str = ""
    year: int = 2026
    licensing_status: str = "available"

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("ResearchAsset.id cannot be empty")
        if not self.title.strip():
            raise ValueError("ResearchAsset.title cannot be empty")
        if self.asset_type not in VALID_ASSET_TYPES:
            raise ValueError(
                f"asset_type must be one of {VALID_ASSET_TYPES}, got {self.asset_type!r}"
            )
        validate_trl(self.trl, "trl")

    @property
    def searchable_chunks(self) -> list[tuple[str, str]]:
        """Return labeled text chunks for granular RAG retrieval."""
        chunks: list[tuple[str, str]] = [
            ("title_and_keywords", f"{self.title}. Keywords: {', '.join(self.keywords)}. Sectors: {', '.join(self.sectors)}"),
            ("abstract", self.abstract),
        ]
        for idx, claim in enumerate(self.claims_or_findings, start=1):
            chunks.append((f"claim_{idx}", claim))
        return chunks

    @property
    def full_text(self) -> str:
        """Concatenate all descriptive fields into one searchable document."""
        return " ".join(text for _, text in self.searchable_chunks)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "asset_type": self.asset_type,
            "university": self.university,
            "lab_or_faculty": self.lab_or_faculty,
            "inventors": list(self.inventors),
            "trl": self.trl,
            "sectors": list(self.sectors),
            "keywords": list(self.keywords),
            "abstract": self.abstract,
            "claims_or_findings": list(self.claims_or_findings),
            "patent_number": self.patent_number,
            "year": self.year,
            "licensing_status": self.licensing_status,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResearchAsset:
        return cls(
            id=str(data["id"]),
            title=str(data["title"]),
            asset_type=str(data.get("asset_type", "research")),
            university=str(data.get("university", "Unknown University")),
            lab_or_faculty=str(data.get("lab_or_faculty", "General R&D")),
            inventors=[str(x) for x in data.get("inventors", [])],
            trl=int(data.get("trl", 4)),
            sectors=[str(x) for x in data.get("sectors", [])],
            keywords=[str(x) for x in data.get("keywords", [])],
            abstract=str(data.get("abstract", "")),
            claims_or_findings=[str(x) for x in data.get("claims_or_findings", [])],
            patent_number=str(data.get("patent_number", "")),
            year=int(data.get("year", 2026)),
            licensing_status=str(data.get("licensing_status", "available")),
        )


@dataclass(frozen=True)
class IndustryNeed:
    """Represents an industrial R&D problem statement or technology demand."""

    id: str
    company: str
    sector: str
    problem_statement: str
    target_trl: int = 6
    required_keywords: list[str] = field(default_factory=list)
    preferred_asset_types: list[str] = field(default_factory=list)
    timeline_months: int = 12

    def __post_init__(self) -> None:
        if not self.problem_statement.strip():
            raise ValueError("IndustryNeed.problem_statement cannot be empty")
        validate_trl(self.target_trl, "target_trl")

    @property
    def query_text(self) -> str:
        parts = [self.problem_statement, self.sector]
        if self.required_keywords:
            parts.append(" ".join(self.required_keywords))
        return " ".join(parts)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "company": self.company,
            "sector": self.sector,
            "problem_statement": self.problem_statement,
            "target_trl": self.target_trl,
            "required_keywords": list(self.required_keywords),
            "preferred_asset_types": list(self.preferred_asset_types),
            "timeline_months": self.timeline_months,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> IndustryNeed:
        return cls(
            id=str(data.get("id", "need-custom")),
            company=str(data.get("company", "Industry Partner")),
            sector=str(data.get("sector", "General Industry")),
            problem_statement=str(data["problem_statement"]),
            target_trl=int(data.get("target_trl", 6)),
            required_keywords=[str(x) for x in data.get("required_keywords", [])],
            preferred_asset_types=[str(x) for x in data.get("preferred_asset_types", [])],
            timeline_months=int(data.get("timeline_months", 12)),
        )


@dataclass(frozen=True)
class EvidenceChunk:
    """Retrieved text passage from an asset supporting the RAG match."""

    chunk_label: str
    text: str
    score: float


@dataclass(frozen=True)
class MatchResult:
    """Scored match between an IndustryNeed and a ResearchAsset."""

    asset: ResearchAsset
    overall_score: float
    semantic_score: float
    bm25_score: float
    trl_alignment_score: float
    sector_bonus: float
    matched_terms: list[str]
    evidence_chunks: list[EvidenceChunk]
    collaboration_mode: str
    trl_gap: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "asset": self.asset.to_dict(),
            "overall_score": round(self.overall_score, 4),
            "semantic_score": round(self.semantic_score, 4),
            "bm25_score": round(self.bm25_score, 4),
            "trl_alignment_score": round(self.trl_alignment_score, 4),
            "sector_bonus": round(self.sector_bonus, 4),
            "matched_terms": list(self.matched_terms),
            "evidence_chunks": [
                {
                    "chunk_label": c.chunk_label,
                    "text": c.text,
                    "score": round(c.score, 4),
                }
                for c in self.evidence_chunks
            ],
            "collaboration_mode": self.collaboration_mode,
            "trl_gap": self.trl_gap,
        }


@dataclass(frozen=True)
class RagPartnershipBrief:
    """Grounded Retrieval-Augmented Generation partnership brief."""

    need: IndustryNeed
    matches: list[MatchResult]
    executive_summary: str
    recommended_pathway: str
    grounded_citations: list[dict[str, Any]]
    next_steps: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "need": self.need.to_dict(),
            "matches": [m.to_dict() for m in self.matches],
            "executive_summary": self.executive_summary,
            "recommended_pathway": self.recommended_pathway,
            "grounded_citations": list(self.grounded_citations),
            "next_steps": list(self.next_steps),
        }

    def to_markdown(self) -> str:
        lines = [
            f"# University-Industry R&D Matchmaking Brief: {self.need.company}",
            "",
            f"- **Sector:** {self.need.sector}",
            f"- **Target TRL:** TRL {self.need.target_trl}",
            f"- **Timeline:** {self.need.timeline_months} months",
            f"- **Problem Statement:** {self.need.problem_statement}",
            "",
            "## Executive Summary",
            self.executive_summary,
            "",
            f"## Recommended Collaboration Pathway",
            self.recommended_pathway,
            "",
            "## Top Ranked University Patents & Research",
        ]
        if not self.matches:
            lines.append("No matching university assets met the current filters.")
        for idx, match in enumerate(self.matches, start=1):
            a = match.asset
            patent_tag = f" ({a.patent_number})" if a.patent_number else ""
            lines.extend(
                [
                    f"### {idx}. [{a.id}] {a.title}{patent_tag}",
                    f"- **Institution:** {a.university} — {a.lab_or_faculty}",
                    f"- **Type & Readiness:** {a.asset_type.upper()} | TRL {a.trl} (gap: {match.trl_gap:+d} vs target TRL {self.need.target_trl})",
                    f"- **Match Score:** {match.overall_score:.1%} (Semantic: {match.semantic_score:.1%}, BM25: {match.bm25_score:.1%}, TRL Fit: {match.trl_alignment_score:.1%})",
                    f"- **Suggested Mode:** {match.collaboration_mode}",
                    f"- **Matched Concepts:** {', '.join(match.matched_terms) if match.matched_terms else 'semantic subword overlap'}",
                ]
            )
            if match.evidence_chunks:
                top_chunk = match.evidence_chunks[0]
                lines.append(f"- **Grounded Evidence (`{top_chunk.chunk_label}`):** {top_chunk.text}")
            lines.append("")

        lines.append("## Recommended Next Steps")
        for step in self.next_steps:
            lines.append(f"- {step}")
        return "\n".join(lines)
