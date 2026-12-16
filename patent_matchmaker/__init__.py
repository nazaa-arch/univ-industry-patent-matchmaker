"""University-to-Industry Research & Patent Matchmaker package."""

from .models import (
    EvidenceChunk,
    IndustryNeed,
    MatchResult,
    RagPartnershipBrief,
    ResearchAsset,
)
from .rag_engine import MatchmakerEngine
from .sample_data import SAMPLE_ASSETS, SAMPLE_NEEDS

__all__ = [
    "EvidenceChunk",
    "IndustryNeed",
    "MatchResult",
    "MatchmakerEngine",
    "RagPartnershipBrief",
    "ResearchAsset",
    "SAMPLE_ASSETS",
    "SAMPLE_NEEDS",
]

__version__ = "0.1.0"
