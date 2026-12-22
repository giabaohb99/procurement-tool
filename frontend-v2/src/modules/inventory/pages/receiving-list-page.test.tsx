import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ReceivingPoPage } from '../types/receiving'
import { ReceivingListPage } from './receiving-list-page'

const apiGet = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

const PAGE: ReceivingPoPage = {
  total: 1,
  items: [
    {
      id: 45,
      code: 'PO00045',
      misa_code: 'DH-778',
      supplier_name: 'Công ty Bao bì Phương Nam',
      company_name: 'Dego Organic',
      order_date: '2026-12-01',
      status: 'approved',
      warehouses: [{ code: 'GCBD', name: 'GC Bình Dương' }],
      next_promised_date: '2026-12-15',
      full_lines: 1,
      active_lines: 3,
      receipt_state: 2,
    },
  ],
}

const FILTER_OPTIONS = {
  my_warehouses: [],
  warehouses: [
    {
      id: 9, code: 'KHOGCBD', name: 'GC Bình Dương', is_defect: false, uses_stock_ledger: true, is_site: true,
      subs: [{ id: 2, code: 'GCBD', name: 'Hàng DEGO', is_defect: false, parent_id: 9, parent_name: 'GC Bình Dương', uses_stock_ledger: true, company_id: 4 }],
    },
    { id: 12, code: 'KHOCU', name: 'Kho cũ', is_defect: false, uses_stock_ledger: false, is_site: false, subs: [] },
  ],
  companies: [{ id: 4, name: 'Dego Organic' }],
  brands: [
    { id: 3, name: 'Dego' },
    { id: 0, name: 'Chưa có thương hiệu (nhập kho là DEGO)' },
  ],
}

function routeApi(listResult: unknown = PAGE) {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/goods-receipt/purchase-orders') return Promise.resolve(listResult)
    if (url === '/api/goods-receipt/filter-options') return Promise.resolve(FILTER_OPTIONS)
    return Promise.resolve({ items: [], total: 0 })
  })
}

function lastListParams(): Record<string, unknown> | undefined {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/goods-receipt/purchase-orders')
  return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
}

function renderAt(path = '/inventory/receiving') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/receiving" element={<ReceivingListPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  granted = new Set(['goods_receipt.read'])
  routeApi()
})

describe('ReceivingListPage', () => {
  it('lists the order with its receiving progress and no money column at all', async () => {
    renderAt()
    const table = await screen.findByRole('table')
    expect(await within(table).findByRole('link', { name: 'PO00045' })).toHaveAttribute('href', '/inventory/receiving/45')
    expect(within(table).getByText('1/3 dòng')).toBeInTheDocument()
    expect(within(table).getByText('Nhận một phần')).toBeInTheDocument()
    expect(within(table).getByText('GC Bình Dương')).toBeInTheDocument()
    const headers = within(table)
      .getAllByRole('columnheader')
      .map((cell) => cell.textContent ?? '')
    expect(headers.some((text) => /tiền|giá|thuế/i.test(text))).toBe(false)
  })

  it('names the progress filter like its column, Tiến độ nhận, never the old Tình trạng nhận (U5)', async () => {
    renderAt()
    const table = await screen.findByRole('table')
    expect(within(table).getAllByRole('columnheader').some((cell) => /Tiến độ nhận/.test(cell.textContent ?? ''))).toBe(true)
    expect(screen.getAllByRole('combobox', { name: 'Lọc theo tiến độ nhận' }).length).toBeGreaterThan(0)
    expect(screen.queryByText(/tình trạng nhận/i)).toBeNull()
  })

  it('sends every filter from the URL to the server, brand 0 meaning products without a brand', async () => {
    renderAt('/inventory/receiving?q=VT001&warehouse_code=GCBD&company_id=4&brand_id=0&receipt_state=1&sort_by=progress&sort_dir=desc')
    await waitFor(() => expect(lastListParams()).toBeDefined())
    expect(lastListParams()).toMatchObject({
      q: 'VT001',
      warehouse_code: 'GCBD',
      company_id: 4,
      brand_id: 0,
      receipt_state: '1',
      sort_by: 'progress',
      sort_dir: 'desc',
      page: 1,
    })
  })

  //  U1 / U2 (biên bản 261221): hẹn giao gửi hai mốc ngày, hai lựa chọn tiến độ mới gửi đúng chuỗi, cột hẹn giao xếp tại máy chủ.
  it('sends the promised-date range, the new progress choices and the next-promise sort', async () => {
    renderAt('/inventory/receiving?hen=custom&hen_tu=2026-12-01&hen_den=2026-12-10&receipt_state=stock_gap&sort_by=next_promised_date')
    await waitFor(() => expect(lastListParams()).toBeDefined())
    expect(lastListParams()).toMatchObject({
      promised_from: '2026-12-01',
      promised_to: '2026-12-10',
      receipt_state: 'stock_gap',
      sort_by: 'next_promised_date',
    })
  })

  it('overdue sends only an end date, and a hand-edited unknown preset sends nothing', async () => {
    const { unmount } = renderAt('/inventory/receiving?hen=overdue&receipt_state=not_full')
    await waitFor(() => expect(lastListParams()).toBeDefined())
    expect(lastListParams()).toMatchObject({ receipt_state: 'not_full' })
    expect(lastListParams()?.promised_to).toMatch(/^\d{4}-\d{2}-\d{2}$/)
    expect(lastListParams()).not.toHaveProperty('promised_from')
    unmount()
    apiGet.mockClear()
    renderAt('/inventory/receiving?hen=thang-sau')
    await waitFor(() => expect(lastListParams()).toBeDefined())
    expect(Object.keys(lastListParams() ?? {}).sort()).toEqual(['page', 'page_size'])
  })

  it('sends no filter keys when nothing is chosen', async () => {
    renderAt()
    await waitFor(() => expect(lastListParams()).toBeDefined())
    expect(Object.keys(lastListParams() ?? {}).sort()).toEqual(['page', 'page_size'])
  })

  it('tells a keeper with no assigned warehouse what to ask for, using the server message', async () => {
    routeApi({ total: 0, items: [], message: 'Bạn chưa được giao kho nào; nhờ quản trị gán ở màn chi tiết kho, nhóm Thủ kho' })
    renderAt()
    expect(await screen.findByText(/Bạn chưa được giao kho nào/)).toBeInTheDocument()
  })

  it('prefers scope_message, the same notice as the stock screens, over the old long message', async () => {
    routeApi({
      total: 0,
      items: [],
      message: 'Bạn chưa được giao kho nào; nhờ quản trị gán ở màn chi tiết kho, nhóm Thủ kho',
      scope_message: 'Chưa được giao kho nào',
    })
    renderAt('/inventory/receiving?receipt_state=3')
    expect(await screen.findByText('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')).toBeInTheDocument()
    expect(screen.queryByText(/nhóm Thủ kho|khớp bộ lọc/)).not.toBeInTheDocument()
  })

  it('says the filter is the reason when a filtered list comes back empty', async () => {
    routeApi({ total: 0, items: [] })
    renderAt('/inventory/receiving?receipt_state=3')
    expect(await screen.findByText(/khớp bộ lọc đang chọn/)).toBeInTheDocument()
  })

  it('lists one row per physical site and sends the site code (LOC-KHO)', async () => {
    renderAt()
    const filter = (await screen.findAllByRole('combobox', { name: 'Lọc theo kho nhận' }))[0]
    await userEvent.click(filter)
    expect(await screen.findByRole('button', { name: /^Kho cũ/ })).toBeInTheDocument()
    expect(screen.queryByText(/Hàng DEGO/)).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: /^GC Bình Dương/ }))
    await waitFor(() => expect(lastListParams()).toMatchObject({ warehouse_code: 'KHOGCBD' }))
  })

  it('fills the filters from filter-options only, never from the catalogs, even for someone who may read them', async () => {
    granted = new Set(['goods_receipt.read', 'warehouse.read', 'company.read', 'product.read'])
    renderAt('/inventory/receiving?warehouse_code=GCBD&company_id=4&brand_id=0')
    //  Đường dẫn cũ giữ mã ngăn: ô ghi *Kho vật lý › Ngăn*, tra trong `subs`.
    expect(await screen.findByText('GC Bình Dương › Hàng DEGO')).toBeInTheDocument()
    //  Nhóm mã chưa có thương hiệu đến từ máy chủ (id 0), chữ của máy chủ; màn không tự thêm lần nữa.
    expect(screen.getAllByText('Chưa có thương hiệu (nhập kho là DEGO)')).toHaveLength(1)
    expect(screen.queryByText('Dùng chung')).not.toBeInTheDocument()
    const urls = apiGet.mock.calls.map(([url]) => url)
    expect(urls).toContain('/api/goods-receipt/filter-options')
    expect(urls).not.toContain('/api/companies')
    expect(urls).not.toContain('/api/product-brands')
    expect(urls).not.toContain('/api/warehouses')
  })
})
