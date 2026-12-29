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

  it.each([{ productCode: 'SP1' }, { supplierCode: 'NCC1' }])('filters by quantity range on the server and clears it (%o)', async (props) => {
    renderTable(props)
    await screen.findByText('Chưa có lịch sử mua hàng nào.')
    fireEvent.click(screen.getByRole('button', { name: 'Số lượng: tất cả' }))
    fireEvent.change(await screen.findByLabelText('Số lượng từ'), { target: { value: '1.000' } })
    fireEvent.change(screen.getByLabelText('Số lượng đến'), { target: { value: '2.000,5' } })
    await waitFor(() => expect(lastListParams()).toMatchObject({ qty_from: '1000', qty_to: '2000.5', page: 1 }))
    expect(lastListParams()).not.toHaveProperty('qty_field')
    fireEvent.click(screen.getByRole('button', { name: 'SL nhận' }))
    await waitFor(() => expect(lastListParams()).toMatchObject({ qty_from: '1000', qty_field: 'received' }))
    expect(screen.getByText('SL nhận: 1.000 – 2.000,5')).toBeInTheDocument()
    fireEvent.keyDown(document.activeElement ?? document.body, { key: 'Escape' })
    await waitFor(() => expect(screen.queryByLabelText('Số lượng từ')).not.toBeInTheDocument())
    fireEvent.click((await screen.findAllByRole('button', { name: /xóa.*lọc/i }))[0])
    await waitFor(() => expect(lastListParams()).not.toHaveProperty('qty_from'))
    expect(lastListParams()).not.toHaveProperty('qty_to')
  })

  it('warns about a reversed quantity range instead of sending it', async () => {
    renderTable({ productCode: 'SP1' })
    await screen.findByText('Chưa có lịch sử mua hàng nào.')
    fireEvent.click(screen.getByRole('button', { name: 'Số lượng: tất cả' }))
    fireEvent.change(await screen.findByLabelText('Số lượng đến'), { target: { value: '5' } })
    await waitFor(() => expect(lastListParams()).toMatchObject({ qty_to: '5' }))
    fireEvent.change(screen.getByLabelText('Số lượng từ'), { target: { value: '9' } })
    expect(screen.getByRole('alert')).toHaveTextContent('Số từ lớn hơn số đến')
    await waitFor(() => expect(lastListParams()).not.toHaveProperty('qty_to'))
    expect(lastListParams()).not.toHaveProperty('qty_from')
  })

  it('shows the MISA code column with a dash when the purchase has none', async () => {
    const row = { id: 1, po_id: 7, po_code: 'PO1', order_date: '2026-11-05', unit: 'Kg', supplier_name: 'Nhà A', company_name: 'DEGO', extra: { qty_received: 1 } }
    mocks.apiGet.mockImplementation((url: string) => Promise.resolve(url.endsWith('/filters') ? OPTIONS : { total: 2, items: [{ ...row, misa_code: 'ĐMH12912' }, { ...row, id: 2, misa_code: '' }] }))
    renderTable({ productCode: 'SP1' })
    expect(await screen.findByText('ĐMH12912')).toBeInTheDocument()
    expect(screen.getAllByText('Mã MISA').length).toBeGreaterThan(0)
    expect(screen.getByText('—')).toBeInTheDocument()
  })
})
