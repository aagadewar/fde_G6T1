import { useEffect, useState } from 'react'
import { api } from './api/client'
import type { Decision, Run, TradeBreak } from './api/types'
import { BreakList } from './components/BreakList'
import { RunPanel } from './components/RunPanel'

export default function App() {
  const [breaks, setBreaks] = useState<TradeBreak[]>([])
  const [run, setRun] = useState<Run | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    api.listBreaks().then(setBreaks).catch((e: Error) => setError(e.message))
  }, [])

  async function withBusy(fn: () => Promise<Run>) {
    setBusy(true)
    setError(null)
    try {
      setRun(await fn())
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  const select = (b: TradeBreak) => withBusy(() => api.startRun(b.break_id))
  const decide = (d: Decision) => run && withBusy(() => api.decide(run.run_id, d))

  return (
    <main>
      <header>
        <h1>Settlement Desk Copilot</h1>
        <p className="subtitle">Northbridge Securities · ops console (pilot)</p>
      </header>
      {error && <p role="alert">{error}</p>}
      <div className="layout">
        <BreakList breaks={breaks} selectedId={run?.trade_break.break_id} onSelect={select} />
        {run ? (
          <RunPanel key={run.run_id} run={run} onDecide={decide} busy={busy} />
        ) : (
          <p>Select a break to triage.</p>
        )}
      </div>
    </main>
  )
}
