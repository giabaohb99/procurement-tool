import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type {
  LookupResult,
  LookupSubRow,
  StockItemDetail,
  TotalMatrixExpand,
  TotalMatrixResult,
} from '../types/stock-matrix'
import { StockItemPage } from './stock-item-page'
import { StockLookupPage } from './stock-lookup-page'
import { TotalStockPage } from './total-stock-page'

/**
 * Bài kiểm ba màn tồn (bao-CR-810 phần C) với dữ liệu giả theo schema máy chủ 35bb60a47 (`warehouse_schema.py`).
 * Mock ở `@/core/api`: mỗi đường trả một bản giả, bài đọc lại tham số đã gửi.
 */

const apiGet = vi.fn()
let granted = new Set<string>()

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
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

const MATRIX: TotalMatrixResult = {
  sites: [
    { id: 1, code: 'DEGOCT', name: 'Dego Cần Thơ', kind: 'site', counted: true },
    { id: 2, code: 'AGRI', name: 'Agrifuture', kind: 'site', counted: true },
    { id: 90, code: 'VC', name: 'Đang vận chuyển', kind: 'transit', counted: true },
    { id: 91, code: 'CANG', name: 'Kho cảng', kind: 'port', counted: true },
  ],
  items: [
    {
      product_id: 7,
      product_code: 'CHA0012',
      product_name: 'Chai PET 500ml trong',
      brand_id: 3,
      brand_name: 'DEGO',
      unit_name: 'Cái',
      by_site: { '1': '8550', '2': 2000 },
      transit_qty: 1000,
      port_qty: 0,
      total_qty: 11550,
      total_value: '34072500',
      defect_qty: 150,
      scrap_qty: 30,
      incoming_qty: 10000,
      min_qty: 12000,
      short_qty: 600,
    },
  ],
  total: 1,
  kpi: {
    items_in_stock: 298,
    total_value: '4120000000',
    defect_value: '180000000',
    defect_items: 12,
    short_items: 9,
    transit_docs: 3,
    transit_late_docs: 1,
  },
  can_see_value: true,
}

const EXPAND: TotalMatrixExpand = {
  subs: [
    { site_id: 1, site_name: 'Dego CT', sub_id: 11, sub_name: 'Bao bì', sub_kind: 1, qty: 8400 },
    { site_id: 1, site_name: 'Dego CT', sub_id: 13, sub_name: 'Lỗi', sub_kind: 3, qty: 150 },
  ],
  transit: [{ doc_id: 41, doc_code: 'PCK00041', from_name: 'Dego CT', to_name: 'Agri', shipped_at: '2026-12-10', qty: 1000 }],
}

const TRANSIT = {
  items: [
    { id: 41, code: 'PCK00041', from_name: 'Dego CT', to_name: 'Agri', shipped_at: '2026-12-10', item_count: 1, days: 2, is_late: false },
    { id: 35, code: 'PCK00035', from_name: 'Mekong', to_name: 'Dego CT', shipped_at: '2026-12-01', item_count: 4, days: 11, is_late: true },
  ],
  total: 2,
}

const LOOKUP_SUB: LookupResult<LookupSubRow> = {
  items: [
    {
      product_code: 'KH0007',
      product_name: 'Bao bì khách gửi gia công',
      brand_id: null,
      site_id: 2,
      site_name: 'Agrifuture',
      sub_id: 24,
      sub_name: 'Giữ hộ',
      sub_kind: 4,
      site_kind: 'site',
      qty: 5000,
      value: null,
    },
    {
      product_code: 'NL0060',
      product_name: 'Nguyên liệu nhập khẩu G',
      brand_id: 3,
      site_id: 91,
      site_name: 'Kho cảng',
      sub_id: 92,
      sub_name: 'Hàng về cảng',
      sub_kind: null,
      site_kind: 'port',
      qty: 2000,
      value: '150000000',
      last_in_date: '2026-12-09',
      last_in_doc_id: 224,
      last_in_doc_code: 'PNK00224',
    },
  ],
  total: 2,
  kpi: { items_in_stock: 2, total_value: '150000000', short_items: 0 },
  can_see_value: true,
}

const ITEM: StockItemDetail = {
  product: { code: 'CHA0012', name: 'Chai PET 500ml trong', brand_name: 'DEGO', group_name: 'Bao bì', unit_name: 'Cái' },
  site: { id: 1, name: 'Dego Cần Thơ' },
  sites: [
    { id: 1, name: 'Dego Cần Thơ' },
    { id: 2, name: 'Agrifuture' },
  ],
  kpi: { qty: 8550, usable_qty: 8400, defect_qty: 150, avg_cost: 2950, value: 25222500, min_qty: 10000, short_qty: 1600, incoming_qty: 10000 },
  subs: [
    { site_id: 1, site_name: 'Dego Cần Thơ', sub_id: 11, sub_name: 'Bao bì', sub_kind: 1, qty: 8400, value: 24780000 },
    { site_id: 1, site_name: 'Dego Cần Thơ', sub_id: 13, sub_name: 'Lỗi', sub_kind: 3, qty: 150, value: 442500 },
  ],
  transit: [],
  period: {
    date_from: '2026-12-01',
    date_to: '2026-12-12',
    opening_qty: 4580,
    opening_value: 13511000,
    in_value: 20650000,
    out_value: 8938500,
    closing_value: 25222500,
    scrap_value: 88500,
  },
  moves: [
    { date: '2026-12-03', doc_id: 208, doc_code: 'PNK00208', reason: 'Mua hàng', sub_label: 'Bao bì', in_qty: 2000, balance_qty: 6580, in_value: 5900000 },
    {
      date: '2026-12-08',
      doc_id: 239,
      doc_code: 'PCK00039',
      reason: 'Kiểm thấy lỗi',
      sub_label: 'Bao bì → Lỗi',
      in_qty: 180,
      out_qty: 180,
      balance_qty: 10380,
      in_value: 531000,
      out_value: 531000,
      internal: true,
    },
  ],
  moves_total: 2,
  purchase_orders: [
    { po_id: 530, po_code: 'DMH00530', supplier_name: 'NCC bao bì A', ordered_qty: 10000, received_qty: 0, remaining_qty: 10000, receipts: [] },
  ],
  can_see_value: true,
}

function routeApi(overrides: Record<string, unknown> = {}) {
  apiGet.mockImplementation((url: string) => {
    for (const [prefix, body] of Object.entries(overrides)) if (url.startsWith(prefix)) return Promise.resolve(body)
    if (url === '/api/stock/total-matrix/expand') return Promise.resolve(EXPAND)
    if (url === '/api/stock/total-matrix') return Promise.resolve(MATRIX)
    if (url === '/api/stock/transit-docs') return Promise.resolve(TRANSIT)
    if (url === '/api/stock/lookup') return Promise.resolve(LOOKUP_SUB)
    if (url.startsWith('/api/stock/items/')) return Promise.resolve(ITEM)
    return Promise.resolve({ items: [], total: 0 })
  })
}

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname + location.search}</div>
}

function renderAt(path: string, element: ReactNode, routePath: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path={routePath}
            element={
              <>
                {element}
                <LocationProbe />
              </>
            }
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

/** Tham số của lần gọi gần nhất tới `url`. */
function lastParams(url: string): Record<string, unknown> {
  const calls = apiGet.mock.calls.filter(([u]) => u === url)
  return (calls.at(-1)?.[1] as { params: Record<string, unknown> }).params
}

beforeEach(() => {
  apiGet.mockReset()
  granted = new Set([
    'stock.read',
    'stock_value.read',
    'company.read',
    'product.read',
    'stock_doc.read',
    'purchase_order.read',
    'payment_request.read',
  ])
  routeApi()
})

describe('Màn 3 Kho tổng', () => {
  it('mỗi kho vật lý một cột, kho hệ thống không thành cột kho, có cột Lỗi (số lượng) và Giá trị', async () => {
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('Chai PET 500ml trong')).toBeInTheDocument()
    expect(screen.getAllByText('Dego Cần Thơ').length).toBeGreaterThan(0)
    expect(screen.getByRole('columnheader', { name: /Agrifuture/ })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /Lỗi \(số lượng\)/ })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /^Giá trị/ })).toBeInTheDocument()
    expect(screen.getByText('34.072.500')).toBeInTheDocument()
    expect(screen.getByText('Thiếu 600')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'CHA0012' })).toHaveAttribute('href', '/inventory/items/CHA0012')
  })

  it('thiếu stock_value.read: không cột Giá trị, không ô tiền', async () => {
    granted.delete('stock_value.read')
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
    expect(document.querySelector('[data-kpi="value"]')).toBeNull()
    expect(document.querySelector('[data-kpi="defect"]')).toBeNull()
  })

  it('máy chủ báo can_see_value=false thì ẩn tiền dù có quyền', async () => {
    routeApi({ '/api/stock/total-matrix': { ...MATRIX, can_see_value: false } })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
  })

  it('bấm mũi tên mở dòng: gọi expand theo mã + thương hiệu, hiện kho con và phiếu đang chuyển; bấm lại thì đóng', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await user.click(await screen.findByRole('button', { name: 'Mở CHA0012' }))
    expect(await screen.findByText('Dego CT › Bao bì 8.400 · Lỗi 150')).toBeInTheDocument()
    expect(screen.getByText(/Vận chuyển › PCK00041 Dego CT → Agri/)).toBeInTheDocument()
    expect(lastParams('/api/stock/total-matrix/expand')).toEqual({ product_code: 'CHA0012', brand_id: 3 })
    await user.click(screen.getByRole('button', { name: 'Đóng CHA0012' }))
    await waitFor(() => expect(screen.queryByText('Dego CT › Bao bì 8.400 · Lỗi 150')).not.toBeInTheDocument())
  })

  it('bảng đang vận chuyển: phiếu quá hạn có nhãn đỏ; tích Chỉ quá 7 ngày thì gửi only_late', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('11 ngày')).toBeInTheDocument()
    expect(screen.getByText('2 ngày')).toBeInTheDocument()
    await user.click(screen.getByRole('checkbox', { name: 'Chỉ quá 7 ngày' }))
    await waitFor(() => expect(lastParams('/api/stock/transit-docs')).toMatchObject({ late_days: 7, only_late: 1 }))
  })

  it('lọc Công ty gửi company_id cho cả bảng tồn và bảng phiếu đang vận chuyển (công ty 0 vẫn gửi)', async () => {
    renderAt('/inventory/total?company_id=0', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(lastParams('/api/stock/total-matrix')).toMatchObject({ company_id: 0 })
    expect(lastParams('/api/stock/transit-docs')).toMatchObject({ company_id: 0 })
  })

  it('lọc Chỉ mã thiếu gửi short=1 và về trang 1', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    await user.click(screen.getByRole('checkbox', { name: 'Chỉ mã thiếu' }))
    await waitFor(() => expect(lastParams('/api/stock/total-matrix')).toMatchObject({ short: 1, page: 1 }))
  })

  it('kho tổng rỗng: báo rỗng, không vỡ', async () => {
    routeApi({ '/api/stock/total-matrix': { sites: [], items: [], total: 0, kpi: undefined } })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('Kho tổng chưa có mã nào còn hàng.')).toBeInTheDocument()
  })
})

describe('Màn 8 Tồn kho', () => {
  it('mặc định mỗi mã một dòng; bấm cách xem kho con thì gửi mode=sub và giữ trên đường dẫn', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    await user.click(screen.getByRole('radio', { name: 'Mỗi mã, mỗi kho con một dòng' }))
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'sub', page: 1 }))
    expect(screen.getByTestId('location')).toHaveTextContent('mode=sub')
  })

  it('cách xem kho con: Giữ hộ ghi không tính; dòng Kho cảng mở màn 7 tại Kho tổng; dòng kho vật lý mở đúng kho', async () => {
    renderAt('/inventory/lookup?mode=sub', <StockLookupPage />, '/inventory/lookup')
    expect(await screen.findByText('Giữ hộ, không tính')).toBeInTheDocument()
    expect(screen.getByText('Kho cảng, có tính')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'KH0007' })).toHaveAttribute('href', '/inventory/items/KH0007?site_id=2')
    expect(screen.getByRole('link', { name: 'NL0060' })).toHaveAttribute('href', '/inventory/items/NL0060')
    expect(screen.getByRole('link', { name: 'PNK00224' })).toHaveAttribute('href', '/inventory/docs/224')
  })

  it('thiếu stock_value.read: không cột Giá bình quân / Giá trị', async () => {
    granted.delete('stock_value.read')
    renderAt('/inventory/lookup?mode=sub', <StockLookupPage />, '/inventory/lookup')
    await screen.findByText('Giữ hộ, không tính')
    expect(screen.queryByRole('columnheader', { name: /Giá bình quân/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
  })
})

describe('Màn 7 Chi tiết một mã', () => {
  const ROUTE = '/inventory/items/:productCode'

  it('gửi site_id của đường dẫn; hiện kho con, tiền trong kỳ, dòng nội bộ, khối ĐMH', async () => {
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Số lượng ở các kho con của Dego Cần Thơ')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: { site_id: 1 } })
    expect(screen.getByText('Thiếu so với mức tối thiểu 10.000')).toBeInTheDocument()
    expect(screen.getByTestId('period-card')).toHaveTextContent('25.222.500')
    expect(screen.getByText('Tồn đầu kỳ')).toBeInTheDocument()
    expect(screen.getAllByText('nội bộ', { selector: 'span' })).toHaveLength(2)
    const po = screen.getByTestId('po-card')
    expect(within(po).getByRole('link', { name: 'DMH00530' })).toHaveAttribute('href', '/procurement/purchase-orders/530')
    expect(within(po).getByText('chưa nhận')).toBeInTheDocument()
  })

  it('không site_id là Kho tổng: không gửi site_id, tiêu đề bảng số theo kho', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, site: null } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('link', { name: 'Dego Cần Thơ' })).toHaveAttribute('href', '/inventory/items/CHA0012?site_id=1')
    expect(screen.getByText('Số lượng ở các kho')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: {} })
  })

  it('máy chủ trả period và purchase_orders null (thiếu quyền tiền): ẩn hai khối, không cột tiền', async () => {
    granted.delete('stock_value.read')
    routeApi({ '/api/stock/items/': { ...ITEM, period: null, purchase_orders: null, can_see_value: false } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    await screen.findByText('Số lượng ở các kho con của Dego Cần Thơ')
    expect(screen.queryByTestId('period-card')).not.toBeInTheDocument()
    expect(screen.queryByTestId('po-card')).not.toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Tiền nhập/ })).not.toBeInTheDocument()
    expect(document.querySelector('[data-kpi="value"]')).toBeNull()
  })

  it('có quyền tiền nhưng thiếu quyền ĐMH hoặc thanh toán: ẩn khối ĐMH dù máy chủ có trả', async () => {
    granted.delete('payment_request.read')
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByTestId('period-card')).toBeInTheDocument()
    expect(screen.queryByTestId('po-card')).not.toBeInTheDocument()
  })

  it('kho con có hai thương hiệu ra hai dòng, ghi kèm thương hiệu', async () => {
    routeApi({
      '/api/stock/items/': {
        ...ITEM,
        subs: [
          { site_id: 1, sub_id: 11, sub_name: 'Bao bì', sub_kind: 1, brand_id: 3, brand_name: 'DEGO', qty: 8000 },
          { site_id: 1, sub_id: 11, sub_name: 'Bao bì', sub_kind: 1, brand_id: 4, brand_name: 'IDA', qty: 400 },
        ],
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('· IDA')).toBeInTheDocument()
    expect(screen.getByText('· DEGO')).toBeInTheDocument()
  })

  it('site_id hỏng trên đường dẫn thì coi là Kho tổng', async () => {
    renderAt('/inventory/items/CHA0012?site_id=abc', <StockItemPage />, ROUTE)
    await screen.findByRole('heading', { name: /CHA0012/ })
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: {} }))
  })

  it('mã không tồn tại: báo lỗi, không vỡ màn', async () => {
    apiGet.mockImplementation((url: string) =>
      url.startsWith('/api/stock/items/') ? Promise.reject(new Error('404')) : Promise.resolve({ items: [], total: 0 }),
    )
    renderAt('/inventory/items/KHONGCO', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Không tải được mã KHONGCO/)).toBeInTheDocument()
  })
})
