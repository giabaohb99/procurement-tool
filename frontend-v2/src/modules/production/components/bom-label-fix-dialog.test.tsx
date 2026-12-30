import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomLabelFixDialog } from './bom-label-fix-dialog'

const state = vi.hoisted(() => ({ fix: vi.fn() }))
vi.mock('../hooks/use-bom-mutations', () => ({ useBomMutations: () => ({ fixLabels: { mutateAsync: state.fix, isPending: false } }) }))
vi.mock('./bom-component-picker', () => ({
  BomComponentPicker: ({ currentLabel, onPick }: { currentLabel: string; onPick: (p: unknown) => void }) => (
    <button type="button" onClick={() => onPick({ id: 30, code: 'N30', name: 'Nhãn khác' })}>{currentLabel || 'trống'}</button>
  ),
}))

const current = { line_id: 5, line_no: 3, component_id: 12, code: 'N2', name: 'Nhãn Beta' }
const bom = { id: 9, code: 'BDM_X_02' }

describe('BomLabelFixDialog', () => {
  beforeEach(() => { state.fix.mockReset().mockResolvedValue({}) })

  it('saves the prefilled code with one click and closes', async () => {
    const onClose = vi.fn()
    render(<BomLabelFixDialog bom={bom} rows={[{ lineId: 5, current, componentId: 11, label: 'N1 · Nhãn Alpha' }]} onClose={onClose} />)
    expect(screen.getByText(/N2 · Nhãn Beta/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(state.fix).toHaveBeenCalledWith({ id: 9, items: [{ line_id: 5, component_id: 11 }] })
  })

  it('requires a code, then sends the one the user picked', async () => {
    render(<BomLabelFixDialog bom={bom} rows={[{ lineId: null, current: null, componentId: null, label: '' }]} onClose={vi.fn()} />)
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'trống' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.fix).toHaveBeenCalledWith({ id: 9, items: [{ line_id: null, component_id: 30 }] }))
  })

  it('stays open when the server refuses', async () => {
    state.fix.mockRejectedValue(new Error('x'))
    const onClose = vi.fn()
    render(<BomLabelFixDialog bom={bom} rows={[{ lineId: 5, current, componentId: 11, label: 'N1' }]} onClose={onClose} />)
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.fix).toHaveBeenCalled())
    expect(onClose).not.toHaveBeenCalled()
  })
})
