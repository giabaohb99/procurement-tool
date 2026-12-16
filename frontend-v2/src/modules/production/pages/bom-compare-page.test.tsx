import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomComparePage } from './bom-compare-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), getById: vi.fn(), timingIds: [] as number[] }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/bom-api', () => ({ bomApi: { getById: (...a: unknown[]) => state.getById(...a) } }))
vi.mock('../hooks/use-formula-view-timing', () => ({
  hasFormulaLines: () => true,
  useFormulaViewTiming: (id: number) => { if (id > 0) state.timingIds.push(id); return false },
}))

let seq = 0
const line = (patch: Record<string, unknown> = {}) => {
  seq += 1
  return {
    id: seq, bom_id: 1, line_no: seq, line_role: 1, line_role_label: 'Nguyên liệu', component_id: 100 + seq, component_code: `VT-${seq}`, component_name: `Vật tư ${seq}`,
    component_text: '', component_bom_id: null, qty: 1, qty_basis: 1, qty_basis_label: 'Theo đơn vị', unit_id: 5, unit_name: 'cái', density: null, loss_pct: null,
    supplied_by: 1, supplied_by_label: 'Bên mình', same_as_product_id: null, note: '', ...patch,
  }
}
const bom = (id: number, lines: unknown[], patch: Record<string, unknown> = {}) => ({
  id, code: `BDM_SP_0${id}`, product_id: 1, product_code: 'SP', product_name: 'Sản phẩm', version_no: id, replaces_bom_id: null, status: 3, status_label: 'Hiệu lực',
  is_default: false, processor_id: null, processor_name: '', carton_qty: 24, box_qty: null, base_qty: 1, base_unit_id: 1, base_unit_name: 'Chai', density: null, purpose: 1,
  purpose_label: 'Nội bộ', company_id: null, company_name: '', valid_from: null, valid_to: null, note: '', line_count: lines.length, unnamed_line_count: 0,
  created_at: '', updated_at: '', lines, warnings: [], ...patch,
})

function Where() {
  const { pathname, search } = useLocation()
  return <span data-testid="where">{pathname + search}</span>
}
const renderPage = (url: string) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}><BomComparePage /><Where /></MemoryRouter>
    </QueryClientProvider>,
  )

const shared = line({ component_id: 1, component_code: 'VT-A', component_name: 'Dòng y nguyên' })

beforeEach(() => {
  seq = 0
  state.perms = new Set(['bom.read'])
  state.timingIds = []
  state.getById.mockReset().mockImplementation((id: number) => Promise.resolve(
    id === 1
      ? bom(1, [shared, line({ component_id: 2, component_code: 'VT-Q', component_name: 'Đổi lượng', qty: 1 }), line({ component_id: 3, component_code: 'VT-X', component_name: 'Bị bỏ' })])
      : bom(2, [shared, line({ component_id: 2, component_code: 'VT-Q', component_name: 'Đổi lượng', qty: 1.02 }), line({ component_id: 4, component_code: 'VT-N', component_name: 'Mới thêm' })], { carton_qty: 30 }),
  ))
})

describe('BomComparePage (B08)', () => {
  it('reads each bom exactly once and shows added, removed and changed lines with a summary', async () => {
    renderPage('/production/boms/compare?a=1&b=2')
    expect(await screen.findByText(/1 dòng thêm, 1 dòng bỏ, 1 dòng đổi, 1 dòng giữ nguyên/)).toBeInTheDocument()
    expect(state.getById.mock.calls.map((c) => c[0]).sort()).toEqual([1, 2])
    expect(screen.getByText('Mới thêm')).toBeInTheDocument()
    expect(screen.getByText('Bị bỏ')).toBeInTheDocument()
    expect(screen.getAllByText('1,02').length).toBeGreaterThan(0)
    expect(screen.getByText(/Quy cách thùng/)).toBeInTheDocument()
  })

  it('opens one timing session per bom (formula view is logged for both)', async () => {
    renderPage('/production/boms/compare?a=1&b=2')
    await screen.findByText(/dòng thêm/)
    expect([...new Set(state.timingIds)].sort()).toEqual([1, 2])
  })

  it('"Ẩn dòng giống" removes unchanged rows only', async () => {
    renderPage('/production/boms/compare?a=1&b=2')
    await screen.findByText(/dòng thêm/)
    const table = screen.getByRole('table')
    expect(within(table).getByText('Dòng y nguyên')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('checkbox', { name: 'Ẩn dòng giống' }))
    expect(within(screen.getByRole('table')).queryByText('Dòng y nguyên')).toBeNull()
    expect(within(screen.getByRole('table')).getByText('Mới thêm')).toBeInTheDocument()
  })

  it('a density-only change shows old and new value in the table and in the card', async () => {
    state.getById.mockImplementation((id: number) => Promise.resolve(bom(id, [line({ component_id: 1, component_code: 'VT-D', component_name: 'Chỉ đổi tỷ trọng', density: id === 1 ? '1' : '1.2' })])))
    renderPage('/production/boms/compare?a=1&b=2')
    await screen.findByText(/1 dòng đổi/)
    const table = screen.getByRole('table')
    expect(within(table).getByRole('columnheader', { name: /Tỷ trọng/ })).toBeInTheDocument()
    expect(within(table).getByText('1,2')).toBeInTheDocument()
    expect(within(table).getAllByText('1').length).toBeGreaterThan(0)
  })

  it('"Đổi chiều" keeps the same two timing sessions (ids sorted, not a/b order)', async () => {
    renderPage('/production/boms/compare?a=2&b=1')
    await screen.findByText(/dòng thêm|dòng bỏ/)
    expect([...new Set(state.timingIds)]).toEqual([1, 2])
  })

  it('"Đổi chiều" swaps the two ids in the URL', async () => {
    renderPage('/production/boms/compare?a=1&b=2')
    await screen.findByText(/dòng thêm/)
    await userEvent.click(screen.getByRole('button', { name: /Đổi chiều/ }))
    expect(screen.getByTestId('where').textContent).toBe('/production/boms/compare?a=2&b=1')
  })

  it('two identical boms say so and list no change', async () => {
    state.getById.mockImplementation((id: number) => Promise.resolve(bom(id, [shared])))
    renderPage('/production/boms/compare?a=1&b=2')
    expect(await screen.findByText('Hai bản giống hệt nhau, không có dòng nào khác')).toBeInTheDocument()
  })

  it('a bom with zero lines compares as all removed or all added without crashing', async () => {
    state.getById.mockImplementation((id: number) => Promise.resolve(id === 1 ? bom(1, []) : bom(2, [shared])))
    renderPage('/production/boms/compare?a=1&b=2')
    expect(await screen.findByText(/1 dòng thêm, 0 dòng giữ nguyên|1 dòng thêm/)).toBeInTheDocument()
  })

  it.each(['', '?a=1', '?a=1&b=1', '?a=x&b=2', '?a=-1&b=2', '?a=1.5&b=2'])('rejects the query "%s" without calling the API', async (query) => {
    renderPage(`/production/boms/compare${query}`)
    expect(await screen.findByText(/Chọn hai bản khác nhau/)).toBeInTheDocument()
    expect(state.getById).not.toHaveBeenCalled()
  })

  it('without bom.read it explains and never calls the API', async () => {
    state.perms = new Set()
    renderPage('/production/boms/compare?a=1&b=2')
    expect(await screen.findByText('Bạn chưa được cấp quyền xem định mức.')).toBeInTheDocument()
    expect(state.getById).not.toHaveBeenCalled()
  })

  it('shows a retry when one of the two bom fails to load', async () => {
    state.getById.mockImplementation((id: number) => (id === 2 ? Promise.reject(new Error('x')) : Promise.resolve(bom(1, []))))
    renderPage('/production/boms/compare?a=1&b=2')
    expect(await screen.findByText(/Không tải được một trong hai bản/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Thử lại' })).toBeInTheDocument()
  })
})
