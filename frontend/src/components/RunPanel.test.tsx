import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { sampleRun } from '../test/fixtures'
import { RunPanel } from './RunPanel'

describe('RunPanel', () => {
  it('shows triage and citations', () => {
    render(<RunPanel run={sampleRun} onDecide={vi.fn()} />)
    expect(screen.getByText('ssi_mismatch')).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'Citations' })).toHaveTextContent('SOP-01')
  })

  it('requires a reviewer before approving (four-eyes)', async () => {
    const onDecide = vi.fn()
    render(<RunPanel run={sampleRun} onDecide={onDecide} />)
    const approve = screen.getByRole('button', { name: 'Approve' })
    expect(approve).toBeDisabled()

    await userEvent.type(screen.getByLabelText('Reviewer'), 'analyst.a')
    await userEvent.click(approve)
    expect(onDecide).toHaveBeenCalledWith({ action: 'approve', reviewer: 'analyst.a' })
  })

  it('sends an edit decision when the draft changes', async () => {
    const onDecide = vi.fn()
    render(<RunPanel run={sampleRun} onDecide={onDecide} />)
    await userEvent.type(screen.getByLabelText('Reviewer'), 'a')
    await userEvent.type(screen.getByLabelText(/Draft message/), ' please')
    await userEvent.click(screen.getByRole('button', { name: 'Approve with edits' }))
    expect(onDecide).toHaveBeenCalledWith(
      expect.objectContaining({ action: 'edit', edited_message: 'Dear CP-ALPHA operations please' }),
    )
  })

  it('hides decision controls once decided', () => {
    render(<RunPanel run={{ ...sampleRun, status: 'approved' }} onDecide={vi.fn()} />)
    expect(screen.queryByRole('button', { name: 'Approve' })).not.toBeInTheDocument()
  })
})
