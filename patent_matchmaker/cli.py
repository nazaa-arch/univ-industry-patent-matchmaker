"""Command-line interface for University-to-Industry Research & Patent Matchmaker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .models import IndustryNeed
from .rag_engine import MatchmakerEngine
from .sample_data import SAMPLE_ASSETS, SAMPLE_NEEDS


def _load_engine(catalog_path: str | None) -> MatchmakerEngine:
    if catalog_path:
        return MatchmakerEngine.from_json_file(catalog_path)
    engine = MatchmakerEngine()
    engine.index_assets(SAMPLE_ASSETS)
    return engine


def _build_need_from_args(args: argparse.Namespace) -> IndustryNeed:
    if getattr(args, "need_file", None):
        raw = json.loads(Path(args.need_file).read_text(encoding="utf-8"))
        return IndustryNeed.from_dict(raw)

    query = (getattr(args, "query", None) or "").strip()
    if not query:
        raise ValueError("Provide either --query or --need-file.")

    keywords = [k.strip() for k in (getattr(args, "keywords", "") or "").split(",") if k.strip()]
    return IndustryNeed(
        id="need-cli",
        company=getattr(args, "company", "Industry Partner") or "Industry Partner",
        sector=getattr(args, "sector", "General Industry") or "General Industry",
        problem_statement=query,
        target_trl=getattr(args, "target_trl", 6),
        required_keywords=keywords,
        timeline_months=getattr(args, "timeline", 12),
    )


def _cmd_match(args: argparse.Namespace) -> int:
    engine = _load_engine(args.catalog)
    need = _build_need_from_args(args)
    asset_types = [args.type] if args.type else None
    results = engine.match(
        need,
        top_k=args.top_k,
        min_trl=args.min_trl,
        asset_types=asset_types,
    )

    if args.format == "json":
        print(json.dumps([r.to_dict() for r in results], indent=2, ensure_ascii=False))
        return 0

    if not results:
        print("No matching university patents or research assets found.")
        return 0

    print(f"Matches for: {need.company} ({need.sector}, Target TRL {need.target_trl})")
    print("-" * 72)
    for idx, res in enumerate(results, start=1):
        a = res.asset
        patent_info = f" | Patent: {a.patent_number}" if a.patent_number else ""
        print(f"{idx}. [{a.id}] {a.title}")
        print(f"   {a.university} ({a.lab_or_faculty}) | {a.asset_type.upper()} | TRL {a.trl}{patent_info}")
        print(
            f"   Score: {res.overall_score:.1%} "
            f"(Semantic {res.semantic_score:.1%}, BM25 {res.bm25_score:.1%}, TRL Fit {res.trl_alignment_score:.1%})"
        )
        print(f"   Mode: {res.collaboration_mode}")
        if res.evidence_chunks:
            print(f"   Evidence [{res.evidence_chunks[0].chunk_label}]: {res.evidence_chunks[0].text}")
        print()
    return 0


def _cmd_brief(args: argparse.Namespace) -> int:
    engine = _load_engine(args.catalog)
    need = _build_need_from_args(args)
    asset_types = [args.type] if args.type else None
    brief = engine.generate_rag_brief(
        need,
        top_k=args.top_k,
        min_trl=args.min_trl,
        asset_types=asset_types,
    )
    if args.format == "json":
        print(json.dumps(brief.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(brief.to_markdown())
    return 0


def _cmd_catalog(args: argparse.Namespace) -> int:
    engine = _load_engine(args.catalog)
    items = [
        a for a in engine.assets
        if a.trl >= args.min_trl and (not args.type or a.asset_type == args.type)
    ]
    if args.format == "json":
        print(json.dumps([a.to_dict() for a in items], indent=2, ensure_ascii=False))
        return 0
    print(f"Indexed University Assets ({len(items)}):")
    for a in items:
        pat = f" ({a.patent_number})" if a.patent_number else ""
        print(f"- [{a.id}] TRL {a.trl} | {a.asset_type.upper()} | {a.university} | {a.title}{pat}")
    return 0


def _cmd_demo(args: argparse.Namespace) -> int:
    engine = _load_engine(args.catalog)
    need = SAMPLE_NEEDS[0]
    brief = engine.generate_rag_brief(need, top_k=3)
    if args.format == "json":
        print(json.dumps(brief.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(brief.to_markdown())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="patent-matchmaker",
        description="Semantic RAG matchmaker connecting university research/patents with industry R&D needs.",
    )
    parser.add_argument(
        "--catalog",
        help="Optional path to a custom JSON catalog of research assets.",
        default=None,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # demo
    p_demo = sub.add_parser("demo", help="Run a built-in PRIMA X CEO Summit demo scenario.")
    p_demo.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_demo.set_defaults(func=_cmd_demo)

    # match
    p_match = sub.add_parser("match", help="Rank university patents and research against an industry need.")
    p_match.add_argument("--query", "-q", help="Industrial R&D problem statement.")
    p_match.add_argument("--need-file", help="Path to JSON file describing an IndustryNeed.")
    p_match.add_argument("--company", default="Industry Partner")
    p_match.add_argument("--sector", default="General Industry")
    p_match.add_argument("--keywords", default="", help="Comma-separated technical keywords.")
    p_match.add_argument("--target-trl", type=int, default=6)
    p_match.add_argument("--timeline", type=int, default=12)
    p_match.add_argument("--top-k", type=int, default=5)
    p_match.add_argument("--min-trl", type=int, default=1)
    p_match.add_argument("--type", choices=("patent", "research", "prototype"), default=None)
    p_match.add_argument("--format", choices=("text", "json"), default="text")
    p_match.set_defaults(func=_cmd_match)

    # brief
    p_brief = sub.add_parser("brief", help="Generate a grounded RAG partnership brief.")
    p_brief.add_argument("--query", "-q", help="Industrial R&D problem statement.")
    p_brief.add_argument("--need-file", help="Path to JSON file describing an IndustryNeed.")
    p_brief.add_argument("--company", default="Industry Partner")
    p_brief.add_argument("--sector", default="General Industry")
    p_brief.add_argument("--keywords", default="", help="Comma-separated technical keywords.")
    p_brief.add_argument("--target-trl", type=int, default=6)
    p_brief.add_argument("--timeline", type=int, default=12)
    p_brief.add_argument("--top-k", type=int, default=3)
    p_brief.add_argument("--min-trl", type=int, default=1)
    p_brief.add_argument("--type", choices=("patent", "research", "prototype"), default=None)
    p_brief.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_brief.set_defaults(func=_cmd_brief)

    # catalog
    p_cat = sub.add_parser("catalog", help="Inspect indexed university patents and research.")
    p_cat.add_argument("--min-trl", type=int, default=1)
    p_cat.add_argument("--type", choices=("patent", "research", "prototype"), default=None)
    p_cat.add_argument("--format", choices=("text", "json"), default="text")
    p_cat.set_defaults(func=_cmd_catalog)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
