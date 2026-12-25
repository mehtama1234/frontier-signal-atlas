export interface StageSubsection {
  id: string;
  heading: string;
  body: string;
}

export interface StageSection {
  id: string;
  heading: string;
  body: string;
  subsections: StageSubsection[];
  hasHorizon: boolean;
  hasCommercial: boolean;
}

export interface StageSlide {
  index: number;
  title: string;
  subtitle?: string;
  bullets: string[];
  table?: string[][];
  visualCue: string;
  visualPlateId?: string;
  speakerNotes: string;
}

export interface StageEdition {
  slug: string;
  kind: "keynote" | "whitepaper";
  title: string;
  subtitle: string;
  topicNumber: string | null;
  primaryLimit: string;
  visualPlateId?: string;
  sectionPlates?: string[];
  reviewStatus: string;
  claimsAllowed: boolean;
  sections: StageSection[];
  slides: StageSlide[];
  evidencePins: string[];
  sourceFile: string;
  wordCount: number;
  htmlUrl: string;
  pptxUrl: string | null;
  pdfUrl: string | null;
}

export interface StageEditionsPayload {
  schemaVersion: string;
  sourceDir: string;
  sourceDigest: string;
  counts: {
    total: number;
    keynotes: number;
    whitepapers: number;
    pdfs: number;
  };
  visualPlates?: Record<string, string>;
  editions: StageEdition[];
}

export type StageEditionsBundle = StageEditionsPayload;
