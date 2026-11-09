import type { Macros } from "@/shared/types";

export type ScanVerdict =
  | "ok"
  | "caution"
  | "no"
  | "needs_complement"
  | "unknown";
export type ScanRiskLevel =
  | "safe"
  | "trace_risk"
  | "contains"
  | "needs_complement"
  | "unknown";

/** Why an image couldn't be read (backend enum). null = legible / service error. */
export type UnreadableReason =
  | "blurry"
  | "low_resolution"
  | "poor_lighting"
  | "glare"
  | "cropped_text"
  | "no_ingredients_list";

/**
 * Estimated macros for the scanned product. Keys mirror the backend serializer;
 * every field is optional/nullable and rendered defensively (confirm exact key
 * names with backend if a value doesn't show).
 */
export interface ScanMacros {
  calories?: number | null;
  protein_g?: number | null;
  carbs_g?: number | null;
  fat_g?: number | null;
  fiber_g?: number | null;
}

export interface ScanEntry {
  id: number | string;
  verdict: ScanVerdict;
  risk_level: ScanRiskLevel;
  analysis_text: string;
  triggered_conditions: string[];
  product_name?: string | null;
  brand?: string | null;
  unreadable_reason?: UnreadableReason | null;
  cross_contamination_warning?: boolean;
  hidden_ingredients?: string[];
  suggested_complements?: string[];
  macros?: ScanMacros | null;
  tokens_used?: number;
  scanned_at?: string;
  created_at?: string;
  image_url?: string | null;
  thumbnail_url?: string | null;
}

/**
 * Domain-level (camelCase) shape of a scan, resolved from `ScanEntry` by
 * `mapScanEntry` in mappers/scannerMapper.ts. Consumed by ScannerPage,
 * ScanHistoryPage, ScanDetailPage and their hooks — never build this by
 * hand outside the mapper.
 */
export interface ScanResultDomain {
  id: number | string;
  verdict: ScanVerdict;
  riskLevel: ScanRiskLevel;
  analysisText: string;
  triggeredConditions: string[];
  productName?: string | null;
  brand?: string | null;
  unreadableReason?: UnreadableReason | null;
  crossContaminationWarning?: boolean;
  hiddenIngredients?: string[];
  suggestedComplements?: string[];
  /** Resolved from ScanMacros; only set when calories/protein/carbs/fat are all present. */
  macros?: Macros;
  tokensUsed?: number;
  scannedAt?: string;
  createdAt?: string;
  imageUrl?: string | null;
  thumbnailUrl?: string | null;
}

export interface AnalyzeRequest {
  image_base64: string;
  media_type?: "image/jpeg" | "image/png" | "image/webp";
  idempotency_key?: string | null;
}

export interface AnalyzeResponse {
  data: ScanEntry;
  message?: string;
}

/** Paginated history (GET /scanner/history/, DRF). */
export interface ScanHistoryResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: ScanEntry[];
}
