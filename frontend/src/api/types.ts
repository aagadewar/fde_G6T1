// Mirrors backend/src/sdc/api/schemas.py and sdc/domain/models.py.
// Keep in sync (or generate from http://localhost:8000/openapi.json later).

export type BreakType =
  | 'ssi_mismatch'
  | 'missing_allocation'
  | 'price_quantity_mismatch'
  | 'unmatched_confirmation'
  | 'corporate_action'
  | 'insufficient_securities'
  | 'unknown'

export interface TradeBreak {
  break_id: string
  trade_id: string
  description: string
  source: string
  counterparty_message: string | null
}

export interface TriageResult {
  break_type: BreakType
  severity: 'low' | 'medium' | 'high' | 'critical'
  missing_fields: string[]
  next_step: string
  confidence: number
}

export interface Citation {
  document: string
  section: string
  snippet: string
}

export interface ProposedResolution {
  summary: string
  draft_message: string | null
  batch_instruction: Record<string, unknown> | null
  citations: Citation[]
}

export type RunStatus =
  | 'in_progress'
  | 'awaiting_approval'
  | 'approved'
  | 'rejected'
  | 'escalated'
  | 'failed'

export interface Run {
  run_id: string
  status: RunStatus
  trade_break: TradeBreak
  triage: TriageResult | null
  proposal: ProposedResolution | null
  citations: Citation[]
  audit: string[]
}

export interface Decision {
  action: 'approve' | 'edit' | 'reject'
  reviewer: string
  edited_message?: string
  comment?: string
}
