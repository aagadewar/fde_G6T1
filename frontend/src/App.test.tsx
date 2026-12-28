import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { api } from './api/client'
import App from './App'
import { sampleBreak, sampleRun } from './test/fixtures'

describe('App', () => {
  it('loads breaks and starts a run on click', async () => {
    vi.spyOn(api, 'listBreaks').mockResolvedValue([sampleBreak])
    const startRun = vi.spyOn(api, 'startRun').mockResolvedValue(sampleRun)

    render(<App />)
    await userEvent.click(await screen.findByRole('button', { name: /B-0001/ }))

    expect(startRun).toHaveBeenCalledWith('B-0001')
    expect(await screen.findByText('awaiting_approval')).toBeInTheDocument()
  })

  it('shows API errors', async () => {
    vi.spyOn(api, 'listBreaks').mockRejectedValue(new Error('backend down'))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('backend down')
  })
})
