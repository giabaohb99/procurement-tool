import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockReportMeta, StockReportOverview, StockReportResult } from '../types/stock-report'
import { StockReportListPage } from './stock-report-list-page'
import { StockReportPage } from './stock-report-page'

const apiGet = vi.fn()
const apiPut = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPut: (...args: unknown[]) => apiPut(...args),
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

//  Dữ liệu giả: tên kho, số tiền không phải số thật.
const REPORTS: StockReportMeta[] = [
  { code: 'KB05', title: 'Tồn theo lô và hạn dùng', group: 'stock', keywords: ['hết hạn'], filters: [] },
  {
    code: 'KB07',
    title: 'Tuổi tồn và chi phí lưu kho',
    group: 'stock',
    filters: [
      {
        key: 'age_group',
        label: 'Nhóm',
        type: 'select',
        options: [
          { value: 'moving', label: 'Đang luân chuyển' },
          { value: 'slow', label: 'Chậm' },
          { value: 'dead', label: 'Không động' },
        ],
      },
    ],
  },
  { code: 'KB14', title: 'Bảng kê gửi kế toán', group: 'accounting', keywords: ['kế toán'], filters: [] },
]
const GROUPS = [
  { key: 'stock', label: 'Tồn' },
  { key: 'accounting', label: 'Gửi kế toán' },
]

const OVERVIEW: StockReportOverview = {
  tiles: [
    { key: 'items_in_stock', label: 'Mã đang tồn', value: 412, kind: 'int', hint: 'ở 3 kho vật lý' },
    { key: 'reorder', label: 'Cần đặt thêm', value: 17, kind: 'int', tone: 'warning', report: 'KB06' },
    {
      key: 'expiring_lots',
      label: 'Lô sắp hết hạn',
      value: 4,
      kind: 'int',
      tone: 'warning',
      hint: 'trong 30 ngày tới, 1 lô đã hết hạn',
      report: 'KB05',
      filter: { expiring_days: 30 },
    },
    { key: 'defect_scrap', label: 'Lỗi và chờ hủy', value: '38600000', kind: 'money', report: 'KB15' },
    { key: 'docs', label: 'Phiếu 90 ngày', value: 146, kind: 'int', hint: 'nhập 81, xuất 65', report: 'KB14' },
  ],
  charts: [
    {
      key: 'stock_by_site',
      kind: 'bar_h',
      title: 'Tồn theo kho vật lý',
      unit: 'money',
      report: 'KB16',
      series: [{ key: 'stock', label: 'Giá trị tồn' }],
      items: [{ key: '2', label: 'Kho số 1', site_id: 2, values: { stock: '1240000000' } }],
    },
    {
      key: 'doc_flow',
      kind: 'columns',
      title: 'Nhập xuất 90 ngày',
      unit: 'count',
      report: 'KB03',
      series: [
        { key: 'in_docs', label: 'Nhập' },
        { key: 'out_docs', label: 'Xuất' },
      ],
      points: [{ start: '2026-12-14', end: '2026-12-19', in_docs: 6, out_docs: 4 }],
    },
  ],
  flow_days: 90,
  date_from: '2026-09-21',
  date_to: '2026-12-19',
  can_see_value: true,
}

const KB07: StockReportResult = {
  code: 'KB07',
  title: 'Tuổi tồn và chi phí lưu kho',
  columns: [{ key: 'product_code', label: 'Mã', kind: 'text' }],
  total: 1,
  items: [{ product_code: 'BAO0001' }],
  summary: null,
  tiles: [
    { key: 'value', label: 'Tổng giá trị tồn', value: '3000', kind: 'money' },
    { key: 'dead', label: 'Dòng không động', value: 1, kind: 'int', tone: 'warning', filter: { age_group: 'dead' } },
  ],
  chart: {
    kind: 'stack_100',
    title: 'Giá trị tồn theo tuổi',
    unit: 'money',
    filter_key: 'age_group',
    parts: [
      { key: 'moving', label: 'Đang luân chuyển', value: '1000' },
      { key: 'slow', label: 'Chậm', value: '0' },
      { key: 'dead', label: 'Không động', value: '2000' },
    ],
  },
}

let prefs: Record<string, string> = {}

beforeEach(() => {
  prefs = { 'inventory.report_pins': 'KB14' }
  apiGet.mockReset()
  apiPut.mockReset()
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/stock/reports') return Promise.resolve({ items: REPORTS, groups: GROUPS })
    if (url === '/api/stock/reports/overview') return Promise.resolve(OVERVIEW)
    if (url === '/api/stock/reports/KB07') return Promise.resolve(KB07)
    if (url === '/api/me/preferences') return Promise.resolve(prefs)
    return Promise.resolve({ items: [], total: 0 })
  })
  apiPut.mockImplementation((_url: string, body: { values: Record<string, string> }) =>
    Promise.resolve({ ...prefs, ...body.values }),
  )
})

function Where() {
  const location = useLocation()
  return <div data-testid="where">{location.pathname + location.search}</div>
}

function renderAt(path: string) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/reports" element={<StockReportListPage />} />
          <Route path="/inventory/reports/:code" element={<StockReportPage />} />
        </Routes>
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('Báo cáo kho: tổng quan và ô chọn mẫu', () => {
  it('mở ra là tổng quan: ô số dẫn tới báo cáo và các hình', async () => {
    renderAt('/inventory/reports')
    expect(await screen.findByText('Mã đang tồn')).toBeInTheDocument()
    expect(screen.getByText('412')).toBeInTheDocument()
    expect(screen.getByText('38.600.000 đ')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Cần đặt thêm/ })).toHaveAttribute('href', '/inventory/reports/KB06')
    //  Đối chiếu vòng 2 mục B11: ô có `filter` mở báo cáo với ô lọc đặt sẵn.
    expect(screen.getByRole('link', { name: /Lô sắp hết hạn/ })).toHaveAttribute('href', '/inventory/reports/KB05?expiring_days=30')
    expect(screen.getByText('trong 30 ngày tới, 1 lô đã hết hạn')).toBeInTheDocument()
    expect(screen.getByText('Tồn theo kho vật lý')).toBeInTheDocument()
    expect(screen.getByText('Nhập xuất 90 ngày')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Mở báo cáo KB16/ })).toHaveAttribute('href', '/inventory/reports/KB16')
    //  Soát dev 21/12: hình nhập xuất dẫn KB03 (không phải KB14 kế toán), lọc sẵn đúng 90 ngày của hình.
    expect(screen.getByRole('link', { name: /Mở báo cáo KB03/ })).toHaveAttribute(
      'href',
      '/inventory/reports/KB03?date_from=2026-09-21&date_to=2026-12-19',
    )
  })

  it('ô chọn mẫu: nhóm Đã ghim đứng đầu, tìm không dấu, chọn là mở báo cáo', async () => {
    renderAt('/inventory/reports')
    fireEvent.click(await screen.findByRole('button', { name: 'Chọn mẫu báo cáo' }))
    const list = await screen.findByRole('listbox', { name: 'Mẫu báo cáo' })
    await waitFor(() =>
      expect(within(list).getAllByRole('group').map((g) => g.getAttribute('aria-label'))).toEqual(['Đã ghim', 'Tồn']),
    )
    fireEvent.change(screen.getByRole('textbox', { name: 'Tìm báo cáo' }), { target: { value: 'het han' } })
    expect(within(list).getAllByRole('option').map((o) => o.textContent)).toEqual(['KB05Tồn theo lô và hạn dùng'])
    fireEvent.click(within(list).getByRole('option'))
    expect(screen.getByTestId('where')).toHaveTextContent('/inventory/reports/KB05')
  })

  it('bấm ngôi sao ghim lưu theo tài khoản', async () => {
    renderAt('/inventory/reports')
    fireEvent.click(await screen.findByRole('button', { name: 'Chọn mẫu báo cáo' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Ghim KB07' }))
    await waitFor(() =>
      expect(apiPut).toHaveBeenCalledWith('/api/me/preferences', { values: { 'inventory.report_pins': 'KB14,KB07' } }),
    )
  })

  it('màn báo cáo có khối tóm tắt mở sẵn; bấm một phần của hình là lọc, bấm lại là bỏ lọc', async () => {
    renderAt('/inventory/reports/KB07')
    expect(await screen.findByText('Tổng giá trị tồn')).toBeInTheDocument()
    expect(screen.getByText('3.000 đ')).toBeInTheDocument()
    const dead = screen.getByRole('button', { name: /Không động: 2\.000/ })
    fireEvent.click(dead)
    await waitFor(() => expect(screen.getByTestId('where')).toHaveTextContent('age_group=dead'))
    fireEvent.click(screen.getByRole('button', { name: /Không động: 2\.000/ }))
    await waitFor(() => expect(screen.getByTestId('where')).not.toHaveTextContent('age_group'))
    fireEvent.click(screen.getByRole('button', { name: 'Gập tóm tắt' }))
    expect(screen.queryByText('Tổng giá trị tồn')).not.toBeInTheDocument()
  })
})
