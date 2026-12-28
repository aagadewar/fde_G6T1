import { useState } from 'react'
import type { Decision, Run } from '../api/types'

interface Props {
  run: Run
  onDecide: (d: Decision) => void
  busy?: boolean
}

export function RunPanel({ run, onDecide, busy = false }: Props) {
  const [reviewer, setReviewer] = useState('')
  const [draft, setDraft] = useState(run.proposal?.draft_message ?? '')
  const awaiting = run.status === 'awaiting_approval'
  const original = run.proposal?.draft_message ?? ''
  const canDecide = awaiting && reviewer.trim() !== '' && !busy

  return (
    <section aria-label="Copilot run" className="run-panel">
      <h2>
        {run.trade_break.break_id} <span className={`status ${run.status}`}>{run.status}</span>
      </h2>

      {run.triage && (
        <p>
          Type: <strong>{run.triage.break_type}</strong> · severity {run.triage.severity} ·
          confidence {Math.round(run.triage.confidence * 100)}%
        </p>
      )}

      {run.proposal && <p>{run.proposal.summary}</p>}

      {run.citations.length > 0 && (
        <>
          <h3>Sources</h3>
          <ul aria-label="Citations">
            {run.citations.map((c) => (
              <li key={`${c.document}-${c.section}`}>
                {c.document} §{c.section}
              </li>
            ))}
          </ul>
        </>
      )}

      {awaiting && (
        <>
          <label>
            Draft message to counterparty
            <textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={8} />
          </label>
          <label>
            Reviewer
            <input value={reviewer} onChange={(e) => setReviewer(e.target.value)} />
          </label>
          <div className="actions">
            <button
              type="button"
              disabled={!canDecide}
              onClick={() =>
                draft !== original
                  ? onDecide({ action: 'edit', reviewer, edited_message: draft })
                  : onDecide({ action: 'approve', reviewer })
              }
            >
              {draft !== original ? 'Approve with edits' : 'Approve'}
            </button>
            <button
              type="button"
              disabled={!canDecide}
              onClick={() => onDecide({ action: 'reject', reviewer })}
            >
              Reject
            </button>
          </div>
        </>
      )}

      <details>
        <summary>Audit trail</summary>
        <ol>
          {run.audit.map((line, i) => (
            <li key={i}>{line}</li>
          ))}
        </ol>
      </details>
    </section>
  )
}
