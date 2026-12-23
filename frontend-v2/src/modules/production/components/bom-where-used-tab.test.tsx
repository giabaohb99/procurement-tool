import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomWhereUsedTab } from './bom-where-used-tab'

const state = vi.hoisted(() => ({ whereUsed: vi.fn() }))

vi.mock('../api/bom-api', () => ({ bomApi: { whereUsed: (...a: unknown[]) => state.whereUsed(...a) } }))
vi.mock('../hooks/use-legal-ref-options', () => ({ useLegalProcessorOptions: () => ({ options: [{ value: '7', label: 'Nơi gia công A' }], isError: false }) }))

const row = (lineId: number, patch: Record<string, unknown> = {}) => ({
  bom_id: 100 + lineId, bom_code: `BDM_BTP${lineId}_01`, product_id: 50 + lineId, product_code: `BTP${lineId}`, product_name: `Bán thành phẩm ${lineId}`,
  version_no: 1, status: 3, status_label: 'Hiệu lực', is_default: true, processor_id: null, processor_name: '', purpose: 1, line_id: lineId, line_no: 1,
  line_role: 1, line_role_label: 'Vật tư chính', qty: '1.500000', qty_basis: 1, unit_id: 2, unit_name: 'Kg', supplied_by: 1, ...patch,
})

function Where() {
  const { search } = useLocation()
  return <span data-testid="where">{search}</span>
}

const renderTab = (url = '/production/products/9?tab=where-used') =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <BomWhereUsedTab productId={9} productCode="VT-NAP-01" />
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )

const lastParams = () => state.whereUsed.mock.calls[state.whereUsed.mock.calls.length - 1][0]

beforeEach(() => {
  state.whereUsed.mockReset().mockResolvedValue({ total: 37, items: [row(1), row(2)] })
})

describe('BomWhereUsedTab (B06)', () => {
  it('asks for the viewed code, only active boms by default (no status param)', async () => {
    renderTab()
    expect(await screen.findByText('BDM_BTP1_01')).toBeInTheDocument()
    expect(lastParams()).toEqual({ component_id: 9, page: 1, page_size: 50 })
    expect(screen.getByText(/đang nằm trong/)).toHaveTextContent('37')
  })

  it('unticking "Chỉ bản đang hiệu lực" asks for every status', async () => {
    renderTab()
    await screen.findByText('BDM_BTP1_01')
    await userEvent.click(screen.getAllByRole('checkbox', { name: /Chỉ bản đang hiệu lực/ })[0])
    await waitFor(() => expect(lastParams().status).toEqual([1, 2, 3, 4]))
  })

  it('"Tra tiếp" queries the parent code and writes the trail to the URL', async () => {
    renderTab()
    await screen.findByText('BDM_BTP1_01')
    await userEvent.click(screen.getAllByRole('button', { name: /Tra tiếp/ })[0])
    await waitFor(() => expect(lastParams().component_id).toBe(51))
    expect(screen.getByTestId('where').textContent).toContain('wu=51')
    expect(await screen.findByRole('navigation', { name: 'Đường tra' })).toHaveTextContent('VT-NAP-01')
  })

  it('goes back one level when a code in the trail is clicked', async () => {
    renderTab('/production/products/9?tab=where-used&wu=51,52')
    await screen.findByText('BDM_BTP1_01')
    expect(lastParams().component_id).toBe(52)
    await userEvent.click(screen.getByRole('button', { name: '#51' }))
    await waitFor(() => expect(lastParams().component_id).toBe(51))
    expect(screen.getByTestId('where').textContent).toContain('wu=51')
    expect(screen.getByTestId('where').textContent).not.toContain('52')
  })

  it('does not call the API for a hand-typed trail that repeats the root code', async () => {
    renderTab('/production/products/9?tab=where-used&wu=9,9')
    await screen.findByText('BDM_BTP1_01')
    expect(lastParams().component_id).toBe(9)
  })

  it('explains the tab instead of an empty table, and points to the bom tab', async () => {
    state.whereUsed.mockResolvedValue({ total: 0, items: [] })
    renderTab()
    expect(await screen.findByText(/Chưa có sản phẩm nào đang dùng mã/)).toHaveTextContent('VT-NAP-01')
    expect(screen.queryByRole('table')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Mở tab Định mức' }))
    expect(screen.getByTestId('where').textContent).toContain('tab=bom')
  })

  it('can still look into drafts and old versions from the empty state', async () => {
    state.whereUsed.mockResolvedValue({ total: 0, items: [] })
    renderTab()
    await userEvent.click(await screen.findByRole('button', { name: 'Tìm cả bản nháp, bản cũ' }))
    await waitFor(() => expect(lastParams().status).toEqual([1, 2, 3, 4]))
    expect(await screen.findByText(/Không có bản định mức nào khớp bộ lọc/)).toBeInTheDocument()
  })

  it('keeps the trail and the table when a parent level is empty', async () => {
    state.whereUsed.mockResolvedValue({ total: 0, items: [] })
    renderTab('/production/products/9?tab=where-used&wu=51')
    expect(await screen.findByText(/Chưa có bản định mức đang hiệu lực nào dùng mã #51/)).toBeInTheDocument()
    expect(screen.getByRole('navigation', { name: 'Đường tra' })).toBeInTheDocument()
  })

  it('shows "Làm trong nhà" when the bom has no processor', async () => {
    renderTab()
    expect((await screen.findAllByText('Làm trong nhà')).length).toBeGreaterThan(0)
  })
})
