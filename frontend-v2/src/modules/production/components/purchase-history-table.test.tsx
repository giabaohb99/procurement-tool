import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { PurchaseHistoryTable } from './purchase-history-table'

const mocks = vi.hoisted(() => ({ apiGet: vi.fn(), canReadSupplier: true }))
vi.mock('@/core/api', () => ({ apiGet: mocks.apiGet }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => mocks.canReadSupplier }) }))

const OPTIONS = { partners: [{ value: 'NCC1', label: 'Nhà A', count: 3 }], companies: [{ value: 'DEGO', label: 'DEGO', count: 3 }] }

/** Tham số của lần gọi danh sách gần nhất. */
const lastListParams = () => mocks.apiGet.mock.calls.filter(([url]) => !String(url).endsWith('/filters')).at(-1)?.[1].params

function renderTable(props: { productCode?: string; supplierCode?: string }) {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter>
        <PurchaseHistoryTable {...props} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('PurchaseHistoryTable', () => {
  beforeEach(() => {
    localStorage.clear()
    mocks.canReadSupplier = true
    mocks.apiGet.mockReset()
    mocks.apiGet.mockImplementation((url: string) => Promise.resolve(url.endsWith('/filters') ? OPTIONS : { total: 0, items: [] }))
  })

  it('sends the picked supplier to the server and tells an empty filter result from an empty history', async () => {
    renderTable({ productCode: 'SP1' })
    expect(await screen.findByText('Chưa có lịch sử mua hàng nào.')).toBeInTheDocument()
    expect(lastListParams()).toEqual({ sort_by: 'order_date', sort_dir: 'desc', page: 1, page_size: expect.any(Number) })

    fireEvent.click(screen.getByLabelText('Nhà cung cấp'))
    fireEvent.click(await screen.findByText('Nhà A'))
    await waitFor(() => expect(lastListParams()).toMatchObject({ partner_code: 'NCC1', page: 1 }))
    expect(await screen.findByText('Không có lần mua nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('hides the supplier filter from people who may not see suppliers', async () => {
    mocks.canReadSupplier = false
    renderTable({ productCode: 'SP1' })
    expect(await screen.findByLabelText('Công ty')).toBeInTheDocument()
    expect(screen.queryByLabelText('Nhà cung cấp')).not.toBeInTheDocument()
  })

  it('filters by product on the supplier page', async () => {
    renderTable({ supplierCode: 'NCC1' })
    expect(await screen.findByLabelText('Sản phẩm')).toBeInTheDocument()
    expect(mocks.apiGet).toHaveBeenCalledWith('/api/suppliers/NCC1/purchase-history/filters')
  })
})
