import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomPrintPage } from './bom-print-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), print: vi.fn(), productGet: vi.fn(), open: vi.fn(), end: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/bom-api', () => ({ bomApi: { print: (...a: unknown[]) => state.print(...a) } }))
vi.mock('../api/formula-view-session-api', () => ({
  formulaViewSessionApi: {
    open: (...a: unknown[]) => state.open(...a),
    beat: vi.fn().mockResolvedValue({ kind: 'ok', accepted: true, beatCount: 1, closed: false }),
    end: (...a: unknown[]) => state.end(...a),
  },
}))
vi.mock('@/core/api', async (orig) => ({ ...(await orig<object>()), apiGet: (...a: unknown[]) => state.productGet(...a) }))

const head = {
  id: 7, code: 'BDM_SP_01', product_id: 3, product_code: 'SP', product_name: 'Sản phẩm', version_no: 2, replaces_bom_id: null, status: 3, status_label: 'Hiệu lực',
  is_default: true, processor_id: 51, processor_name: '', carton_qty: 24, box_qty: 6, base_qty: 1, base_unit_id: 1, base_unit_name: 'Chai', density: null, purpose: 1,
  purpose_label: 'Nội bộ', company_id: null, company_name: '', valid_from: null, valid_to: null, note: '', line_count: 1, unnamed_line_count: 0, created_at: '', updated_at: '',
}
const line = { id: 1, bom_id: 7, line_no: 1, line_role: 1, line_role_label: 'Nguyên liệu', component_id: 9, component_code: 'VT-1', component_name: 'Vật tư một', component_text: '', component_bom_id: null, qty: 1.5, qty_basis: 1, qty_basis_label: '', unit_id: 1, unit_name: 'kg', density: null, loss_pct: 2, supplied_by: 1, supplied_by_label: 'Bên mình', same_as_product_id: null, note: 'ghi chú dòng' }

const renderPage = (url: string) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}><Routes><Route path="/print/production/boms/:id" element={<BomPrintPage />} /></Routes></MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.perms = new Set(['bom.read', 'bom.print', 'product.read'])
  state.print.mockReset().mockResolvedValue({ mode: 'levels_1', qty: null, bom: head, lines: [line], warnings: [] })
  state.open.mockReset().mockResolvedValue({ session_id: 5, beat_seconds: 30, idle_seconds: 120 })
  state.end.mockReset().mockResolvedValue({ kind: 'ok', accepted: true, beatCount: 1, closed: true })
  state.productGet.mockReset().mockResolvedValue({ id: 3, legal_name: 'Tên pháp lý ABC' })
})

describe('BomPrintPage (B04)', () => {
  it('defaults to one level, sends no qty and has no price column', async () => {
    renderPage('/print/production/boms/7')
    expect(await screen.findByText('VT-1')).toBeInTheDocument()
    expect(state.print).toHaveBeenCalledTimes(1)
    expect(state.print).toHaveBeenCalledWith(7, { levels: '1', qty: '1' })
    expect(screen.queryByRole('columnheader', { name: /giá|đơn giá|thành tiền/i })).toBeNull()
    expect(screen.getByRole('columnheader', { name: 'Hao hụt %' })).toBeInTheDocument()
    expect(await screen.findByText('Tên pháp lý ABC')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công số 51')).toBeInTheDocument()
  })

  it('"all levels" sends the normalized qty and prints the level column', async () => {
    state.print.mockResolvedValue({
      mode: 'all', qty: 12.5, bom: head, warnings: [{ code: 'component_no_stock_unit', message: 'Thành phần chưa có đơn vị tồn', product_code: 'VT-1' }],
      lines: [{ level: 1, parent_product_code: 'SP', component_code: 'VT-1', component_name: 'Vật tư một', component_text: '', line_roles: [1], qty: 18.75, unit_name: 'kg', supplied_by: 1, effective_supplied_by: 1, child_bom_id: null, is_stock_item: true, warnings: [] }],
    })
    renderPage('/print/production/boms/7?levels=all&qty=12,5')
    expect(await screen.findByRole('columnheader', { name: 'Tầng' })).toBeInTheDocument()
    expect(state.print).toHaveBeenCalledWith(7, { levels: 'all', qty: '12.5' })
    expect(screen.getByText('18,75')).toBeInTheDocument()
    expect(screen.getByText('Vật tư một')).toBeInTheDocument()
    expect(screen.getByText('VT-1: Thành phần chưa có đơn vị tồn')).toBeInTheDocument()
  })

  it('a hostile qty falls back to 1 and a hostile id never calls the API', async () => {
    renderPage('/print/production/boms/7?levels=all&qty=-5')
    await screen.findByText('VT-1')
    expect(state.print).toHaveBeenCalledWith(7, { levels: 'all', qty: '1' })
    state.print.mockClear()
    renderPage('/print/production/boms/abc')
    expect(await screen.findByText('Không mở được bản in')).toBeInTheDocument()
    expect(state.print).not.toHaveBeenCalled()
  })

  it('hides the legal-name row (but still prints) when the product lookup is refused', async () => {
    state.productGet.mockRejectedValue(new Error('403'))
    renderPage('/print/production/boms/7')
    expect(await screen.findByText('VT-1')).toBeInTheDocument()
    await vi.waitFor(() => expect(state.productGet).toHaveBeenCalled())
    expect(screen.queryByText('Tên pháp lý:')).toBeNull()
  })

  it('does not even look up the product without product.read', async () => {
    state.perms = new Set(['bom.read', 'bom.print'])
    renderPage('/print/production/boms/7')
    await screen.findByText('VT-1')
    expect(state.productGet).not.toHaveBeenCalled()
  })

  it('drops the note column when no line has a note', async () => {
    state.print.mockResolvedValue({ mode: 'levels_1', qty: null, bom: head, lines: [{ ...line, note: '' }], warnings: [] })
    renderPage('/print/production/boms/7')
    await screen.findByText('VT-1')
    expect(screen.queryByRole('columnheader', { name: 'Ghi chú' })).toBeNull()
  })

  it('leaves out the loss column when loss=0 and shows the custom title', async () => {
    renderPage('/print/production/boms/7?loss=0&title=Phi%E1%BA%BFu%20ri%C3%AAng')
    await screen.findByText('VT-1')
    expect(screen.queryByRole('columnheader', { name: 'Hao hụt %' })).toBeNull()
    expect(screen.getByRole('heading', { name: 'Phiếu riêng' })).toBeInTheDocument()
  })

  it('shows the error state when the server refuses (no bom.print or missing bom)', async () => {
    state.print.mockRejectedValue(new Error('403'))
    renderPage('/print/production/boms/7')
    expect(await screen.findByText('Không mở được bản in')).toBeInTheDocument()
  })

  it('an empty bom prints a placeholder row instead of crashing', async () => {
    state.print.mockResolvedValue({ mode: 'levels_1', qty: null, bom: head, lines: [], warnings: [] })
    renderPage('/print/production/boms/7')
    expect(await screen.findByText('Bản này chưa có dòng nào.')).toBeInTheDocument()
  })

  it('opens one timing session for a printed formula and ends it when the page closes (no banner on paper)', async () => {
    state.print.mockResolvedValue({ mode: 'levels_1', qty: null, bom: head, lines: [{ ...line, line_role: 9 }], warnings: [] })
    const view = renderPage('/print/production/boms/7')
    await screen.findByText('VT-1')
    await waitFor(() => expect(state.open).toHaveBeenCalledTimes(1))
    expect(state.open).toHaveBeenCalledWith(7)
    expect(screen.queryByText(/thời lượng|đo/i)).toBeNull()
    view.unmount()
    await waitFor(() => expect(state.end).toHaveBeenCalledTimes(1))
    expect(state.open).toHaveBeenCalledTimes(1)
  })

  it('opens a session for the all-levels print when an exploded line carries a formula role', async () => {
    state.print.mockResolvedValue({
      mode: 'all', qty: 1, bom: head, warnings: [],
      lines: [{ level: 1, parent_product_code: 'SP', component_code: 'VT-1', component_name: 'Vật tư một', component_text: '', line_roles: [10], qty: 1, unit_name: 'kg', supplied_by: 1, effective_supplied_by: 1, child_bom_id: null, is_stock_item: true, warnings: [] }],
    })
    renderPage('/print/production/boms/7?levels=all')
    await screen.findByText('VT-1')
    await waitFor(() => expect(state.open).toHaveBeenCalledTimes(1))
  })

  it('opens no session for a print without formula lines or without bom.read', async () => {
    renderPage('/print/production/boms/7')
    await screen.findByText('VT-1')
    expect(state.open).not.toHaveBeenCalled()
  })

  it('opens no session without bom.read', async () => {
    state.perms = new Set(['bom.print'])
    state.print.mockResolvedValue({ mode: 'levels_1', qty: null, bom: head, lines: [{ ...line, line_role: 9 }], warnings: [] })
    renderPage('/print/production/boms/7')
    await screen.findByText('VT-1')
    expect(state.open).not.toHaveBeenCalled()
  })
})
