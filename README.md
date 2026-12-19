# University-to-Industry Research & Patent Matchmaker

[![CI](https://github.com/nazaa-arch/univ-industry-patent-matchmaker/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/univ-industry-patent-matchmaker/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

A semantic RAG (Retrieval-Augmented Generation) matchmaker connecting university patents, lab prototypes, and research outputs with industrial R&D needs.

Inspired by **PRIMA X CEO Summit ITB 2026** ([International Media](https://www.internationalmedia.id/2026/12/itb-satukan-riset-dan-industri-lewat.html)), this starter repository demonstrates how Technology Transfer Offices (TTOs) and industrial R&D teams can bridge the commercialization gap using hybrid semantic retrieval, Technology Readiness Level (TRL) alignment, and grounded partnership brief generation.

## Key Features

- **Zero-Dependency Python Core (`patent_matchmaker`)**: Runs using only the Python standard library (`>=3.10`)—no external vector database or API keys required to run and test.
- **Hybrid Semantic + Lexical Retrieval**: Combines TF-IDF cosine similarity, BM25 ranking, and signed subword-hashed embeddings (`hashed_subword_embedding`) for robust matching across technical terminology.
- **Bilingual EN/ID Domain Normalization**: Understands English and Indonesian industrial terms and maps domain synonyms (e.g., *daur ulang baterai* ↔ *battery recycling*, *limbah cair* ↔ *wastewater*).
- **TRL-Aware Compatibility & Collaboration Modes**: Scores readiness alignment (`TRL 1–9`) and recommends partnership pathways (*Direct IP Licensing*, *Pilot Scale-Up*, *Co-Development*, or *Consortium Grant*).
- **Grounded RAG Briefs**: Retrieves passage-level evidence chunks (`title_and_keywords`, `abstract`, `claim_N`) and synthesizes structured Markdown or JSON partnership briefs with exact citations.
- **TypeScript / Next.js Starter Dashboard (`src/`)**: Interactive UI mirroring the Python matching engine for browsing matches, adjusting Target TRL sliders, and generating briefs in the browser.

## Architecture

```text
univ-industry-patent-matchmaker/
├── patent_matchmaker/          # Pure Python stdlib package
│   ├── models.py               # ResearchAsset, IndustryNeed, MatchResult, RagPartnershipBrief
│   ├── text_processing.py      # Bilingual tokenizer, synonym mapper, subword embeddings
│   ├── rag_engine.py           # Hybrid TF-IDF/BM25/subword retriever & grounded brief builder
│   ├── sample_data.py          # Curated university patents & industrial R&D needs
│   ├── cli.py                  # Argparse CLI (`demo`, `match`, `brief`, `catalog`)
│   └── __main__.py             # `python -m patent_matchmaker` entrypoint
├── data/
│   └── sample_need.json        # Example IndustryNeed JSON payload
├── src/                        # TypeScript / Next.js App Router starter UI
│   ├── lib/
│   │   ├── types.ts
│   │   ├── sampleData.ts
│   │   └── matchmaker.ts       # TypeScript port of the hybrid RAG matchmaker
│   └── app/
│       ├── layout.tsx
│       ├── globals.css
│       └── page.tsx            # Interactive R&D matchmaker dashboard
└── tests/                      # Python unittest suite
    ├── test_text_processing.py
    ├── test_rag_engine.py
    └── test_cli.py
```

## Installation & Quick Start

### Python CLI (Zero Dependencies)

Requires Python 3.10+.

```bash
# Run the built-in PRIMA X CEO Summit demo brief
python -m patent_matchmaker demo

# Match an industry R&D problem statement
python -m patent_matchmaker match \
  --company "PT Tekstil Hijau" \
  --sector "Textile & Apparel" \
  --query "anti-fouling membrane filtration for textile dye wastewater" \
  --target-trl 7

# Generate a grounded partnership brief from a JSON file
python -m patent_matchmaker brief --need-file data/sample_need.json --format markdown

# Inspect the indexed university patent/research catalog
python -m patent_matchmaker catalog --min-trl 6
```

### Python API Example

```python
from patent_matchmaker import IndustryNeed, MatchmakerEngine, SAMPLE_ASSETS

engine = MatchmakerEngine()
engine.index_assets(SAMPLE_ASSETS)

need = IndustryNeed(
    id="IND-001",
    company="PT Nusantara Battery Metals",
    sector="EV & Energy Storage",
    problem_statement="Low-emission hydrometallurgical recovery of lithium and cobalt from spent EV batteries.",
    target_trl=6,
    required_keywords=["battery", "recycling", "lithium", "cobalt"],
)

brief = engine.generate_rag_brief(need, top_k=3)
print(brief.to_markdown())
```

### TypeScript / Next.js Dashboard (Optional)

```bash
npm install
npm run dev
```

Open `http://localhost:3000` to explore the interactive matchmaking dashboard.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](LICENSE).
