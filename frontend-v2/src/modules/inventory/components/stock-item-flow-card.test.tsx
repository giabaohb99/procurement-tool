import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockItemFlow } from '../types/stock-item-flow'
import { StockItemFlowCard } from './stock-item-flow-card'

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  extractErrorMessage: () => 'lỗi',
}))

const FLOW: StockItemFlow = {
  product_code: 'BAO0001',
  unit_name: 'Cái',
  site_id: 2,
  date_from: '2026-09-21',
  date_to: '2026-12-19',
  bucket: 'week',
  opening_qty: '800',
  points: [
    { start: '2026-09-21', end: '2026-09-27', in_qty: '120', out_qty: '200', end_qty: '720', doc_count: 4 },
    { start: '2026-09-28', end: '2026-10-04', in_qty: '0', out_qty: '170', end_qty: '550', doc_count: 2 },
  ],
  total_in: '120',
  total_out: '370',
  closing_qty: '550',
}

function Where() {
  const location = useLocation()
  return <div data-testid="where">{location.search}</div>
}

function renderCard(path = '/inventory/items/BAO0001?site_id=2', flow: StockItemFlow = FLOW) {
  apiGet.mockResolvedValue(flow)
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <StockItemFlowCard productCode="BAO0001" productId={41} siteId={2} />
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => apiGet.mockReset())

describe('StockItemFlowCard', () => {
  it('mặc định 90 ngày, gửi kho đang xem và ghi dòng tóm tắt', async () => {
    renderCard()
    expect(await screen.findByText(/Nhập 120, xuất 370, tồn đầu 800, tồn cuối 550 Cái/)).toBeInTheDocument()
    const [url, config] = apiGet.mock.calls[0]
    expect(url).toBe('/api/stock/items/BAO0001/flow')
    expect(config.params.site_id).toBe(2)
    expect(screen.getByRole('button', { name: '90 ngày' })).toHaveAttribute('aria-pressed', 'true')
  })

  it('đổi khoảng thì đường dẫn đổi; Tự chọn mở ô ngày', async () => {
    renderCard()
    fireEvent.click(await screen.findByRole('button', { name: 'Năm nay' }))
    await waitFor(() => expect(screen.getByTestId('where')).toHaveTextContent('vr=year'))
    fireEvent.click(screen.getByRole('button', { name: 'Tự chọn' }))
    expect(await screen.findByText('Chọn khoảng ngày...')).toBeInTheDocument()
  })

  it('không vào ra trong khoảng thì không vẽ khung trống', async () => {
    renderCard('/inventory/items/BAO0001', {
      ...FLOW,
      points: [{ start: '2026-09-21', end: '2026-09-27', in_qty: '0', out_qty: '0', end_qty: '550', doc_count: 0 }],
      total_in: '0',
      total_out: '0',
    })
    expect(await screen.findByText(/Mã này không vào ra trong khoảng đã chọn; tồn giữ ở 550 Cái/)).toBeInTheDocument()
  })
})
