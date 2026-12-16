export type AssetType = "patent" | "research" | "prototype";

export interface ResearchAsset {
  id: string;
  title: string;
  assetType: AssetType;
  university: string;
  labOrFaculty: string;
  inventors: string[];
  trl: number;
  sectors: string[];
  keywords: string[];
  abstract: string;
  claimsOrFindings: string[];
  patentNumber?: string;
  year: number;
  licensingStatus: string;
}

export interface IndustryNeed {
  id: string;
  company: string;
  sector: string;
  problemStatement: string;
  targetTrl: number;
  requiredKeywords: string[];
  timelineMonths: number;
}

export interface EvidenceChunk {
  chunkLabel: string;
  text: string;
  score: number;
}

export interface MatchResult {
  asset: ResearchAsset;
  overallScore: number;
  semanticScore: number;
  bm25Score: number;
  trlAlignmentScore: number;
  sectorBonus: number;
  matchedTerms: string[];
  evidenceChunks: EvidenceChunk[];
  collaborationMode: string;
  trlGap: number;
}

export interface RagPartnershipBrief {
  need: IndustryNeed;
  matches: MatchResult[];
  executiveSummary: string;
  recommendedPathway: string;
  nextSteps: string[];
}
