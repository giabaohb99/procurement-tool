import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { StockBalanceTable } from './stock-balance-table'

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  downloadFile: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

function renderAt(path: string, props: Parameters<typeof StockBalanceTable>[0]) {
  apiGet.mockImplementation((url: string) =>
    url === '/api/warehouses'
      ? Promise.resolve({ items: [{ id: 5, code: 'K5', name: 'Kho năm', is_active: true, uses_stock_ledger: true }], total: 1 })
      : Promise.resolve({ items: [], total: 0 }),
  )
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <StockBalanceTable {...props} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

function balanceCalls() {
  return apiGet.mock.calls
    .filter(([url]) => url === '/api/stock/balances')
    .map(([, config]) => (config as { params: Record<string, unknown> }).params)
}

beforeEach(() => apiGet.mockReset())

describe('StockBalanceTable', () => {
  it('reads the warehouse from the URL on the full stock page and offers the warehouse filter', async () => {
    renderAt('/inventory/production-stock?warehouse_id=5&q=COC', {})
    await waitFor(() => expect(balanceCalls().at(-1)).toMatchObject({ warehouse_id: 5, q: 'COC' }))
    expect(screen.getAllByRole('combobox', { name: 'Kho' }).length).toBeGreaterThan(0)
    //  Không lọc kho nào thì vẫn câu rỗng của màn đầy đủ, không phải câu của tab kho.
    expect(await screen.findByText('Không có dòng tồn nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('never lets a URL warehouse override the fixed one, prefixed or not', async () => {
    renderAt('/x?warehouse_id=5&stock.warehouse_id=5', { warehouseId: 33, paramPrefix: 'stock.' })
    await waitFor(() => expect(balanceCalls().length).toBeGreaterThan(0))
    for (const params of balanceCalls()) expect(params.warehouse_id).toBe(33)
    expect(screen.queryByRole('combobox', { name: 'Kho' })).toBeNull()
    //  Kho cố định không tính là đang lọc, và chưa bật ô lọc nào thì cũng không có số đếm bộ lọc.
    expect(await screen.findByText('Kho này chưa có tồn nào trên sổ kho sản xuất.')).toBeInTheDocument()
  })

  it('reads only prefixed filters so another table on the same page cannot leak its keyword in', async () => {
    renderAt('/x?q=khac&brand_id=0&stock.condition=4&stock.has_stock=0', { warehouseId: 33, paramPrefix: 'stock.' })
    await waitFor(() => expect(balanceCalls().length).toBeGreaterThan(0))
    const params = balanceCalls().at(-1)
    expect(params).toMatchObject({ warehouse_id: 33, condition: 4 })
    expect(params).not.toHaveProperty('q')
    expect(params).not.toHaveProperty('brand_id')
    expect(params).not.toHaveProperty('has_stock')
  })
})
