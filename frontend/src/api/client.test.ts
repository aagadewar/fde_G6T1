import { describe, expect, it, vi } from 'vitest'
import { ApiError, api } from './client'

describe('api client', () => {
  it('posts decisions as JSON', async () => {
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValue(new Response(JSON.stringify({ run_id: 'r' }), { status: 200 }))
    await api.decide('r', { action: 'approve', reviewer: 'a' })
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/runs/r/decision')
    expect(init?.method).toBe('POST')
    expect(JSON.parse(init?.body as string)).toEqual({ action: 'approve', reviewer: 'a' })
  })

  it('raises ApiError with the backend detail', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ detail: 'run is not awaiting approval' }), { status: 409 }),
    )
    await expect(api.getRun('r')).rejects.toEqual(new ApiError(409, 'run is not awaiting approval'))
  })
})
