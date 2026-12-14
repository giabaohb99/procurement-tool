import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import type { ProductionProgressRow } from '../types/production-board'
import { ProductionProgressPage } from './production-progress-page'

const apiGet = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPut: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => '',
}))

const row: ProductionProgressRow = {
  line_id: 11,
  production_order_id: 5,
  order_code: 'ITP07122601',
  sales_order_id: 9,
  sales_order_line_id: 21,
  customer_name: 'Đại lý Minh An',
  production_due: '2026-12-05',
  line_no: 1,
  product_code: 'TP01',
  product_name: 'Thuốc thành phẩm 01',
  unit: 'Chai',
  actual_supplier_id: 3,
  actual_supplier_name: 'NCC003',
  coordinator_employee_id: 7,
  coordinator_name: 'Nguyễn Điều Phối',
  stage: 4,
  stage_label: 'Thành phẩm dở dang',
  qty_needed: 100,
  qty_sent_to_supplier: 100,
  qty_planned: 100,
  qty_ready_total: 40,
  qty_received_total: 20,
  qty_not_produced: 60,
  materials_ready_date: null,
  supplier_ready_date: '2026-12-08',
  plan_note: '',
  batch_count: 1,
  late_days: 3,
}

function renderPage(url: string) {
  apiGet.mockImplementation((path: string) => {
    if (path === '/api/production/progress') return Promise.resolve({ total: 1, items: [row] })
    if (path === '/api/production-orders/coordinator-options') return Promise.resolve([])
    return Promise.resolve({ total: 0, items: [] })
  })
  useAuthStore.setState({ user: { id: 1, permissions: { production_order: { read: true } } } as unknown as AuthUser })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <ProductionProgressPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => apiGet.mockReset())
afterEach(() => useAuthStore.setState({ user: null }))

describe('ProductionProgressPage', () => {
  it('mã đơn mở tab Sổ điều phối của đơn và dòng trễ báo số ngày', async () => {
    renderPage('/production/progress')
    const link = await screen.findByRole('link', { name: 'ITP07122601' })
    expect(link).toHaveAttribute('href', '/production/orders/5?tab=dispatch')
    expect(screen.getByText('Trễ 3 ngày')).toBeInTheDocument()
  })

  it('đường dẫn cũ mang khóa xếp máy chủ không nhận và giá trị lọc lạ thì bỏ, không gửi lên', async () => {
    renderPage('/production/progress?sort_by=qty_needed&sort_dir=desc&supplier_id=abc&stage=99&mine=1')
    await screen.findByRole('link', { name: 'ITP07122601' })
    const call = apiGet.mock.calls.find(([path]) => path === '/api/production/progress')
    expect(call?.[1]).toEqual({ params: { page: 1, page_size: expect.any(Number), mine: 1 } })
  })
})
