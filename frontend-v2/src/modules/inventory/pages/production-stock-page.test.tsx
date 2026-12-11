import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockBalance } from '../types/stock-doc'
import type { StockReportMeta } from '../types/stock-report'
import { ProductionStockPage } from './production-stock-page'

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

/** Tên khóa cố ý khác tên mặc định: liên kết phải theo LOẠI ô của KB02, không đoán tên. */
const REPORTS: StockReportMeta[] = [
  {
    code: 'KB02',
    title: 'Sổ giao dịch',
    filters: [
      { key: 'date_from', label: 'Từ ngày', type: 'date_from', required: true, default: '2026-12-01' },
      { key: 'wh', label: 'Kho', type: 'warehouse' },
      { key: 'sku', label: 'Mã hàng', type: 'product' },
      { key: 'br', label: 'Thương hiệu', type: 'brand' },
      { key: 'cond', label: 'Tình trạng', type: 'condition' },
    ],
  },
]

function balance(over: Partial<StockBalance>): StockBalance {
  return {
    id: 1,
    company_id: 2,
    warehouse_id: 32,
    warehouse_name: 'Kho VTBB',
    product_id: 1420,
    product_code: 'COC0004',
    product_name: 'Cốc',
    brand_id: 10,
    condition: 1,
    lot_id: null,
    qty: '2024',
    ...over,
  }
}

function renderPage(reports: StockReportMeta[] | null) {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/stock/reports') return reports ? Promise.resolve({ items: reports }) : Promise.reject(new Error('403'))
    if (url === '/api/stock/balances') {
      return Promise.resolve({
        items: [balance({}), balance({ id: 2, brand_id: null, condition: 4, product_code: 'NHG4680', qty: '7' })],
        total: 2,
      })
    }
    return Promise.resolve({ items: [], total: 0 })
  })
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/production-stock']}>
        <ProductionStockPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => apiGet.mockReset())

describe('ProductionStockPage ledger drill-down', () => {
  it('turns each stock quantity into a link to the ledger filtered on that stock row', async () => {
    renderPage(REPORTS)

    const link = await screen.findByRole('link', { name: '2.024' })
    expect(link).toHaveAttribute('href', '/inventory/ledger?wh=32&sku=1420&br=10&cond=1')
    //  Hàng dùng chung (`brand_id` rỗng) gửi `0`, chứ không bỏ ô thương hiệu (bỏ thì ra cả hàng của mọi thương hiệu).
    expect(screen.getByRole('link', { name: '7' })).toHaveAttribute('href', '/inventory/ledger?wh=32&sku=1420&br=0&cond=4')
  })

  it('leaves the quantity as plain text when the report list cannot be read', async () => {
    renderPage(null)

    expect(await screen.findByText('2.024')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: '2.024' })).not.toBeInTheDocument()
  })
})
