import type { Run, TradeBreak } from '../api/types'

export const sampleBreak: TradeBreak = {
  break_id: 'B-0001',
  trade_id: 'T-1001',
  description: 'Counterparty SSI does not match.',
  source: 'break_file',
  counterparty_message: null,
}

export const sampleRun: Run = {
  run_id: 'run-1',
  status: 'awaiting_approval',
  trade_break: sampleBreak,
  triage: {
    break_type: 'ssi_mismatch',
    severity: 'medium',
    missing_fields: [],
    next_step: 'lookup reference data',
    confidence: 0.8,
  },
  proposal: {
    summary: 'ssi_mismatch on T-1001',
    draft_message: 'Dear CP-ALPHA operations',
    batch_instruction: null,
    citations: [],
  },
  citations: [{ document: 'SOP-01 SSI Mismatch', section: '3.1', snippet: '' }],
  audit: ['intake: B-0001 from break_file'],
}
