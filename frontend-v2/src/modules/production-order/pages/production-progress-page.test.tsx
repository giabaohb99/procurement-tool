import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('sonner', () => ({ toast: { error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() } }))
//  Bài kiểm trang chạy trên kho mẫu, không theo công tắc chung.
vi.mock('../api/data-source', () => ({ isMock: () => true }))

const denied = new Set<string>()
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => !denied.has(action) && !denied.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { listProgress } from '../api/production-progress-mock'
import * as progressApi from '../api/production-progress-api'
import { PROGRESS_COLUMNS } from '../config/progress-columns'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import type { ProductionProgressFilters } from '../types/production-progress'
import { ProductionProgressPage } from './production-progress-page'

const URL = appRoutes.production.progress

function openPage(search = '') {
  const router = createMemoryRouter(
    [
      { path: URL, element: <ProductionProgressPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [`${URL}${search}`] },
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

const listAll = async (filters: ProductionProgressFilters = {}) =>
  (await listProgress({ page: 1, page_size: 200, ...filters })).items

beforeEach(() => {
  resetMockDb()
  denied.clear()
  localStorage.clear()
  vi.restoreAllMocks()
})

describe('dòng của Tiến độ sản xuất', () => {
  it('mỗi lần nhập chưa hủy một dòng, dòng đơn chưa nhập vẫn có một dòng', async () => {
    const rows = await listAll()
    const expected = getMockDb().orders.flatMap((order) =>
      order.lines.map((line) =>
        Math.max(1, order.receipts.filter((row) => row.order_line_id === line.id && !row.is_cancelled).length),
      ),
    )
    expect(rows).toHaveLength(expected.reduce((total, count) => total + count, 0))
    expect(rows.filter((row) => row.order_code === 'DHSX00031').map((row) => row.stock_doc_code)).toEqual([
      'PN00120',
      'PC00045',
    ])
  })

  it('hủy lần nhập duy nhất thì dòng đơn vẫn còn, cột phiếu trống', async () => {
    const order = getMockDb().orders.find((row) => row.code === 'DHSX00031')!
    order.receipts.forEach((row) => (row.is_cancelled = true))
    const rows = await listAll({ q: 'DHSX00031' })
    expect(rows).toHaveLength(1)
    expect(rows[0]).toMatchObject({ receipt_id: null, stock_doc_code: null, line_qty_received: '0.000', receive_state: 'none' })
  })

  it('đơn đặt 5.000 về 3.000 là Nhận một phần', async () => {
    const [row] = await listAll({ q: 'PC00045' })
    expect(row).toMatchObject({ qty_ordered: '5000.000', line_qty_received: '3000.000', receive_state: 'partial' })
  })

  it('sắp số lượng theo số, dòng chưa có lần nhập nằm cuối cả hai chiều', async () => {
    for (const order of ['asc', 'desc'] as const) {
      const values = (await listAll({ sort: 'receipt_qty', order })).map((row) => row.receipt_qty)
      const firstEmpty = values.indexOf(null)
      expect(firstEmpty).toBeGreaterThan(0)
      expect(values.slice(firstEmpty).every((value) => value === null)).toBe(true)
      const numbers = values.slice(0, firstEmpty).map(Number)
      expect(numbers).toEqual([...numbers].sort((a, b) => (order === 'asc' ? a - b : b - a)))
    }
  })

  it('lọc theo ngày phiếu bỏ dòng chưa có phiếu, lọc theo ngày đơn thì không', async () => {
    const range = { date_from: '2026-01-01', date_to: '2026-12-31' }
    const byDoc = await listAll({ ...range, date_field: 'doc_date' })
    expect(byDoc.length).toBeGreaterThan(0)
    expect(byDoc.every((row) => row.doc_date !== null)).toBe(true)
    expect(await listAll({ ...range, date_field: 'order_date' })).toHaveLength((await listAll()).length)
  })
})

describe('M10 màn Tiến độ sản xuất', () => {
  it('đủ 27 cột đúng thứ tự, mọi cột sắp được', async () => {
    openPage()
    await screen.findAllByText('DHSX00052')
    expect(screen.getAllByRole('columnheader').map((cell) => cell.textContent?.trim())).toEqual([
      'Mã ĐHSX', 'Mã YCSX', 'Công ty', 'Thương hiệu', 'Nơi gia công', 'Người phụ trách', 'Ngày đơn', 'Mã SP', 'Tên SP',
      'ĐVT', 'SL đặt', 'Tiến độ', 'Ngày gửi NCC', 'Dự kiến có hàng', 'Loại phiếu', 'Số phiếu', 'Ngày phiếu', 'SL phiếu',
      'Số lô', 'Kết quả Lab', 'Số HĐ', 'Ngày HĐ', 'Đã SX', 'Đã nhận về', 'Tình trạng nhận', 'Cảnh báo', 'Hồ sơ CT',
    ])
    expect(PROGRESS_COLUMNS.every((column) => column.sortable)).toBe(true)
  })

  it('ô lọc trên đường dẫn được áp ngay khi mở', async () => {
    openPage('?q=DHSX00031')
    expect(await screen.findByText('PN00120')).toBeInTheDocument()
    expect(screen.getByText('PC00045')).toBeInTheDocument()
    expect(screen.queryByText('DHSX00052')).not.toBeInTheDocument()
  })

  it('không khớp gì thì hiện câu rỗng', async () => {
    openPage('?q=khong-co-ma-nay')
    expect(await screen.findByText('Không có dòng nào khớp.')).toBeInTheDocument()
  })

  it('bấm tiêu đề cột thì gửi khóa sắp xếp của cột đó', async () => {
    const list = vi.spyOn(progressApi.productionProgressApi, 'list')
    const { user } = openPage()
    await screen.findAllByText('DHSX00052')
    await user.click(within(screen.getByRole('columnheader', { name: /SL phiếu/ })).getByText('SL phiếu'))
    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith(expect.objectContaining({ sort: 'receipt_qty', order: 'asc' })),
    )
  })

  it('khóa sắp xếp lạ trên đường dẫn thì bỏ, không gửi máy chủ', async () => {
    const list = vi.spyOn(progressApi.productionProgressApi, 'list')
    openPage('?sort_by=password&sort_dir=desc')
    await screen.findAllByText('DHSX00052')
    expect(list.mock.calls.every(([params]) => params.sort === undefined)).toBe(true)
  })

  it('người không mở được đơn thấy mã là chữ, không phải liên kết', async () => {
    const rows = await listAll({ q: 'DHSX00031' })
    vi.spyOn(progressApi.productionProgressApi, 'list').mockResolvedValue({
      items: rows.map((row) => ({ ...row, order_id: undefined })),
      total: rows.length,
      page: 1,
      page_size: 20,
    })
    openPage()
    expect((await screen.findAllByText('DHSX00031'))[0].closest('a')).toBeNull()
  })

  it('Xuất Excel mang đúng bộ lọc và thứ tự đang xem', async () => {
    const exported = vi.spyOn(progressApi.productionProgressApi, 'export').mockResolvedValue(undefined)
    const { user } = openPage('?receive_state=none&sort_by=order_code&sort_dir=asc')
    await user.click(await screen.findByRole('button', { name: 'Xuất Excel' }))
    expect(exported).toHaveBeenCalledWith({ receive_state: 'none', sort: 'order_code', order: 'asc' })
  })

  it('Kinh doanh chỉ có khóa yêu cầu vẫn xuất Excel được', async () => {
    denied.add('production_order.export')
    openPage()
    expect(await screen.findByRole('button', { name: 'Xuất Excel' })).toBeInTheDocument()
  })

  it('nút Xuất Excel theo quyền', async () => {
    denied.add('export')
    openPage()
    await screen.findAllByText('DHSX00052')
    expect(screen.queryByRole('button', { name: 'Xuất Excel' })).not.toBeInTheDocument()
  })
})
