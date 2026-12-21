import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockReportMeta, StockReportResult } from '../types/stock-report'
import { StockLedgerPage, StockReportPage } from './stock-report-page'

const apiGet = vi.fn()
const downloadFile = vi.fn()
const permissions = { exportAllowed: true, warehouseRead: true }

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  downloadFile: (...args: unknown[]) => downloadFile(...args),
  extractErrorMessage: (error: { response?: { data?: { error?: { message?: string } } } }) =>
    error?.response?.data?.error?.message ?? 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => {
      if (entity === 'stock' && action === 'export') return permissions.exportAllowed
      if (entity === 'warehouse') return permissions.warehouseRead
      return true
    },
    canAccess: () => true,
  }),
}))

const REPORTS: StockReportMeta[] = [
  {
    code: 'KB02',
    title: 'Sổ giao dịch',
    description: 'Vào ra từng lần của một mã ở một kho.',
    filters: [
      { key: 'date_from', label: 'Từ ngày', type: 'date_from', required: true, default: '2026-12-01' },
      { key: 'date_to', label: 'Đến ngày', type: 'date_to', required: true, default: '2026-12-31' },
      { key: 'warehouse_id', label: 'Kho', type: 'warehouse' },
      { key: 'product_id', label: 'Mã hàng', type: 'product' },
    ],
  },
  {
    code: 'KB13',
    title: 'Sổ tổng theo kho tổng',
    filters: [{ key: 'warehouse_id', label: 'Kho tổng', type: 'warehouse', required: true }],
  },
  {
    code: 'KB06',
    title: 'Tồn dưới mức tối thiểu',
    filters: [{ key: 'only_short', label: 'Chỉ dòng cần đặt', type: 'bool', default: true }],
  },
]

const LEDGER_RESULT: StockReportResult = {
  code: 'KB02',
  title: 'Sổ giao dịch',
  columns: [
    { key: 'doc_date', label: 'Ngày', kind: 'date', sortable: true },
    { key: 'doc_code', label: 'Số phiếu', kind: 'doc' },
    { key: 'qty', label: 'Số lượng', kind: 'qty' },
    { key: 'balance_after', label: 'Tồn sau giao dịch', kind: 'qty' },
  ],
  total: 1,
  items: [{ doc_date: '2026-12-05', doc_code: 'PN2612-00005', doc_id: 5, qty: '-12.500', balance_after: '87.5' }],
  summary: { label: 'Cộng trong kỳ', items: [{ label: 'Tổng nhập', value: 100, kind: 'qty' }] },
  notes: ['Số âm là xuất ra.'],
}

function routeApi(reportResponse: (url: string, params: Record<string, unknown>) => unknown) {
  apiGet.mockImplementation((url: string, config?: { params?: Record<string, unknown> }) => {
    if (url === '/api/stock/reports') return Promise.resolve({ items: REPORTS })
    if (url.startsWith('/api/stock/reports/')) return reportResponse(url, config?.params ?? {})
    return Promise.resolve({ items: [], total: 0 })
  })
}

function renderAt(path: string) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/ledger" element={<StockLedgerPage />} />
          <Route path="/inventory/reports/:code" element={<StockReportPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  downloadFile.mockReset()
  permissions.exportAllowed = true
  permissions.warehouseRead = true
})

describe('StockReportPage', () => {
  it('opens the ledger with server defaults plus the drilled filters and draws the server columns', async () => {
    routeApi(() => Promise.resolve(LEDGER_RESULT))
    renderAt('/inventory/ledger?warehouse_id=3&product_id=41')

    expect(await screen.findByRole('link', { name: 'PN2612-00005' })).toHaveAttribute('href', '/inventory/docs/5')
    const call = apiGet.mock.calls.find(([url]) => url === '/api/stock/reports/KB02')
    expect(call?.[1]).toEqual({
      //  Hai ngày bằng mặc định: không gửi, máy chủ tự tính (tab mở qua nửa đêm không gửi ngày cũ).
      params: { warehouse_id: 3, product_id: 41, page: 1, page_size: 50 },
    })
    expect(screen.getByText('-12,5')).toBeInTheDocument()
    expect(screen.getByText('Số âm là xuất ra.')).toBeInTheDocument()
    expect(screen.getByText('Cộng trong kỳ')).toBeInTheDocument()
    expect(screen.getByText('100')).toBeInTheDocument()
  })

  it('asks to pick a required filter instead of calling the server and showing a red 400', async () => {
    //  Soát 21/12: mở KB13 là thấy câu lỗi đỏ *Chưa chọn ô bắt buộc*; giờ nhắc chọn, chưa gọi máy chủ, chưa cho xuất.
    routeApi(() =>
      Promise.reject({ response: { status: 400, data: { error: { message: 'Chưa chọn ô bắt buộc: Kho tổng' } } } }),
    )
    renderAt('/inventory/reports/KB13?warehouse_id=0')

    //  `0` của ô kho là giá trị không tồn tại: tính như chưa chọn.
    expect(await screen.findByText('Chọn Kho tổng để xem báo cáo.')).toBeInTheDocument()
    expect(screen.queryByText('Chưa chọn ô bắt buộc: Kho tổng')).not.toBeInTheDocument()
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/reports/KB13')).toBe(false)
    expect(screen.getByRole('button', { name: /Xuất Excel/ })).toBeDisabled()
  })

  it('folds the calculation notes under a closed Cách tính section', async () => {
    routeApi(() => Promise.resolve(LEDGER_RESULT))
    renderAt('/inventory/ledger')

    const summary = await screen.findByText('Cách tính')
    const details = summary.closest('details')
    expect(details).not.toHaveAttribute('open')
    expect(details).toContainElement(screen.getByText('Số âm là xuất ra.'))
  })

  it('says so instead of calling the server for a report code it does not know', async () => {
    routeApi(() => Promise.resolve(LEDGER_RESULT))
    renderAt('/inventory/reports/KB99')

    expect(await screen.findByText(/Không có báo cáo mã KB99/)).toBeInTheDocument()
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/reports/KB99')).toBe(false)
  })

  it('exports with the same filters and order on screen, without page params', async () => {
    routeApi(() => Promise.resolve({ ...LEDGER_RESULT, code: 'KB06' }))
    downloadFile.mockResolvedValue(undefined)
    renderAt('/inventory/reports/KB06?only_short=0&sort_by=qty&sort_dir=desc')

    await screen.findByRole('link', { name: 'PN2612-00005' })
    const button = screen.getByRole('button', { name: /Xuất Excel/ })
    fireEvent.click(button)
    fireEvent.click(button)

    await waitFor(() => expect(downloadFile).toHaveBeenCalledTimes(1))
    expect(downloadFile).toHaveBeenCalledWith('/api/stock/reports/KB06/export', 'bao-cao-kho-KB06.xlsx', {
      only_short: 0,
      sort_by: 'qty',
      sort_dir: 'desc',
    })
  })

  it('opens a report typed in lower case', async () => {
    routeApi(() => Promise.resolve({ ...LEDGER_RESULT, code: 'KB06' }))
    renderAt('/inventory/reports/kb06')

    await screen.findByRole('link', { name: 'PN2612-00005' })
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/reports/KB06')).toBe(true)
  })

  it('shows a locked warehouse filter with a remove button when the viewer cannot read warehouses', async () => {
    permissions.warehouseRead = false
    routeApi(() => Promise.resolve(LEDGER_RESULT))
    renderAt('/inventory/ledger?warehouse_id=3')

    await screen.findByRole('link', { name: 'PN2612-00005' })
    //  Ô nằm cả ở thanh lọc máy tính lẫn tờ lọc điện thoại (tờ chưa mở thì chưa dựng) nên lấy cái đầu.
    expect(screen.getAllByText('Kho #3').length).toBeGreaterThan(0)
    fireEvent.click(screen.getAllByRole('button', { name: 'Bỏ lọc kho' })[0])

    await waitFor(() => {
      const last = apiGet.mock.calls.filter(([url]) => url === '/api/stock/reports/KB02').at(-1)
      expect(last?.[1]?.params).not.toHaveProperty('warehouse_id')
    })
    expect(screen.queryByText('Kho #3')).not.toBeInTheDocument()
  })

  it('hides the export button from someone without stock.export', async () => {
    permissions.exportAllowed = false
    routeApi(() => Promise.resolve(LEDGER_RESULT))
    renderAt('/inventory/ledger')

    await screen.findByRole('link', { name: 'PN2612-00005' })
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).not.toBeInTheDocument()
  })
})

describe('StockReportPage, bấm mã hàng và tên kho (việc Kho số 6+8)', () => {
  const AGING_RESULT: StockReportResult = {
    code: 'KB06',
    title: 'Tuổi tồn',
    columns: [
      { key: 'product_code', label: 'Mã', kind: 'text', sortable: true },
      { key: 'product_name', label: 'Tên hàng', kind: 'text' },
      { key: 'warehouse_name', label: 'Kho', kind: 'text' },
      { key: 'site_name', label: 'Kho vật lý', kind: 'text' },
      { key: 'qty', label: 'Tồn', kind: 'qty' },
    ],
    summary: null,
    total: 3,
    items: [
      //  Kho con (ngăn Lỗi) mở KHO VẬT LÝ chứa nó (`site_id`), không mở kho con (`warehouse_id`).
      { product_code: 'CHT 01/A', product_name: 'Vỏ chai', warehouse_name: 'Kho số 1 › Lỗi', warehouse_id: 7, site_name: 'Kho số 1', site_id: 2, qty: '10' },
      //  Kho cũ chưa xếp ba cấp hay máy chủ cũ: không có `site_id`, tên in chữ thường, không đoán id theo tên.
      { product_code: 'CHT0152', product_name: 'Nắp chai', warehouse_name: 'Bao bì', warehouse_id: 9, qty: '5' },
      { product_code: '', product_name: 'Dòng gộp', warehouse_name: '', qty: '0' },
    ],
  }

  it('links the product code to the item page and the warehouse name to its warehouse page', async () => {
    routeApi(() => Promise.resolve(AGING_RESULT))
    renderAt('/inventory/reports/KB06')

    expect(await screen.findByRole('link', { name: 'CHT 01/A' })).toHaveAttribute('href', '/inventory/items/CHT%2001%2FA')
    expect(screen.getByRole('link', { name: 'CHT0152' })).toHaveAttribute('href', '/inventory/items/CHT0152')
    expect(screen.getByRole('link', { name: 'Kho số 1 › Lỗi' })).toHaveAttribute('href', '/inventory/warehouses/2')
    expect(screen.getByRole('link', { name: 'Kho số 1' })).toHaveAttribute('href', '/inventory/warehouses/2')
  })

  it('leaves a warehouse name without a physical warehouse id as plain text', async () => {
    routeApi(() => Promise.resolve(AGING_RESULT))
    renderAt('/inventory/reports/KB06')

    await screen.findByRole('link', { name: 'CHT0152' })
    expect(screen.getByText('Bao bì')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Bao bì' })).not.toBeInTheDocument()
  })

  it('does not link warehouses for someone who cannot read warehouses, product codes stay linked', async () => {
    permissions.warehouseRead = false
    routeApi(() => Promise.resolve(AGING_RESULT))
    renderAt('/inventory/reports/KB06')

    await screen.findByRole('link', { name: 'CHT 01/A' })
    expect(screen.queryByRole('link', { name: 'Kho số 1 › Lỗi' })).not.toBeInTheDocument()
    expect(screen.getByText('Kho số 1 › Lỗi')).toBeInTheDocument()
  })
})
