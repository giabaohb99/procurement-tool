import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomMetaDialog } from './bom-meta-dialog'

const state = vi.hoisted(() => ({ update: vi.fn(), error: vi.fn() }))
vi.mock('../api/bom-api', () => ({ bomApi: { updateHeader: (...a: unknown[]) => state.update(...a) } }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m) } }))

const bom = (status: number): BomDetail => ({ id: 4, code: 'BDM_X_01', status, note: 'cũ', valid_to: null }) as BomDetail
const renderDialog = (b: BomDetail, onOpenChange = vi.fn()) => {
  render(<QueryClientProvider client={new QueryClient()}><BomMetaDialog bom={b} open onOpenChange={onOpenChange} /></QueryClientProvider>)
  return onOpenChange
}

beforeEach(() => {
  state.update.mockReset()
  state.error.mockReset()
})

describe('BomMetaDialog (active / retired bom: note and valid-to only)', () => {
  it('sends only the changed field (trimmed note) and closes', async () => {
    state.update.mockResolvedValue({ id: 4 })
    const close = renderDialog(bom(3))
    fireEvent.change(screen.getByLabelText('Ghi chú'), { target: { value: ' mới  ' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.update).toHaveBeenCalledWith(4, { note: 'mới' }))
    expect(close).toHaveBeenCalledWith(false)
  })

  it('a retired bom has no valid-to field; nothing changed means no request', async () => {
    const close = renderDialog(bom(4))
    expect(screen.queryByText('Hiệu lực đến')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(close).toHaveBeenCalledWith(false))
    expect(state.update).not.toHaveBeenCalled()
  })

  it('shows the server sentence verbatim and stays open when refused', async () => {
    state.update.mockRejectedValue({ response: { status: 400, data: { message: 'Bản đã hết hiệu lực chỉ sửa ghi chú', error: { message: 'Bản đã hết hiệu lực chỉ sửa ghi chú' } } } })
    const close = renderDialog(bom(3))
    fireEvent.change(screen.getByLabelText('Ghi chú'), { target: { value: 'x' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Bản đã hết hiệu lực chỉ sửa ghi chú'))
    expect(close).not.toHaveBeenCalled()
  })
})
