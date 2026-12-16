"use client";

import { useMemo, useState } from "react";
import { runMatchmaking } from "@/lib/matchmaker";
import { SAMPLE_ASSETS, SAMPLE_NEEDS } from "@/lib/sampleData";
import type { AssetType } from "@/lib/types";

export default function MatchmakerDashboard() {
  const [company, setCompany] = useState(SAMPLE_NEEDS[0].company);
  const [sector, setSector] = useState(SAMPLE_NEEDS[0].sector);
  const [problemStatement, setProblemStatement] = useState(SAMPLE_NEEDS[0].problemStatement);
  const [keywordsText, setKeywordsText] = useState(SAMPLE_NEEDS[0].requiredKeywords.join(", "));
  const [targetTrl, setTargetTrl] = useState(6);
  const [minTrl, setMinTrl] = useState(1);
  const [selectedType, setSelectedType] = useState<"all" | AssetType>("all");

  const brief = useMemo(() => {
    const keywords = keywordsText
      .split(",")
      .map((k) => k.trim())
      .filter(Boolean);
    return runMatchmaking(
      SAMPLE_ASSETS,
      {
        id: "ui-need",
        company: company || "Industry Partner",
        sector: sector || "General Industry",
        problemStatement: problemStatement || "industrial research",
        targetTrl,
        requiredKeywords: keywords,
        timelineMonths: 12,
      },
      {
        topK: 5,
        minTrl,
        assetTypes: selectedType === "all" ? undefined : [selectedType],
      }
    );
  }, [company, sector, problemStatement, keywordsText, targetTrl, minTrl, selectedType]);

  const loadPreset = (idx: number) => {
    const preset = SAMPLE_NEEDS[idx];
    setCompany(preset.company);
    setSector(preset.sector);
    setProblemStatement(preset.problemStatement);
    setKeywordsText(preset.requiredKeywords.join(", "));
    setTargetTrl(preset.targetTrl);
  };

  return (
    <main className="container">
      <header style={{ marginBottom: "1.75rem" }}>
        <span className="badge">PRIMA X CEO Summit Inspired RAG Engine</span>
        <h1 style={{ margin: "0.5rem 0 0.25rem", fontSize: "1.9rem" }}>
          University-to-Industry Research &amp; Patent Matchmaker
        </h1>
        <p style={{ margin: 0, color: "var(--muted)" }}>
          Semantic RAG retrieval matching campus patents, prototypes, and lab research with industrial R&amp;D challenges.
        </p>
      </header>

      <section className="card" style={{ marginBottom: "1.5rem" }}>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", marginBottom: "1rem" }}>
          <strong style={{ fontSize: "0.875rem", alignSelf: "center" }}>Load Industry Preset:</strong>
          {SAMPLE_NEEDS.map((need, idx) => (
            <button
              key={need.id}
              type="button"
              onClick={() => loadPreset(idx)}
              style={{
                padding: "0.35rem 0.75rem",
                borderRadius: "8px",
                border: "1px solid var(--border)",
                background: "#f9fafb",
                cursor: "pointer",
                fontSize: "0.8rem",
              }}
            >
              {need.company}
            </button>
          ))}
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "0.9rem" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            Company Name
            <input
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              style={{ padding: "0.5rem", borderRadius: "6px", border: "1px solid var(--border)" }}
            />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            Industry Sector
            <input
              value={sector}
              onChange={(e) => setSector(e.target.value)}
              style={{ padding: "0.5rem", borderRadius: "6px", border: "1px solid var(--border)" }}
            />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            Target TRL ({targetTrl})
            <input
              type="range"
              min={1}
              max={9}
              value={targetTrl}
              onChange={(e) => setTargetTrl(Number(e.target.value))}
            />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            Min Asset TRL ({minTrl})
            <input
              type="range"
              min={1}
              max={9}
              value={minTrl}
              onChange={(e) => setMinTrl(Number(e.target.value))}
            />
          </label>
        </div>

        <div style={{ marginTop: "0.9rem", display: "grid", gap: "0.9rem" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            Industrial R&amp;D Problem Statement (EN / ID supported)
            <textarea
              rows={3}
              value={problemStatement}
              onChange={(e) => setProblemStatement(e.target.value)}
              style={{ padding: "0.6rem", borderRadius: "6px", border: "1px solid var(--border)", fontFamily: "inherit" }}
            />
          </label>

          <div style={{ display: "flex", gap: "0.9rem", flexWrap: "wrap", alignItems: "end" }}>
            <label style={{ flex: "1 1 300px", display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
              Required Keywords (comma-separated)
              <input
                value={keywordsText}
                onChange={(e) => setKeywordsText(e.target.value)}
                style={{ padding: "0.5rem", borderRadius: "6px", border: "1px solid var(--border)" }}
              />
            </label>
            <label style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
              Asset Type
              <select
                value={selectedType}
                onChange={(e) => setSelectedType(e.target.value as "all" | AssetType)}
                style={{ padding: "0.5rem", borderRadius: "6px", border: "1px solid var(--border)" }}
              >
                <option value="all">All Types</option>
                <option value="patent">Patents Only</option>
                <option value="research">Research Only</option>
                <option value="prototype">Prototypes Only</option>
              </select>
            </label>
          </div>
        </div>
      </section>

      <section className="card" style={{ marginBottom: "1.5rem", background: "#f8fbff", borderColor: "#bfdbfe" }}>
        <h2 style={{ marginTop: 0, fontSize: "1.1rem", color: "var(--accent)" }}>
          Grounded RAG Partnership Brief
        </h2>
        <p style={{ margin: "0.4rem 0" }}>{brief.executiveSummary}</p>
        <p style={{ margin: "0.4rem 0", fontWeight: 600 }}>{brief.recommendedPathway}</p>
        <ul style={{ margin: "0.6rem 0 0", paddingLeft: "1.25rem", color: "var(--muted)", fontSize: "0.9rem" }}>
          {brief.nextSteps.map((step, i) => (
            <li key={i}>{step}</li>
          ))}
        </ul>
      </section>

      <section style={{ display: "grid", gap: "1rem" }}>
        {brief.matches.map((match, idx) => (
          <article key={match.asset.id} className="card">
            <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", flexWrap: "wrap" }}>
              <div>
                <span className="badge" style={{ marginRight: "0.5rem" }}>
                  #{idx + 1} · {match.asset.assetType.toUpperCase()} · TRL {match.asset.trl}
                </span>
                {match.asset.patentNumber && (
                  <span style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
                    Patent {match.asset.patentNumber}
                  </span>
                )}
                <h3 style={{ margin: "0.4rem 0 0.2rem" }}>
                  [{match.asset.id}] {match.asset.title}
                </h3>
                <p style={{ margin: 0, fontSize: "0.85rem", color: "var(--muted)" }}>
                  {match.asset.university} — {match.asset.labOrFaculty}
                </p>
              </div>
              <div style={{ textAlign: "right" }}>
                <div style={{ fontSize: "1.4rem", fontWeight: 700, color: "var(--success)" }}>
                  {(match.overallScore * 100).toFixed(1)}%
                </div>
                <div style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
                  Sem {(match.semanticScore * 100).toFixed(0)}% · BM25 {(match.bm25Score * 100).toFixed(0)}% · TRL {(match.trlAlignmentScore * 100).toFixed(0)}%
                </div>
              </div>
            </div>

            <p style={{ margin: "0.75rem 0 0.5rem", fontSize: "0.92rem" }}>{match.asset.abstract}</p>

            {match.evidenceChunks[0] && (
              <div
                style={{
                  background: "#f9fafb",
                  borderLeft: "3px solid var(--accent)",
                  padding: "0.5rem 0.75rem",
                  fontSize: "0.85rem",
                  marginBottom: "0.6rem",
                }}
              >
                <strong>Cited Evidence ({match.evidenceChunks[0].chunkLabel}):</strong>{" "}
                {match.evidenceChunks[0].text}
              </div>
            )}

            <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "0.5rem", fontSize: "0.82rem", color: "var(--muted)" }}>
              <span>
                <strong>Collaboration Mode:</strong> {match.collaborationMode}
              </span>
              <span>
                <strong>Matched Concepts:</strong> {match.matchedTerms.join(", ") || "semantic overlap"}
              </span>
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}
