import type { TradeBreak } from '../api/types'

interface Props {
  breaks: TradeBreak[]
  selectedId?: string
  onSelect: (b: TradeBreak) => void
}

export function BreakList({ breaks, selectedId, onSelect }: Props) {
  if (breaks.length === 0) return <p>No open breaks.</p>
  return (
    <ul className="break-list" aria-label="Open breaks">
      {breaks.map((b) => (
        <li key={b.break_id}>
          <button
            type="button"
            aria-pressed={b.break_id === selectedId}
            onClick={() => onSelect(b)}
          >
            <strong>{b.break_id}</strong> · {b.trade_id}
            <span className="desc">{b.description}</span>
          </button>
        </li>
      ))}
    </ul>
  )
}
