import type { ComponentType, ErrorInfo, ReactNode } from "react";

export interface PanelBoundaryProps {
  children?: ReactNode;
  title?: string;
  label?: string;
  fallback?: ReactNode;
  onReset?: () => void;
  onError?: (error: Error, info: ErrorInfo) => void;
  [key: string]: unknown;
}

export interface ArchBlock {
  id: string;
  name?: string;
  label?: string;
  kind?: string;
  does?: string;
  x?: number;
  y?: number;
  [key: string]: unknown;
}

export interface ArchFlow {
  from: string;
  to: string;
  label?: string;
  what?: string;
  [key: string]: unknown;
}

export interface TrustZone {
  id?: string;
  label?: string;
  name?: string;
  [key: string]: unknown;
}

export type ConsentGrant = Record<string, unknown>;
export type FalsifierGaugeRow = Record<string, unknown>;
export type GraphEdge = Record<string, unknown>;
export type GraphNode = Record<string, unknown>;
export type MatrixFinding = Record<string, unknown>;
export type TaskItem = Record<string, unknown>;
export type TaskStep = Record<string, unknown>;
export type ToolCall = Record<string, unknown>;

export const PanelBoundary: ComponentType<PanelBoundaryProps>;
export const StateBanner: ComponentType<Record<string, unknown>>;
export const EvSealedBoard: ComponentType<Record<string, unknown>>;
export const XrLimitBoard: ComponentType<Record<string, unknown>>;
export const CnBeforeAfterBoard: ComponentType<Record<string, unknown>>;
export const Badge: ComponentType<Record<string, unknown>>;
export const BoundaryNote: ComponentType<Record<string, unknown>>;
export const OpeningBand: ComponentType<Record<string, unknown>>;
export const StatusTag: ComponentType<Record<string, unknown>>;
export const ArchitectureDiagram: ComponentType<Record<string, unknown>>;
export const DoesNotShowSlide: ComponentType<Record<string, unknown>>;
export const ExportChecklist: ComponentType<{
  onExport?: (format: string, openChecks: number) => void;
  [key: string]: unknown;
}>;
export const TitleSlide: ComponentType<Record<string, unknown>>;
export const ConsentLedgerTable: ComponentType<Record<string, unknown>>;
export const GuardrailMessage: ComponentType<Record<string, unknown>>;
export const ConnectionGraph: ComponentType<Record<string, unknown>>;
export const EvidenceKindMatrix: ComponentType<Record<string, unknown>>;
export const FalsifierGauge: ComponentType<Record<string, unknown>>;
export const TaskProgress: ComponentType<Record<string, unknown>>;
export const Storyboard: ComponentType<Record<string, unknown>>;
