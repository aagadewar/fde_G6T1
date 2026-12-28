import type { Decision, Run, TradeBreak } from './types'

const BASE = import.meta.env.VITE_API_BASE ?? '/api'

export class ApiError extends Error {
  readonly status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new ApiError(res.status, body.detail ?? res.statusText)
  }
  return res.json() as Promise<T>
}

export const api = {
  health: () => request<{ status: string; version: string; env: string }>('/health'),
  listBreaks: () => request<TradeBreak[]>('/breaks'),
  startRun: (breakId: string) =>
    request<Run>(`/breaks/${encodeURIComponent(breakId)}/runs`, { method: 'POST' }),
  getRun: (runId: string) => request<Run>(`/runs/${encodeURIComponent(runId)}`),
  decide: (runId: string, decision: Decision) =>
    request<Run>(`/runs/${encodeURIComponent(runId)}/decision`, {
      method: 'POST',
      body: JSON.stringify(decision),
    }),
}
