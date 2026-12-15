import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomEditActions } from './bom-edit-actions'

const state = vi.hoisted(() => ({ perms: new Set<string>(), revise: vi.fn(), remove: vi.fn(), confirm: vi.fn(), navigate: vi.fn(), toast: vi.fn(), error: vi.fn() }))
vi.mock('react-router-dom', async (orig) => ({ ...(await orig<Record<string, unknown>>()), useNavigate: () => state.navigate }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { success: (m: string) => state.toast(m), error: (m: string) => state.error(m) } }))
vi.mock('../api/bom-api', () => ({ bomApi: { revise: (...a: unknown[]) => state.revise(...a), remove: (...a: unknown[]) => state.remove(...a) } }))

const bom = (status: number): BomDetail => ({ id: 3, code: 'BDM_X_02', product_id: 7, status, updated_by_name: 'Người A', updated_at: '2026-12-15 03:00:00' }) as BomDetail

const renderActions = (b: BomDetail, mode: 'tab' | 'page' = 'page', onEdit = vi.fn()) =>
  render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><BomEditActions bom={b} mode={mode} onEdit={onEdit} /></MemoryRouter></QueryClientProvider>)

beforeEach(() => {
  state.perms = new Set()
  Object.values(state).forEach((v) => typeof v === 'function' && 'mockReset' in v && v.mockReset())
})

describe('BomEditActions', () => {
  it('without permissions no button shows and no API is called', () => {
    state.perms = new Set(['bom.read'])
    renderActions(bom(1))
    expect(screen.queryByRole('button')).toBeNull()
    expect(state.revise).not.toHaveBeenCalled()
  })

  it('active bom: only "Lập bản sửa"; an existing replacement (200) is reported and opened in edit mode', async () => {
    state.perms = new Set(['bom.create', 'bom.write', 'bom.delete'])
    state.revise.mockResolvedValue({ bom: { id: 9, updated_by_name: 'Người B', updated_at: '2026-12-15 03:00:00' }, created: false, message: 'Đã có bản thay đang mở' })
    renderActions(bom(3))
    expect(screen.queryByRole('button', { name: /^Sửa$/ })).toBeNull()
    expect(screen.queryByRole('button', { name: /Xóa nháp/ })).toBeNull()
    for (let i = 0; i < 3; i++) fireEvent.click(screen.getByRole('button', { name: /Lập bản sửa/ }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/boms/9?edit=1'))
    expect(state.revise).toHaveBeenCalledTimes(1)
    expect(state.toast.mock.calls[0][0]).toContain('Đã có bản thay đang mở')
    expect(state.toast.mock.calls[0][0]).toContain('Người B')
  })

  it('draft: "Xóa nháp" asks first; cancelling deletes nothing; confirming returns to the product tab', async () => {
    state.perms = new Set(['bom.delete', 'bom.write'])
    state.confirm.mockResolvedValueOnce(false)
    renderActions(bom(1))
    fireEvent.click(screen.getByRole('button', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalled())
    expect(state.confirm.mock.calls[0][0].message).toContain('BDM_X_02')
    expect(state.remove).not.toHaveBeenCalled()
    state.confirm.mockResolvedValueOnce(true)
    state.remove.mockResolvedValue(null)
    fireEvent.click(screen.getByRole('button', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/products/7?tab=bom'))
  })

  it('a delete refused by the server (pinned by another bom) shows its sentence and stays', async () => {
    state.perms = new Set(['bom.delete'])
    state.confirm.mockResolvedValue(true)
    state.remove.mockRejectedValue({ response: { status: 400, data: { message: 'Bản đang bị bản khác ghim', error: { message: 'Bản đang bị bản khác ghim' } } } })
    renderActions(bom(1))
    fireEvent.click(screen.getByRole('button', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Bản đang bị bản khác ghim'))
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('in the product tab "Sửa" and "Mở trang bản" are links to the bom page', () => {
    state.perms = new Set(['bom.write', 'bom.read'])
    renderActions(bom(1), 'tab')
    expect(screen.getByRole('link', { name: /Sửa/ })).toHaveAttribute('href', '/production/boms/3?edit=1')
    expect(screen.getByRole('link', { name: /Mở trang bản/ })).toHaveAttribute('href', '/production/boms/3')
  })
})
