"""Hybrid semantic + BM25 + TRL-aware RAG matchmaking engine."""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .models import (
    EvidenceChunk,
    IndustryNeed,
    MatchResult,
    RagPartnershipBrief,
    ResearchAsset,
)
from .text_processing import (
    cosine_dense,
    cosine_sparse,
    hashed_subword_embedding,
    tokenize,
)


class MatchmakerEngine:
    """Indexes university patents/research and retrieves grounded matches for industrial needs."""

    def __init__(self, embedding_dim: int = 128) -> None:
        self.embedding_dim = embedding_dim
        self._assets: list[ResearchAsset] = []
        self._asset_by_id: dict[str, ResearchAsset] = {}
        self._doc_tokens: dict[str, list[str]] = {}
        self._doc_tf: dict[str, Counter[str]] = {}
        self._doc_tfidf: dict[str, dict[str, float]] = {}
        self._doc_dense: dict[str, list[float]] = {}
        self._chunk_vectors: dict[str, list[tuple[str, str, dict[str, float], list[float]]]] = {}
        self._idf: dict[str, float] = {}
        self._avg_doc_len: float = 0.0

    @property
    def assets(self) -> list[ResearchAsset]:
        return list(self._assets)

    def index_assets(self, assets: Iterable[ResearchAsset]) -> None:
        """Build hybrid inverted, TF-IDF, BM25, and subword-vector indices."""
        unique_assets: dict[str, ResearchAsset] = {}
        for asset in assets:
            unique_assets[asset.id] = asset

        self._assets = list(unique_assets.values())
        self._asset_by_id = dict(unique_assets)
        self._doc_tokens.clear()
        self._doc_tf.clear()
        self._doc_tfidf.clear()
        self._doc_dense.clear()
        self._chunk_vectors.clear()
        self._idf.clear()

        n_docs = len(self._assets)
        if n_docs == 0:
            self._avg_doc_len = 0.0
            return

        doc_freq: Counter[str] = Counter()
        total_len = 0

        for asset in self._assets:
            tokens = tokenize(asset.full_text, expand_synonyms=True)
            self._doc_tokens[asset.id] = tokens
            tf = Counter(tokens)
            self._doc_tf[asset.id] = tf
            total_len += len(tokens)
            for term in tf:
                doc_freq[term] += 1
            self._doc_dense[asset.id] = hashed_subword_embedding(
                asset.full_text, dim=self.embedding_dim
            )

        self._avg_doc_len = total_len / n_docs if n_docs > 0 else 0.0

        # Smooth IDF: log((N + 1) / (df + 1)) + 1.0
        for term, df in doc_freq.items():
            self._idf[term] = math.log((n_docs + 1.0) / (df + 1.0)) + 1.0

        for asset in self._assets:
            tf = self._doc_tf[asset.id]
            doc_len = max(len(self._doc_tokens[asset.id]), 1)
            self._doc_tfidf[asset.id] = {
                term: (count / doc_len) * self._idf.get(term, 1.0)
                for term, count in tf.items()
            }

            chunk_entries: list[tuple[str, str, dict[str, float], list[float]]] = []
            for label, text in asset.searchable_chunks:
                c_tokens = tokenize(text, expand_synonyms=True)
                c_len = max(len(c_tokens), 1)
                c_tf = Counter(c_tokens)
                c_tfidf = {
                    term: (cnt / c_len) * self._idf.get(term, 1.0)
                    for term, cnt in c_tf.items()
                }
                c_dense = hashed_subword_embedding(text, dim=self.embedding_dim)
                chunk_entries.append((label, text, c_tfidf, c_dense))
            self._chunk_vectors[asset.id] = chunk_entries

    def _bm25_raw(self, query_tokens: list[str], asset_id: str, k1: float = 1.5, b: float = 0.75) -> float:
        if not query_tokens or self._avg_doc_len == 0.0:
            return 0.0
        tf = self._doc_tf[asset_id]
        doc_len = len(self._doc_tokens[asset_id])
        n_docs = len(self._assets)
        score = 0.0
        for term in set(query_tokens):
            f = tf.get(term, 0)
            if f == 0:
                continue
            df = sum(1 for tfs in self._doc_tf.values() if term in tfs)
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            denom = f + k1 * (1.0 - b + b * (doc_len / self._avg_doc_len))
            score += idf * ((f * (k1 + 1.0)) / denom)
        return score

    @staticmethod
    def _trl_alignment(asset_trl: int, target_trl: int) -> float:
        diff = asset_trl - target_trl
        if diff >= 0:
            # Ready or slightly more mature than requested: mild decay for excess gap
            return max(0.25, 1.0 - 0.06 * diff)
        # Immature compared to target: steeper penalty because scale-up risk is higher
        return max(0.05, 1.0 - 0.14 * abs(diff))

    @staticmethod
    def _sector_bonus(asset: ResearchAsset, need: IndustryNeed) -> float:
        need_sector_tokens = set(tokenize(need.sector, expand_synonyms=True))
        if not need_sector_tokens:
            return 0.0
        asset_sector_tokens = set(
            tokenize(" ".join(asset.sectors), expand_synonyms=True)
        )
        overlap = need_sector_tokens & asset_sector_tokens
        if not overlap:
            return 0.0
        return min(1.0, len(overlap) / len(need_sector_tokens))

    @staticmethod
    def _recommend_collaboration_mode(asset: ResearchAsset, target_trl: int) -> str:
        gap = asset.trl - target_trl
        if asset.trl >= 7 and gap >= 0:
            return "Direct IP Licensing & Commercial Deployment"
        if asset.trl >= 5 and gap >= -1:
            return "Pilot Scale-Up & Joint Industry Validation"
        if asset.trl >= 3:
            return "Co-Development / Sponsored Contract R&D"
        return "Foundational Joint Research Grant / Consortium"

    def _retrieve_evidence_chunks(
        self,
        asset_id: str,
        query_tfidf: dict[str, float],
        query_dense: list[float],
        max_chunks: int = 2,
    ) -> list[EvidenceChunk]:
        scored: list[EvidenceChunk] = []
        for label, text, c_tfidf, c_dense in self._chunk_vectors.get(asset_id, []):
            sparse_sim = cosine_sparse(query_tfidf, c_tfidf)
            dense_sim = cosine_dense(query_dense, c_dense)
            combined = 0.65 * sparse_sim + 0.35 * dense_sim
            scored.append(EvidenceChunk(chunk_label=label, text=text, score=combined))
        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:max_chunks]

    def match(
        self,
        need: IndustryNeed | str,
        top_k: int = 5,
        min_trl: int = 1,
        asset_types: Iterable[str] | None = None,
        min_score: float = 0.05,
    ) -> list[MatchResult]:
        """Match an IndustryNeed or raw query string against indexed university assets."""
        if isinstance(need, str):
            clean = need.strip()
            if not clean:
                raise ValueError("Query string cannot be empty")
            need_obj = IndustryNeed(
                id="need-adhoc",
                company="Ad-hoc Industry Inquiry",
                sector="General",
                problem_statement=clean,
            )
        else:
            need_obj = need

        if top_k <= 0 or not self._assets:
            return []

        allowed_types = set(asset_types) if asset_types else set(need_obj.preferred_asset_types)

        query_text = need_obj.query_text
        query_tokens = tokenize(query_text, expand_synonyms=True)
        if not query_tokens:
            return []

        q_len = len(query_tokens)
        q_tf = Counter(query_tokens)
        query_tfidf = {
            term: (cnt / q_len) * self._idf.get(term, 1.0)
            for term, cnt in q_tf.items()
        }
        query_dense = hashed_subword_embedding(query_text, dim=self.embedding_dim)
        query_term_set = set(query_tokens)

        candidates: list[tuple[ResearchAsset, float, float, float, float, float, list[str]]] = []
        raw_bm25_scores: dict[str, float] = {}

        for asset in self._assets:
            if asset.trl < min_trl:
                continue
            if allowed_types and asset.asset_type not in allowed_types:
                continue
            raw_bm25_scores[asset.id] = self._bm25_raw(query_tokens, asset.id)

        max_bm25 = max(raw_bm25_scores.values(), default=0.0)

        for asset in self._assets:
            if asset.id not in raw_bm25_scores:
                continue
            sparse_sim = cosine_sparse(query_tfidf, self._doc_tfidf[asset.id])
            dense_sim = cosine_dense(query_dense, self._doc_dense[asset.id])
            semantic_score = 0.65 * sparse_sim + 0.35 * dense_sim
            bm25_norm = (raw_bm25_scores[asset.id] / max_bm25) if max_bm25 > 0.0 else 0.0
            trl_score = self._trl_alignment(asset.trl, need_obj.target_trl)
            sector_bonus = self._sector_bonus(asset, need_obj)

            # Lexical + semantic signal gates relevance so pure TRL fit doesn't rank unrelated patents.
            relevance = 0.55 * semantic_score + 0.45 * bm25_norm
            if relevance <= 0.01:
                continue

            overall = (
                0.50 * semantic_score
                + 0.25 * bm25_norm
                + 0.15 * trl_score
                + 0.10 * sector_bonus
            )
            if overall < min_score:
                continue

            doc_term_set = set(self._doc_tokens[asset.id])
            matched = sorted(query_term_set & doc_term_set)
            candidates.append(
                (asset, overall, semantic_score, bm25_norm, trl_score, sector_bonus, matched)
            )

        candidates.sort(key=lambda item: item[1], reverse=True)
        results: list[MatchResult] = []
        for asset, overall, sem, bm25, trl_sc, sec_b, matched in candidates[:top_k]:
            chunks = self._retrieve_evidence_chunks(asset.id, query_tfidf, query_dense)
            results.append(
                MatchResult(
                    asset=asset,
                    overall_score=overall,
                    semantic_score=sem,
                    bm25_score=bm25,
                    trl_alignment_score=trl_sc,
                    sector_bonus=sec_b,
                    matched_terms=matched[:12],
                    evidence_chunks=chunks,
                    collaboration_mode=self._recommend_collaboration_mode(
                        asset, need_obj.target_trl
                    ),
                    trl_gap=asset.trl - need_obj.target_trl,
                )
            )
        return results

    def generate_rag_brief(
        self,
        need: IndustryNeed | str,
        top_k: int = 3,
        min_trl: int = 1,
        asset_types: Iterable[str] | None = None,
    ) -> RagPartnershipBrief:
        """Retrieve relevant assets and synthesize a strictly grounded partnership brief."""
        need_obj = (
            IndustryNeed(
                id="need-adhoc",
                company="Ad-hoc Industry Inquiry",
                sector="General",
                problem_statement=need.strip(),
            )
            if isinstance(need, str)
            else need
        )
        matches = self.match(
            need_obj, top_k=top_k, min_trl=min_trl, asset_types=asset_types
        )

        if not matches:
            return RagPartnershipBrief(
                need=need_obj,
                matches=[],
                executive_summary=(
                    f"No indexed university patents or research assets matched "
                    f"'{need_obj.problem_statement}' above the relevance threshold (min TRL {min_trl})."
                ),
                recommended_pathway="Broaden keyword scope, lower minimum TRL, or issue a custom Call for Research Proposals to partner universities.",
                grounded_citations=[],
                next_steps=[
                    "Refine technical keywords or include alternative process terminology.",
                    "Lower the TRL filter to surface early-stage lab prototypes (TRL 2-4).",
                    "Submit a problem brief to University Technology Transfer Offices (TTO).",
                ],
            )

        top = matches[0]
        citations: list[dict[str, str | int | float]] = []
        for m in matches:
            snippet = m.evidence_chunks[0].text if m.evidence_chunks else m.asset.abstract
            citations.append(
                {
                    "asset_id": m.asset.id,
                    "title": m.asset.title,
                    "university": m.asset.university,
                    "patent_number": m.asset.patent_number,
                    "trl": m.asset.trl,
                    "score": round(m.overall_score, 4),
                    "cited_evidence": snippet,
                }
            )

        avg_trl = sum(m.asset.trl for m in matches) / len(matches)
        patent_count = sum(1 for m in matches if m.asset.asset_type == "patent")
        exec_summary = (
            f"Identified {len(matches)} relevant university asset(s) ({patent_count} granted/filed patent(s), "
            f"average TRL {avg_trl:.1f}) for {need_obj.company} in the {need_obj.sector} sector. "
            f"The top-ranked match is [{top.asset.id}] '{top.asset.title}' from {top.asset.university} "
            f"({top.asset.lab_or_faculty}) at TRL {top.asset.trl} with an overall match score of "
            f"{top.overall_score:.1%}, driven by shared concepts ({', '.join(top.matched_terms[:6]) or 'semantic overlap'})."
        )

        pathway = (
            f"Primary recommendation: {top.collaboration_mode} around [{top.asset.id}]. "
            f"With asset TRL {top.asset.trl} vs. target TRL {need_obj.target_trl} "
            f"(gap {top.trl_gap:+d}) and a {need_obj.timeline_months}-month horizon, "
            + (
                "the technology is mature enough for immediate licensing and industrial pilot validation."
                if top.trl_gap >= 0
                else "a joint validation sprint with the originating lab is advised to bridge the remaining TRL gap."
            )
        )

        next_steps = [
            f"Initiate NDA and technical disclosure review with {top.asset.university} ({top.asset.lab_or_faculty}) for [{top.asset.id}].",
            f"Verify benchmark performance from cited evidence against {need_obj.company}'s plant/product specifications.",
            f"Structure a {min(need_obj.timeline_months, 6)}-month milestone plan aligned with '{top.collaboration_mode}'.",
        ]
        if len(matches) > 1:
            backup_ids = ", ".join(f"[{m.asset.id}]" for m in matches[1:])
            next_steps.append(
                f"Evaluate secondary candidates ({backup_ids}) as complementary IP or fallback R&D tracks."
            )

        return RagPartnershipBrief(
            need=need_obj,
            matches=matches,
            executive_summary=exec_summary,
            recommended_pathway=pathway,
            grounded_citations=citations,
            next_steps=next_steps,
        )

    def save_catalog(self, path: str | Path) -> None:
        """Persist indexed assets to a JSON file."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = [asset.to_dict() for asset in self._assets]
        target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def from_json_file(cls, path: str | Path) -> MatchmakerEngine:
        """Load assets from a JSON file and return an indexed MatchmakerEngine."""
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("Asset catalog JSON must be a list of asset objects")
        assets = [ResearchAsset.from_dict(item) for item in raw]
        engine = cls()
        engine.index_assets(assets)
        return engine
