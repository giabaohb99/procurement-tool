import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, fireEvent, render, renderHook, screen, waitFor } from '@testing-library/react'
import type { ReactNode } from 'react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockReportMeta, StockReportResult } from '../types/stock-report'
import { StockLedgerPage, StockReportPage } from './stock-report-page'
import { useStockReportView } from '../hooks/use-stock-report-view'

const apiGet = vi.fn()
const apiPatch = vi.fn()
const downloadFile = vi.fn()
const permissions = { exportAllowed: true, warehouseRead: true, itemGroupRead: true }

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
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
      if (entity === 'item_group') return permissions.itemGroupRead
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
  apiPatch.mockReset()
  downloadFile.mockReset()
  permissions.exportAllowed = true
  permissions.warehouseRead = true
  permissions.itemGroupRead = true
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
    //  Sổ giao dịch cũng là một báo cáo: có lối về Tổng quan như mọi mẫu (soát dev 22/12).
    expect(screen.getByRole('link', { name: 'Tổng quan' })).toHaveAttribute('href', '/inventory/reports')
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

  const SITES = [
    { id: 1, code: 'KHOTONG', name: 'Kho tổng', level: 0, is_group: true, is_active: true },
    { id: 10, code: 'DEGOCT', name: 'Dego Cần Thơ', level: 1, parent_id: 1, is_group: true, is_active: true, warehouse_type: 1 },
    { id: 13, code: 'DEGOCTH', name: 'Chờ hủy', level: 2, parent_id: 10, sub_kind: 5, uses_stock_ledger: true, is_active: true },
  ]
  const routeWithSites = (ledger: unknown) => {
    routeApi(() => Promise.resolve(ledger))
    const base = apiGet.getMockImplementation()!
    apiGet.mockImplementation((url: string, config?: unknown) =>
      url === '/api/warehouses' ? Promise.resolve({ items: SITES, total: SITES.length }) : base(url, config),
    )
  }

  it('filters by physical site only, one row per site, and still reads an old link that holds a bin (LOC-KHO)', async () => {
    const user = userEvent.setup()
    routeWithSites(LEDGER_RESULT)
    renderAt('/inventory/ledger?warehouse_id=13')

    const filter = await screen.findByRole('combobox', { name: 'Kho' })
    await waitFor(() => expect(filter).toHaveTextContent('Dego Cần Thơ › Chờ hủy'))
    await user.click(filter)
    expect(screen.getByText('Nhà máy')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Kho tổng/ })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /^Dego Cần Thơ\s*DEGOCT/ }))
    await waitFor(() => {
      const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/reports/KB02')
      expect(calls.at(-1)?.[1]).toMatchObject({ params: { warehouse_id: 10 } })
    })
  })

  it('offers Kho tổng only where the report requires a warehouse (KB13)', async () => {
    const user = userEvent.setup()
    routeWithSites(LEDGER_RESULT)
    renderAt('/inventory/reports/KB13')

    await user.click(await screen.findByRole('combobox', { name: 'Kho tổng' }))
    expect(await screen.findByRole('button', { name: /^Kho tổng/ })).toBeInTheDocument()
    expect(screen.queryByText('Mọi kho')).not.toBeInTheDocument()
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

describe('KB05: bấm dòng mở chi tiết lô (thiết kế lô 08 mục 3.5)', () => {
  const KB05_RESULT: StockReportResult = {
    code: 'KB05',
    title: 'Lô và hạn dùng',
    columns: [
      { key: 'lot_no', label: 'Lô', kind: 'text' },
      { key: 'qty', label: 'Số lượng', kind: 'qty' },
    ],
    total: 2,
    items: [
      { lot_id: 7, lot_no: 'B0910', qty: '120' },
      { lot_id: null, lot_no: '(không lô)', qty: '40' },
    ],
    summary: null,
  }
  const LOT = {
    id: 7,
    product_id: 3,
    product_code: 'CHT9001',
    product_name: 'Chai thử',
    lot_no: 'B0910',
    supplier_id: null,
    supplier_name: '',
    mfg_date: null,
    exp_date: '2027-01-10',
    cas_no: null,
    lab_note: null,
    is_usable: true,
    note: null,
  }

  function routeKb05() {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/reports') return Promise.resolve({ items: [{ code: 'KB05', title: 'Lô và hạn dùng', filters: [] }] })
      if (url === '/api/stock/reports/KB05') return Promise.resolve(KB05_RESULT)
      if (url === '/api/stock/lots/7') return Promise.resolve(LOT)
      return Promise.resolve({ items: [], total: 0 })
    })
  }

  it('mở chi tiết lô, sửa số lô gửi đúng ô đổi; dòng không lô không mở gì', async () => {
    routeKb05()
    apiPatch.mockResolvedValue({ ...LOT, lot_no: 'B0911' })
    renderAt('/inventory/reports/KB05')

    fireEvent.click(await screen.findByText('(không lô)'))
    expect(apiGet.mock.calls.some(([url]) => String(url).startsWith('/api/stock/lots/'))).toBe(false)

    fireEvent.click(screen.getByText('B0910'))
    const input = await screen.findByLabelText('Số lô')
    expect(screen.getByText('Lô B0910')).toBeInTheDocument()
    fireEvent.change(input, { target: { value: ' B0911 ' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][0]).toBe('/api/stock/lots/7')
    expect(apiPatch.mock.calls[0][1]).toEqual({ lot_no: 'B0911' })
  })

  it('đổi số lô trùng lô đã có thì bày câu của máy chủ trong hộp, không đóng hộp', async () => {
    routeKb05()
    apiPatch.mockRejectedValue({
      response: { status: 409, data: { error: { message: 'Lô B1015 đã có; gộp bằng phiếu Đổi lô, gộp lô' } } },
    })
    renderAt('/inventory/reports/KB05')

    fireEvent.click(await screen.findByText('B0910'))
    fireEvent.change(await screen.findByLabelText('Số lô'), { target: { value: 'B1015' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Lô B1015 đã có; gộp bằng phiếu Đổi lô, gộp lô')
    expect(screen.getByLabelText('Số lô')).toBeInTheDocument()
  })
})

/** Ô Phân loại hàng trước là ô gõ chữ: gõ sai một chữ là bảng trống. Nay chọn trong danh mục, vẫn gửi `item_group` là TÊN. */
describe('ô lọc Phân loại hàng', () => {
  const META: StockReportMeta = {
    code: 'KB07',
    title: 'Tuổi tồn',
    filters: [
      { key: 'item_role', label: 'Loại mã', type: 'select', options: [{ value: 1, label: 'Nguyên liệu' }, { value: 2, label: 'Vật tư bao bì' }] },
      { key: 'item_group', label: 'Phân loại hàng', type: 'item_group' },
    ],
  }
  const GROUPS = ['Nhãn', 'Thùng', 'NL Hữu cơ', 'Hàng sẵn kho ncc'].map((name, i) => ({ id: i + 1, code: `G${i}`, name }))
  function openReport(path: string, groups: () => Promise<unknown> = () => Promise.resolve({ items: GROUPS, total: GROUPS.length })) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/reports') return Promise.resolve({ items: [META] })
      if (url === '/api/item-groups') return groups()
      if (url.startsWith('/api/stock/reports/')) return Promise.resolve({ ...LEDGER_RESULT, code: 'KB07' })
      return Promise.resolve({ items: [], total: 0 })
    })
    renderAt(path)
  }
  const lastParams = () => apiGet.mock.calls.filter(([url]) => url === '/api/stock/reports/KB07').at(-1)?.[1].params
  const box = async () => (await screen.findAllByRole('combobox', { name: 'Phân loại hàng' }))[0]

  it('chọn trong danh mục và gửi đúng tên, bỏ mục cờ giao hàng', async () => {
    const user = userEvent.setup()
    openReport('/inventory/reports/KB07')
    await waitFor(() => expect(apiGet.mock.calls.some(([url]) => url === '/api/item-groups')).toBe(true))
    expect(await box()).toHaveTextContent('Phân loại hàng: Tất cả')
    await user.click(await box())
    const names = (await screen.findAllByRole('option')).map((option) => option.textContent)
    expect(names).toEqual(['Phân loại hàng: Tất cả', 'Nhãn', 'NL Hữu cơ', 'Thùng'])
    await user.click(screen.getByRole('option', { name: 'Thùng' }))
    await waitFor(() => expect(lastParams()).toMatchObject({ item_group: 'Thùng' }))
  })

  it('mở đường dẫn cũ: tên khác hoa thường chọn đúng mục, tên lạ vẫn giữ và vẫn gửi', async () => {
    openReport(`/inventory/reports/KB07?item_group=${encodeURIComponent('nhãn')}`)
    await waitFor(async () => expect(await box()).toHaveTextContent(/^Nhãn$/))
    expect(lastParams()).toMatchObject({ item_group: 'nhãn' })
    cleanup()
    openReport(`/inventory/reports/KB07?item_group=${encodeURIComponent('Tên cũ')}`)
    expect(await box()).toHaveTextContent(/^Tên cũ$/)
    expect(lastParams()).toMatchObject({ item_group: 'Tên cũ' })
  })

  it('thiếu quyền đọc danh mục hay lỗi mạng thì còn ô gõ chữ để vẫn lọc được', async () => {
    permissions.itemGroupRead = false
    openReport('/inventory/reports/KB07?item_group=Thùng')
    expect((await screen.findAllByRole('textbox', { name: 'Phân loại hàng' }))[0]).toHaveValue('Thùng')
    expect(apiGet.mock.calls.some(([url]) => url === '/api/item-groups')).toBe(false)
    cleanup()
    permissions.itemGroupRead = true
    openReport('/inventory/reports/KB07', () => Promise.reject(new Error('mạng')))
    expect((await screen.findAllByRole('textbox', { name: 'Phân loại hàng' })).length).toBeGreaterThan(0)
  })
})

describe('Sổ giao dịch lọc đúng một lô (tham số ẩn lot_id)', () => {
  const LOT_REPORTS: StockReportMeta[] = [
    {
      code: 'KB02',
      title: 'Sổ giao dịch',
      filters: [
        { key: 'date_from', label: 'Từ ngày', type: 'date_from', required: true, default: '2026-12-01' },
        { key: 'date_to', label: 'Đến ngày', type: 'date_to', required: true, default: '2026-12-31' },
        { key: 'q', label: 'Tìm', type: 'text' },
        { key: 'product_id', label: 'Mã hàng', type: 'product' },
        { key: 'lot_no', label: 'Số lô', type: 'text' },
      ],
    },
  ]

  function routeLotApi() {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/reports') return Promise.resolve({ items: LOT_REPORTS })
      if (url.startsWith('/api/stock/reports/')) return Promise.resolve(LEDGER_RESULT)
      return Promise.resolve({ items: [], total: 0 })
    })
  }

  const lastLedgerParams = () =>
    (apiGet.mock.calls.filter(([url]) => url === '/api/stock/reports/KB02').at(-1)?.[1] as { params: Record<string, unknown> })
      ?.params

  it('sends lot_id with the view and with the Excel export', async () => {
    routeLotApi()
    downloadFile.mockResolvedValue(undefined)
    renderAt('/inventory/ledger?product_id=41&lot_no=L-05&lot_id=7&date_from=2026-11-20')

    await screen.findByRole('link', { name: 'PN2612-00005' })
    expect(lastLedgerParams()).toEqual({
      date_from: '2026-11-20', product_id: 41, lot_no: 'L-05', lot_id: 7, page: 1, page_size: 50,
    })
    fireEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(downloadFile).toHaveBeenCalledTimes(1))
    expect(downloadFile.mock.calls[0][2]).toMatchObject({ lot_no: 'L-05', lot_id: 7 })
  })

  it('drops a broken lot_id instead of sending it for a 400', async () => {
    routeLotApi()
    renderAt('/inventory/ledger?lot_no=L-05&lot_id=abc')
    await screen.findByRole('link', { name: 'PN2612-00005' })
    expect(lastLedgerParams()).not.toHaveProperty('lot_id')
  })

  it('forgets lot_id once the lot number box changes or the filters are cleared', async () => {
    routeLotApi()
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    const wrapper = ({ children }: { children: ReactNode }) => (
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={['/inventory/ledger?lot_no=L-05&lot_id=7']}>{children}</MemoryRouter>
      </QueryClientProvider>
    )
    const { result } = renderHook(() => useStockReportView('KB02'), { wrapper })
    await waitFor(() => expect(lastLedgerParams()).toMatchObject({ lot_id: 7 }))
    expect(result.current.filtering).toBe(true)

    act(() => result.current.changeFilters({ lot_no: 'L-06' }))
    await waitFor(() => expect(lastLedgerParams()).toMatchObject({ lot_no: 'L-06' }))
    expect(lastLedgerParams()).not.toHaveProperty('lot_id')
  })
})
