import type {
  AssetType,
  EvidenceChunk,
  IndustryNeed,
  MatchResult,
  RagPartnershipBrief,
  ResearchAsset,
} from "./types";

const STOPWORDS = new Set([
  "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
  "in", "into", "is", "it", "its", "of", "on", "or", "that", "the", "their",
  "this", "to", "using", "via", "was", "were", "will", "with", "within", "can",
  "need", "needs", "seeking", "solution", "system", "method", "based", "high",
  "low", "new", "novel", "used", "use", "application", "industrial", "industry",
  "ada", "adalah", "akan", "atau", "dan", "dari", "dengan", "di", "untuk", "ini",
  "itu", "kami", "ke", "lebih", "melalui", "membutuhkan", "menggunakan", "pada",
  "perusahaan", "riset", "sebagai", "sistem", "solusi", "yang",
]);

const SYNONYM_GROUPS: string[][] = [
  ["battery", "batteries", "baterai", "liion", "lithium", "cathode", "katoda", "energy_storage"],
  ["recycle", "recycling", "daur_ulang", "recovery", "extraction", "hydrometallurgy"],
  ["water", "wastewater", "limbah_cair", "membrane", "membran", "filtration", "filtrasi"],
  ["ai", "artificial_intelligence", "machine_learning", "deep_learning", "computer_vision"],
  ["sensor", "iot", "predictive_maintenance", "vibration", "monitoring"],
  ["catalyst", "katalis", "enzyme", "enzim"],
  ["bioplastic", "biopolymer", "biodegradable", "bioplastik", "packaging"],
  ["palm_oil", "sawit", "oleochemical", "biolubricant"],
  ["concrete", "beton", "cement", "semen", "geopolymer", "fly_ash", "decarbonization", "low_carbon"],
  ["carbon", "co2", "karbon", "capture", "microalgae", "bioreactor"],
  ["agriculture", "pertanian", "drone", "multispectral", "crop"],
  ["nickel", "nikel", "cobalt", "kobalt", "smelter", "mining"],
  ["textile", "tekstil", "dye", "pewarna", "effluent"],
];

const SYNONYM_MAP = new Map<string, string>();
for (const group of SYNONYM_GROUPS) {
  const canonical = group[0];
  for (const term of group) {
    SYNONYM_MAP.set(term, canonical);
  }
}

const SUFFIXES = ["ations", "ation", "ments", "ment", "ities", "ity", "ing", "ies", "ied", "ers", "er", "ed", "es", "s"];

function lightStem(token: string): string {
  if (token.length <= 4 || token.includes("_") || /^\d+$/.test(token)) {
    return token;
  }
  for (const suffix of SUFFIXES) {
    if (token.endsWith(suffix) && token.length - suffix.length >= 4) {
      if (suffix === "ies" || suffix === "ied") {
        return token.slice(0, -3) + "y";
      }
      return token.slice(0, -suffix.length);
    }
  }
  return token;
}

export function tokenize(text: string): string[] {
  if (!text) return [];
  const normalized = text
    .toLowerCase()
    .replaceAll("li-ion", "liion")
    .replaceAll("lithium-ion", "liion")
    .replaceAll("daur ulang", "daur_ulang")
    .replaceAll("predictive maintenance", "predictive_maintenance")
    .replaceAll("palm oil", "palm_oil")
    .replaceAll("fly ash", "fly_ash")
    .replaceAll("low-carbon", "low_carbon")
    .replaceAll("low carbon", "low_carbon");

  const matches = normalized.match(/[a-z0-9]+(?:[-_][a-z0-9]+)*/g) ?? [];
  const out: string[] = [];
  for (const raw of matches) {
    const clean = raw.replaceAll("-", "_");
    if (STOPWORDS.has(clean) || clean.length <= 1) continue;
    const stemmed = lightStem(clean);
    if (STOPWORDS.has(stemmed)) continue;
    out.push(stemmed);
    const canonical = SYNONYM_MAP.get(clean) ?? SYNONYM_MAP.get(stemmed);
    if (canonical && canonical !== stemmed) {
      out.push(canonical);
    }
  }
  return out;
}

function termFreq(tokens: string[]): Map<string, number> {
  const map = new Map<string, number>();
  for (const t of tokens) {
    map.set(t, (map.get(t) ?? 0) + 1);
  }
  return map;
}

function cosineSparse(a: Map<string, number>, b: Map<string, number>): number {
  if (a.size === 0 || b.size === 0) return 0;
  let dot = 0;
  let normA = 0;
  let normB = 0;
  for (const [k, v] of a) {
    normA += v * v;
    const bv = b.get(k);
    if (bv !== undefined) dot += v * bv;
  }
  for (const v of b.values()) {
    normB += v * v;
  }
  if (dot <= 0 || normA === 0 || normB === 0) return 0;
  return Math.min(1, dot / (Math.sqrt(normA) * Math.sqrt(normB)));
}

function assetChunks(asset: ResearchAsset): Array<{ label: string; text: string }> {
  const chunks = [
    {
      label: "title_and_keywords",
      text: `${asset.title}. Keywords: ${asset.keywords.join(", ")}. Sectors: ${asset.sectors.join(", ")}`,
    },
    { label: "abstract", text: asset.abstract },
  ];
  asset.claimsOrFindings.forEach((claim, i) => {
    chunks.push({ label: `claim_${i + 1}`, text: claim });
  });
  return chunks;
}

function trlAlignment(assetTrl: number, targetTrl: number): number {
  const diff = assetTrl - targetTrl;
  if (diff >= 0) return Math.max(0.25, 1.0 - 0.06 * diff);
  return Math.max(0.05, 1.0 - 0.14 * Math.abs(diff));
}

function recommendCollaborationMode(asset: ResearchAsset, targetTrl: number): string {
  const gap = asset.trl - targetTrl;
  if (asset.trl >= 7 && gap >= 0) return "Direct IP Licensing & Commercial Deployment";
  if (asset.trl >= 5 && gap >= -1) return "Pilot Scale-Up & Joint Industry Validation";
  if (asset.trl >= 3) return "Co-Development / Sponsored Contract R&D";
  return "Foundational Joint Research Grant / Consortium";
}

export function runMatchmaking(
  assets: ResearchAsset[],
  need: IndustryNeed,
  options: { topK?: number; minTrl?: number; assetTypes?: AssetType[] } = {}
): RagPartnershipBrief {
  const topK = options.topK ?? 4;
  const minTrl = options.minTrl ?? 1;
  const allowedTypes = options.assetTypes?.length ? new Set(options.assetTypes) : null;

  const docTokens = new Map<string, string[]>();
  const docTf = new Map<string, Map<string, number>>();
  const df = new Map<string, number>();
  let totalLen = 0;

  for (const asset of assets) {
    const fullText = assetChunks(asset).map((c) => c.text).join(" ");
    const tokens = tokenize(fullText);
    docTokens.set(asset.id, tokens);
    const tf = termFreq(tokens);
    docTf.set(asset.id, tf);
    totalLen += tokens.length;
    for (const term of tf.keys()) {
      df.set(term, (df.get(term) ?? 0) + 1);
    }
  }

  const nDocs = assets.length;
  const avgLen = nDocs > 0 ? totalLen / nDocs : 1;
  const idf = new Map<string, number>();
  for (const [term, count] of df) {
    idf.set(term, Math.log((nDocs + 1) / (count + 1)) + 1);
  }

  const queryText = `${need.problemStatement} ${need.sector} ${need.requiredKeywords.join(" ")}`;
  const queryTokens = tokenize(queryText);
  const qTf = termFreq(queryTokens);
  const qTfIdf = new Map<string, number>();
  for (const [term, count] of qTf) {
    qTfIdf.set(term, (count / Math.max(queryTokens.length, 1)) * (idf.get(term) ?? 1));
  }
  const queryTermSet = new Set(queryTokens);

  const filtered = assets.filter(
    (a) => a.trl >= minTrl && (!allowedTypes || allowedTypes.has(a.assetType))
  );

  const rawBm25 = new Map<string, number>();
  for (const asset of filtered) {
    const tf = docTf.get(asset.id)!;
    const len = docTokens.get(asset.id)!.length;
    let score = 0;
    for (const term of queryTermSet) {
      const f = tf.get(term) ?? 0;
      if (f === 0) continue;
      const termDf = df.get(term) ?? 0;
      const bmIdf = Math.log(1 + (nDocs - termDf + 0.5) / (termDf + 0.5));
      const denom = f + 1.5 * (1 - 0.75 + 0.75 * (len / avgLen));
      score += bmIdf * ((f * 2.5) / denom);
    }
    rawBm25.set(asset.id, score);
  }
  const maxBm25 = Math.max(0, ...rawBm25.values());

  const needSectorTokens = new Set(tokenize(need.sector));
  const matches: MatchResult[] = [];

  for (const asset of filtered) {
    const tokens = docTokens.get(asset.id)!;
    const tf = docTf.get(asset.id)!;
    const docTfIdf = new Map<string, number>();
    for (const [term, count] of tf) {
      docTfIdf.set(term, (count / Math.max(tokens.length, 1)) * (idf.get(term) ?? 1));
    }

    const semanticScore = cosineSparse(qTfIdf, docTfIdf);
    const bm25Score = maxBm25 > 0 ? (rawBm25.get(asset.id) ?? 0) / maxBm25 : 0;
    const relevance = 0.55 * semanticScore + 0.45 * bm25Score;
    if (relevance <= 0.01) continue;

    const trlScore = trlAlignment(asset.trl, need.targetTrl);
    const assetSectorTokens = new Set(tokenize(asset.sectors.join(" ")));
    let sectorOverlap = 0;
    for (const st of needSectorTokens) {
      if (assetSectorTokens.has(st)) sectorOverlap++;
    }
    const sectorBonus = needSectorTokens.size > 0 ? Math.min(1, sectorOverlap / needSectorTokens.size) : 0;
    const overallScore = 0.5 * semanticScore + 0.25 * bm25Score + 0.15 * trlScore + 0.1 * sectorBonus;
    if (overallScore < 0.05) continue;

    const docSet = new Set(tokens);
    const matchedTerms = [...queryTermSet].filter((t) => docSet.has(t)).sort().slice(0, 12);

    const evidenceChunks: EvidenceChunk[] = assetChunks(asset)
      .map((c) => {
        const ct = tokenize(c.text);
        const cTf = termFreq(ct);
        const cVec = new Map<string, number>();
        for (const [term, cnt] of cTf) {
          cVec.set(term, (cnt / Math.max(ct.length, 1)) * (idf.get(term) ?? 1));
        }
        return {
          chunkLabel: c.label,
          text: c.text,
          score: cosineSparse(qTfIdf, cVec),
        };
      })
      .sort((a, b) => b.score - a.score)
      .slice(0, 2);

    matches.push({
      asset,
      overallScore,
      semanticScore,
      bm25Score,
      trlAlignmentScore: trlScore,
      sectorBonus,
      matchedTerms,
      evidenceChunks,
      collaborationMode: recommendCollaborationMode(asset, need.targetTrl),
      trlGap: asset.trl - need.targetTrl,
    });
  }

  matches.sort((a, b) => b.overallScore - a.overallScore);
  const topMatches = matches.slice(0, topK);

  if (topMatches.length === 0) {
    return {
      need,
      matches: [],
      executiveSummary: `No university patents or research assets matched "${need.problemStatement}" at TRL >= ${minTrl}.`,
      recommendedPathway: "Broaden keywords, lower minimum TRL, or issue a custom Call for Proposals via the University TTO.",
      nextSteps: [
        "Try adding process or material synonyms (e.g., membrane, catalyst, hydrometallurgy).",
        "Lower the minimum TRL slider to discover early-stage lab breakthroughs.",
      ],
    };
  }

  const top = topMatches[0];
  const avgTrl = topMatches.reduce((acc, m) => acc + m.asset.trl, 0) / topMatches.length;

  return {
    need,
    matches: topMatches,
    executiveSummary: `Identified ${topMatches.length} grounded university asset(s) (avg TRL ${avgTrl.toFixed(1)}) for ${need.company}. Top match is [${top.asset.id}] "${top.asset.title}" from ${top.asset.university} (${(top.overallScore * 100).toFixed(1)}% match).`,
    recommendedPathway: `Primary pathway: ${top.collaborationMode} around [${top.asset.id}] (TRL ${top.asset.trl} vs target TRL ${need.targetTrl}).`,
    nextSteps: [
      `Initiate NDA and technical disclosure review with ${top.asset.university} (${top.asset.labOrFaculty}).`,
      `Validate cited lab benchmarks against ${need.company}'s industrial specs.`,
      `Structure a ${Math.min(need.timelineMonths, 6)}-month milestone plan for ${top.collaborationMode}.`,
    ],
  };
}
