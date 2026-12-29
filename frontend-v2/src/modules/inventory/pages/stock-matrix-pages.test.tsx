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
  StockItemMovesPage,
  StockItemOrdersPage,
  TotalMatrixExpand,
  TotalMatrixResult,
} from '../types/stock-matrix'
import { StockLookupRedirect } from '../components/stock-lookup-redirect'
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
    //  Kho con máy tạo của Đang vận chuyển mang số; phiếu bên dưới chỉ là chi tiết (lượt rà vòng 2, M1).
    { site_id: 9, site_name: 'Đang vận chuyển', site_kind: 'transit', sub_id: 91, sub_name: 'Hàng đang đi đường', sub_kind: 0, qty: 1000 },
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
  can_see_value: true,
}

/** Bảng phiếu: mới nhất trước (plan 261229 mục 5), máy chủ xếp, giao diện không tự đảo. */
const MOVES: StockItemMovesPage = {
  items: [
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
    { date: '2026-12-03', doc_id: 208, doc_code: 'PNK00208', reason: 'Mua hàng', sub_label: 'Bao bì', in_qty: 2000, balance_qty: 6580, in_value: 5900000 },
  ],
  total: 2,
  opening_qty: 4580,
  opening_value: 13511000,
}

const ORDERS: StockItemOrdersPage = {
  items: [
    { po_id: 530, po_code: 'DMH00530', supplier_name: 'NCC bao bì A', ordered_qty: 10000, received_qty: 0, remaining_qty: 10000, receipts: [] },
  ],
  total: 1,
  visible: true,
}

const NO_LOTS = { items: [], total: 0, lot_count: 0, no_lot_qty: 0, total_qty: 0 }

function routeApi(overrides: Record<string, unknown> = {}) {
  apiGet.mockImplementation((url: string) => {
    for (const [suffix, body] of Object.entries(overrides)) if (suffix.startsWith('/') && url.endsWith(suffix)) return Promise.resolve(body)
    if (url.endsWith('/purchase-orders')) return Promise.resolve(ORDERS)
    if (url.endsWith('/moves')) return Promise.resolve(MOVES)
    if (url.endsWith('/lots') && url.startsWith('/api/stock/items/')) return Promise.resolve(NO_LOTS)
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

/** Đường chi tiết mã trả lỗi HTTP `status` (dạng lỗi axios), các đường khác trả rỗng. */
function rejectItem(status: number) {
  apiGet.mockImplementation((url: string) =>
    url.startsWith('/api/stock/items/')
      ? Promise.reject(Object.assign(new Error(String(status)), { response: { status } }))
      : Promise.resolve({ items: [], total: 0 }),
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

describe('Total stock page (screen 3)', () => {
  it('renders one column per physical site, no column for system sites, plus defect quantity and value columns', async () => {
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

  it('hides the value column and money tiles without stock_value.read', async () => {
    granted.delete('stock_value.read')
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
    expect(document.querySelector('[data-kpi="value"]')).toBeNull()
    expect(document.querySelector('[data-kpi="defect"]')).toBeNull()
  })

  it('hides money when the server reports can_see_value=false even with the permission', async () => {
    routeApi({ '/api/stock/total-matrix': { ...MATRIX, can_see_value: false } })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
  })

  it('expands a row by code and brand, shows sub-warehouse and transit lines, and collapses on a second click', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await user.click(await screen.findByRole('button', { name: 'Mở CHA0012' }))
    expect(await screen.findByText('Dego CT › Dùng được 8.400 · Lỗi 150')).toBeInTheDocument()
    expect(screen.getByText('Đang vận chuyển › Hàng đang đi đường 1.000')).toBeInTheDocument()
    expect(screen.getByText(/└ PCK00041 Dego CT → Agri, xuất 10\/12 \(1\.000\)/)).toBeInTheDocument()
    expect(screen.queryByText(/^Vận chuyển ›/)).not.toBeInTheDocument()
    expect(lastParams('/api/stock/total-matrix/expand')).toEqual({ product_code: 'CHA0012', brand_id: 3 })
    await user.click(screen.getByRole('button', { name: 'Đóng CHA0012' }))
    await waitFor(() => expect(screen.queryByText('Dego CT › Dùng được 8.400 · Lỗi 150')).not.toBeInTheDocument())
  })

  it('marks late transit docs and sends only_late when the over-7-days box is ticked', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('11 ngày')).toBeInTheDocument()
    expect(screen.getByText('2 ngày')).toBeInTheDocument()
    await user.click(screen.getByRole('checkbox', { name: 'Chỉ quá 7 ngày' }))
    await waitFor(() => expect(lastParams('/api/stock/transit-docs')).toMatchObject({ late_days: 7, only_late: 1 }))
  })

  it('sends company_id (including 0) to both the stock table and the transit table', async () => {
    renderAt('/inventory/total?company_id=0', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(lastParams('/api/stock/total-matrix')).toMatchObject({ company_id: 0 })
    expect(lastParams('/api/stock/transit-docs')).toMatchObject({ company_id: 0 })
  })

  //  Lượt rà C1: dòng hàng dùng chung mở ra số của mọi thương hiệu, và bỏ qua ô lọc Công ty.
  it('expands a shared-brand row with brand_id=0 and the company filter', async () => {
    const user = userEvent.setup()
    routeApi({
      '/api/stock/total-matrix': { ...MATRIX, items: [{ ...MATRIX.items[0], brand_id: null, brand_name: '' }] },
    })
    renderAt('/inventory/total?company_id=4', <TotalStockPage />, '/inventory/total')
    await user.click(await screen.findByRole('button', { name: 'Mở CHA0012' }))
    await waitFor(() =>
      expect(lastParams('/api/stock/total-matrix/expand')).toEqual({ product_code: 'CHA0012', brand_id: 0, company_id: 4 }),
    )
  })

  it('sorts by the total column descending first', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    await user.click(within(screen.getByRole('columnheader', { name: /^Kho tổng/ })).getByText('Kho tổng'))
    await waitFor(() => expect(lastParams('/api/stock/total-matrix')).toMatchObject({ sort_by: 'total_qty', sort_dir: 'desc' }))
  })

  it('sorts by name ascending first and by a site column descending first (plan 261229 0.3, 5.2)', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    await user.click(within(screen.getByRole('columnheader', { name: /^Tên hàng/ })).getByText('Tên hàng'))
    await waitFor(() => expect(lastParams('/api/stock/total-matrix')).toMatchObject({ sort_by: 'product_name', sort_dir: 'asc' }))
    await user.click(within(screen.getByRole('columnheader', { name: /^Lỗi/ })).getByText('Lỗi (số lượng)'))
    await waitFor(() => expect(lastParams('/api/stock/total-matrix')).toMatchObject({ sort_by: 'defect_qty', sort_dir: 'desc' }))
  })

  it('does not send a money sort key from the URL without stock_value.read', async () => {
    granted.delete('stock_value.read')
    renderAt('/inventory/total?sort_by=total_value&sort_dir=desc', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(lastParams('/api/stock/total-matrix')).not.toHaveProperty('sort_by')
  })

  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 2): Kho tổng bỏ ô lọc loại kho con. Đường dẫn cũ còn `sub_kind` thì bỏ,
  //  không lọc ngầm một thứ người dùng không còn thấy trên màn.
  it('drops an old sub_kind from the URL instead of filtering silently', async () => {
    renderAt('/inventory/total?sub_kind=4', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(lastParams('/api/stock/total-matrix')).not.toHaveProperty('sub_kind')
    expect(screen.queryByRole('columnheader', { name: /Giữ hộ/ })).not.toBeInTheDocument()
  })

  it('sends Loại mã (including 0, unclassified) and Phân loại from the URL', async () => {
    renderAt('/inventory/total?item_role=0&item_group=Nh%C3%A3n', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(lastParams('/api/stock/total-matrix')).toMatchObject({ item_role: 0, item_group: 'Nhãn' })
  })

  it('has no held column without the held filter', async () => {
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByRole('columnheader', { name: /Giữ hộ/ })).not.toBeInTheDocument()
  })

  it('sends site_id to the transit table and shows the direction column when a site is picked', async () => {
    routeApi({
      '/api/stock/transit-docs': {
        items: [{ ...TRANSIT.items[0], direction: 'out' }, { ...TRANSIT.items[1], direction: 'in' }],
        total: 2,
      },
    })
    renderAt('/inventory/total?site_id=1', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('Chuyển đi')).toBeInTheDocument()
    expect(screen.getByText('Chuyển tới')).toBeInTheDocument()
    expect(lastParams('/api/stock/transit-docs')).toMatchObject({ site_id: 1 })
  })

  it('sends short=1 and returns to page 1 when only-short is ticked', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    await user.click(screen.getByRole('checkbox', { name: 'Chỉ mã thiếu' }))
    await waitFor(() => expect(lastParams('/api/stock/total-matrix')).toMatchObject({ short: 1, page: 1 }))
  })

  it('shows an empty message when the total warehouse has no stock', async () => {
    routeApi({ '/api/stock/total-matrix': { sites: [], items: [], total: 0, kpi: undefined } })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('Chưa có tồn nào.')).toBeInTheDocument()
  })
})

//  bao-CR-810 cụm b (D13): máy chủ trả `scope_message` khi người xem chỉ có phạm vi *của mình* mà chưa được giao kho nào.
describe('Not-assigned notice from the server (scope_message)', () => {
  const NOTICE = 'Chưa được giao kho nào. Liên hệ quản lý kho để được giao.'

  it('replaces the empty total-stock table with the server sentence, not an error', async () => {
    routeApi({
      '/api/stock/total-matrix': { sites: [], items: [], total: 0, kpi: undefined, scope_message: 'Chưa được giao kho nào' },
    })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText(NOTICE)).toBeInTheDocument()
    expect(screen.queryByText('Chưa có tồn nào.')).not.toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('keeps the server sentence on the lookup page even while filtering', async () => {
    routeApi({ '/api/stock/lookup': { items: [], total: 0, scope_message: 'Chưa được giao kho nào' } })
    renderAt('/inventory/lookup?short=1', <StockLookupPage />, '/inventory/lookup')
    expect(await screen.findByText(NOTICE)).toBeInTheDocument()
    expect(screen.queryByText('Không có mã nào khớp bộ lọc.')).not.toBeInTheDocument()
  })

  it('shows nothing extra when the server sends null (does not infer it from an empty table)', async () => {
    granted = new Set(['stock.read'])
    routeApi({ '/api/stock/total-matrix': { sites: [], items: [], total: 0, kpi: undefined, scope_message: null } })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('Chưa có tồn nào.')).toBeInTheDocument()
    expect(screen.queryByText(/Chưa được giao kho nào/)).not.toBeInTheDocument()
  })

  it('shows the sentence as a status line on the item page', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, scope_message: 'Chưa được giao kho nào' } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, '/inventory/items/:productCode')
    expect(await screen.findByRole('status')).toHaveTextContent(NOTICE)
  })
})

describe('Stock lookup page (screen 8)', () => {
  it('shows a sortable Nhập gần nhất column right after the total, with a dash when empty', async () => {
    const user = userEvent.setup()
    routeApi({
      '/api/stock/lookup': {
        sites: [],
        total: 2,
        items: [
          { product_id: 7, product_code: 'CHA0012', product_name: 'Chai A', total_qty: 10, last_in_date: '2026-12-20' },
          { product_id: 8, product_code: 'NAP0001', product_name: 'Nắp B', total_qty: 5, last_in_date: null },
        ],
      },
    })
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await screen.findByText('20/12/2026')
    const headers = screen.getAllByRole('columnheader').map((cell) => cell.textContent?.trim() ?? '')
    const total = headers.findIndex((text) => text.startsWith('Kho tổng'))
    expect(headers[total + 1]).toMatch(/^Nhập gần nhất/)
    expect(within(screen.getByText('Nắp B').closest('tr')!).getByText('—')).toBeInTheDocument()
    await user.click(within(screen.getByRole('columnheader', { name: /^Nhập gần nhất/ })).getByText('Nhập gần nhất'))
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ sort_by: 'last_in_date', sort_dir: 'desc' }))
  })

  it('sends the last receipt date range of the Tồn kho screen (plan 261229 0.3, 5.3)', async () => {
    renderAt('/inventory/lookup?last_in_from=2026-12-01&last_in_to=2026-12-29', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() =>
      expect(lastParams('/api/stock/lookup')).toMatchObject({ last_in_from: '2026-12-01', last_in_to: '2026-12-29' }),
    )
  })

  it('defaults to one row per item and switches to mode=sub, keeping it in the URL', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    await user.click(screen.getByRole('radio', { name: 'Theo kho' }))
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'sub', page: 1 }))
    expect(screen.getByTestId('location')).toHaveTextContent('mode=sub')
  })

  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 2): ba cách xem riêng một ngăn thay ô lọc *Loại kho con*. Một lần bấm
  //  phải ghi cả `mode` và `sub_kind` trong một lượt; hai hàm đặt liền nhau thì lượt sau đè lượt trước.
  it('switches to the defect bin view in one URL write and back to the item view without sub_kind', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    await user.click(screen.getByRole('radio', { name: 'Chỉ Lỗi' }))
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'sub', sub_kind: 3 }))
    expect(screen.getByRole('radio', { name: 'Chỉ Lỗi' })).toHaveAttribute('aria-checked', 'true')
    await user.click(screen.getByRole('radio', { name: 'Theo mã' }))
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    expect(lastParams('/api/stock/lookup')).not.toHaveProperty('sub_kind')
    expect(screen.getByTestId('location')).not.toHaveTextContent('sub_kind')
  })

  it('in sub mode names the bin of each row and links port rows to the total scope, site rows to their site', async () => {
    renderAt('/inventory/lookup?mode=sub', <StockLookupPage />, '/inventory/lookup')
    //  Cột Ngăn: kho vật lý ghi theo loại ngăn, kho hệ thống ghi tên ngăn của nó.
    expect(await screen.findByText('Hàng về cảng')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /^Ngăn/ })).toBeInTheDocument()
    expect(screen.getByText('Giữ hộ')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'KH0007' })).toHaveAttribute('href', '/inventory/items/KH0007?site_id=2')
    expect(screen.getByRole('link', { name: 'NL0060' })).toHaveAttribute('href', '/inventory/items/NL0060')
    expect(screen.getByRole('link', { name: 'PNK00224' })).toHaveAttribute('href', '/inventory/docs/224')
  })

  //  Từ 14/12 máy chủ áp *Chỉ mã thiếu* / *Chỉ mã có lỗi* ở cách xem kho con và đếm đúng mã dưới mức.
  it('in sub mode keeps the item flags and shortage tile and sends short and defect', async () => {
    renderAt('/inventory/lookup?mode=sub&short=1&defect=1', <StockLookupPage />, '/inventory/lookup')
    await screen.findByText('Hàng về cảng')
    expect(screen.getByRole('checkbox', { name: 'Chỉ mã thiếu' })).toBeChecked()
    expect(screen.getByRole('checkbox', { name: 'Chỉ mã có lỗi' })).toBeChecked()
    expect(document.querySelector('[data-kpi="short"]')).not.toBeNull()
    expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'sub', short: 1, defect: 1 })
  })

  it('opens the held bin view from the URL and keeps the shortage tile', async () => {
    renderAt('/inventory/lookup?mode=sub&sub_kind=4', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'sub', sub_kind: 4 }))
    expect(screen.getByRole('radio', { name: 'Chỉ Giữ hộ' })).toHaveAttribute('aria-checked', 'true')
    expect(document.querySelector('[data-kpi="short"]')).not.toBeNull()
  })

  it('drops an old sub_kind in the item view instead of filtering silently', async () => {
    renderAt('/inventory/lookup?sub_kind=4', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    expect(lastParams('/api/stock/lookup')).not.toHaveProperty('sub_kind')
    expect(screen.getByRole('radio', { name: 'Theo mã' })).toHaveAttribute('aria-checked', 'true')
  })


  it('hides the average cost and value columns without stock_value.read', async () => {
    granted.delete('stock_value.read')
    renderAt('/inventory/lookup?mode=sub', <StockLookupPage />, '/inventory/lookup')
    await screen.findByText('Hàng về cảng')
    expect(screen.queryByRole('columnheader', { name: /Giá bình quân/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /^Giá trị/ })).not.toBeInTheDocument()
  })
})

describe('Stock item page (screen 7)', () => {
  const ROUTE = '/inventory/items/:productCode'

  it('sends the site_id from the URL and shows subs, period money, internal moves and purchase orders', async () => {
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Số lượng ở Dego Cần Thơ và các ngăn riêng')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: { site_id: 1, with_moves: 0, with_orders: 0 } })
    expect(screen.getByText('Thiếu so với mức tối thiểu 10.000')).toBeInTheDocument()
    expect(screen.getByTestId('period-card')).toHaveTextContent('25.222.500')
    expect(screen.getByText('Tồn đầu kỳ')).toBeInTheDocument()
    expect(screen.getAllByText('nội bộ', { selector: 'span' })).toHaveLength(2)
    const po = screen.getByTestId('po-card')
    expect(within(po).getByRole('link', { name: 'DMH00530' })).toHaveAttribute('href', '/procurement/purchase-orders/530')
    expect(within(po).getByText('chưa nhận')).toBeInTheDocument()
  })

  //  S-VE (soát dev 22/12): đơn đã đóng phải nói vì sao *Còn về* là 0; hàng nhận trước khi có sổ kho không được ghi *chưa nhận*.
  it('labels closed purchase orders and goods received without a stock document', async () => {
    const order = { ...ORDERS.items[0], po_code: 'DMH00531', po_id: 531, po_item_id: 9002 }
    routeApi({
      '/purchase-orders': {
        total: 5,
        items: [
          { ...ORDERS.items[0], po_item_id: 9001 },
          { ...order, received_qty: 9000, remaining_qty: 0, closed_label: 'Hoàn thành' },
          { ...order, po_code: 'DMH00532', po_item_id: 9003, received_qty: 0, remaining_qty: 60, remaining_elsewhere_qty: 40 },
          { ...order, po_code: 'DMH00533', po_item_id: 9004, unit_name: 'Thùng', ordered_qty: 12, received_qty: 0, remaining_qty: 11, remaining_stock_qty: null },
          { ...order, po_code: 'DMH00534', po_item_id: 9005, unit_name: 'Thùng', ordered_qty: 14, received_qty: 0, remaining_qty: 13, remaining_stock_qty: 312 },
        ],
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const po = await screen.findByTestId('po-card')
    expect(within(po).getAllByText('Hoàn thành')).toHaveLength(1)
    expect(within(po).getByText('đã nhận, chưa có phiếu kho')).toBeInTheDocument()
    expect(within(po).getAllByText('chưa nhận')).toHaveLength(4)
    //  Đơn đặt theo Thùng: ghi rõ đơn vị, kèm số theo đơn vị tồn; chưa có quy cách thì nói *chưa quy đổi*.
    expect(within(po).getByText('11 Thùng').parentElement).toHaveTextContent('chưa quy đổi')
    expect(within(po).getByText('13 Thùng').parentElement).toHaveTextContent(/= 312 /)
    expect(within(po).getAllByText(/về kho khác/)).toHaveLength(1)
    expect(within(po).getByText('40 về kho khác')).toBeInTheDocument()
  })

  it('treats a missing site_id as the total scope and links each site name to that site', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, site: null } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('link', { name: 'Dego Cần Thơ' })).toHaveAttribute('href', '/inventory/items/CHA0012?site_id=1')
    expect(screen.getByText('Số lượng ở các kho')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: { with_moves: 0, with_orders: 0 } })
  })

  it('switches the viewed site with the shared typed filter, also back to the total scope (LOC-KHO)', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const scope = await screen.findByRole('combobox', { name: 'Đang xem tại' })
    await waitFor(() => expect(scope).toHaveTextContent('Dego Cần Thơ'))
    await user.click(scope)
    await user.type(screen.getByPlaceholderText('Tìm tên kho, mã kho…'), 'agri')
    await user.click(screen.getByRole('button', { name: /^Agrifuture/ }))
    await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent('site_id=2'))
    await user.click(screen.getByRole('combobox', { name: 'Đang xem tại' }))
    await user.click(screen.getByRole('button', { name: 'Kho tổng (mọi kho)' }))
    await waitFor(() => expect(screen.getByTestId('location')).not.toHaveTextContent('site_id'))
  })

  //  Agent 4 (b2e5539ad): dòng chỉ đổi giá trị tách khỏi Nhập vào / Xuất ra sang `adjust_value` (có dấu); thiếu dòng
  //  *Điều chỉnh giá trị* thì đầu kỳ + nhập - xuất không ra cuối kỳ và người đọc tưởng số sai.
  it.each([
    [-1500000, '-1.500.000'],
    [250000, '+250.000'],
    [0, '0'],
    [null, '0'],
  ])('shows signed value adjustment %s and expense outside stock value', async (adjust, text) => {
    routeApi({ '/api/stock/items/': { ...ITEM, period: { ...ITEM.period, adjust_value: adjust, expense_value: 42000 } } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('period-card')
    const value = (label: string) => within(card).getByText(label).nextElementSibling
    expect(value('Điều chỉnh giá trị')).toHaveTextContent(new RegExp(`^${text.replace('+', '\\+')}$`))
    expect(value('Vào chi phí')).toHaveTextContent('42.000 (không tính vào giá trị tồn)')
  })

  //  M1 rà 22/12: phiếu hủy trừ vào cột của phiếu gốc nên hủy phiếu của kỳ trước làm cột âm; bản cũ ghép cứng dấu ra *+-475.000*.
  it.each([
    [902500, 475000, '+902.500', '-475.000'],
    [-475000, 0, '-475.000', '0'],
    [0, -190000, '0', '+190.000'],
    [null, null, '0', '0'],
  ])('signs stock in %s and stock out %s by the real number', async (inValue, outValue, inText, outText) => {
    routeApi({ '/api/stock/items/': { ...ITEM, period: { ...ITEM.period, in_value: inValue, out_value: outValue } } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('period-card')
    expect(within(card).getByText('Nhập vào').nextElementSibling?.textContent).toBe(inText)
    expect(within(card).getByText('Xuất ra').nextElementSibling?.textContent).toBe(outText)
  })

  it('shows zero adjustment and expense when an older server omits both keys', async () => {
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('period-card')
    expect(within(card).getByText('Điều chỉnh giá trị').nextElementSibling).toHaveTextContent(/^0$/)
    expect(within(card).getByText('Vào chi phí').nextElementSibling).toHaveTextContent('0 (không tính vào giá trị tồn)')
  })

  it('hides the period and purchase order blocks and money columns when the server returns null', async () => {
    granted.delete('stock_value.read')
    routeApi({ '/api/stock/items/': { ...ITEM, period: null, can_see_value: false }, '/purchase-orders': { items: [], total: 0, visible: false } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    await screen.findByText('Số lượng ở Dego Cần Thơ và các ngăn riêng')
    expect(screen.queryByTestId('period-card')).not.toBeInTheDocument()
    expect(screen.queryByTestId('po-card')).not.toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Tiền nhập/ })).not.toBeInTheDocument()
    expect(document.querySelector('[data-kpi="value"]')).toBeNull()
  })

  it('hides purchase orders without payment_request.read even if the server returns them', async () => {
    granted.delete('payment_request.read')
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByTestId('period-card')).toBeInTheDocument()
    expect(screen.queryByTestId('po-card')).not.toBeInTheDocument()
  })

  it('shows the brand next to a sub-warehouse that holds two brands', async () => {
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

  it('treats a malformed site_id as the total scope', async () => {
    renderAt('/inventory/items/CHA0012?site_id=abc', <StockItemPage />, ROUTE)
    await screen.findByRole('heading', { name: /CHA0012/ })
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: { with_moves: 0, with_orders: 0 } }))
  })

  it('reports an unknown code on 404 without breaking the page', async () => {
    rejectItem(404)
    renderAt('/inventory/items/KHONGCO', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Không thấy mã KHONGCO trong danh mục sản phẩm/)).toBeInTheDocument()
  })

  //  Lượt rà N2: trước đây mọi lỗi đều ghi *Mã có thể không tồn tại* và mất ô chọn kỳ.
  it('keeps the period picker and offers to clear it when the server rejects the period with 400', async () => {
    const user = userEvent.setup()
    rejectItem(400)
    renderAt('/inventory/items/CHA0012?date_from=2027-01-01', <StockItemPage />, ROUTE)
    const box = await screen.findByTestId('item-error')
    expect(box).toHaveTextContent('Không tải được số của mã CHA0012')
    expect(box).not.toHaveTextContent('Không thấy mã')
    await user.click(within(box).getByRole('button', { name: 'Bỏ chọn kỳ' }))
    await waitFor(() => expect(screen.getByTestId('location')).not.toHaveTextContent('date_from'))
  })

  it('offers the total scope when the site in the URL no longer exists (404 with site_id)', async () => {
    const user = userEvent.setup()
    rejectItem(404)
    renderAt('/inventory/items/CHA0012?site_id=99', <StockItemPage />, ROUTE)
    await user.click(await screen.findByRole('button', { name: 'Xem mã này tại Kho tổng' }))
    await waitFor(() => expect(screen.getByTestId('location')).not.toHaveTextContent('site_id'))
  })

  it('sends company_id 0 from the URL', async () => {
    renderAt('/inventory/items/CHA0012?company_id=0', <StockItemPage />, ROUTE)
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/items/CHA0012', { params: { company_id: 0, with_moves: 0, with_orders: 0 } }),
    )
  })

  //  Lượt rà N3: hướng lấy từ `direction` của máy chủ (lọc theo id kho), không so tên kho vì hai kho có thể trùng tên.
  it('labels transit lines by the server direction, not by comparing site names', async () => {
    routeApi({
      '/api/stock/items/': {
        ...ITEM,
        site: { id: 2, name: 'Agrifuture' },
        transit: [
          { doc_id: 41, doc_code: 'PCK00041', from_name: 'Dego CT', to_name: 'Agrifuture', shipped_at: '2026-12-10', qty: 1000, direction: 'in' },
          //  Kho đến trùng tên kho đang xem nhưng máy chủ báo chuyển đi: tin máy chủ.
          { doc_id: 42, doc_code: 'PCK00042', from_name: 'Agrifuture', to_name: 'Agrifuture', qty: 50, direction: 'out' },
        ],
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=2', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Đang chuyển tới: 1.000/)).toBeInTheDocument()
    expect(screen.getByText(/từ Dego CT/)).toBeInTheDocument()
    expect(screen.getByText(/Đang chuyển đi: 50/)).toBeInTheDocument()
  })

  it.each([null, 0])('labels a sub-warehouse with sub_kind %s as Chưa xếp loại', async (subKind) => {
    routeApi({
      '/api/stock/items/': {
        ...ITEM,
        subs: [{ site_id: 1, sub_id: 19, sub_name: 'Kho cũ', sub_kind: subKind, qty: 70 }],
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Chưa xếp loại')).toBeInTheDocument()
    expect(screen.queryByText('0', { selector: '[data-slot="badge"]' })).not.toBeInTheDocument()
  })
})

describe('Stock item page (screen 7), round 2', () => {
  const ROUTE = '/inventory/items/:productCode'

  //  Lượt rà vòng 2, M1: trước đây phiếu đang chuyển thêm một dòng mang số, cộng cột ra lệch với dòng Kho tổng.
  it('shows transit docs in the total scope as uncounted detail rows under the in-transit sub row', async () => {
    routeApi({
      '/api/stock/items/': {
        ...ITEM,
        site: null,
        subs: [
          ...(ITEM.subs ?? []),
          { site_id: 9, site_name: 'Đang vận chuyển', site_kind: 'transit', sub_id: 91, sub_name: 'Hàng đang đi đường', sub_kind: 0, qty: 1000 },
        ],
        transit: [{ doc_id: 41, doc_code: 'PCK00041', from_name: 'Dego CT', to_name: 'Agri', shipped_at: '2026-12-10', qty: 1000 }],
      },
    })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const detail = await screen.findByTestId('transit-detail')
    expect(detail).toHaveTextContent('PCK00041 Dego CT → Agri')
    expect(detail).toHaveTextContent('(1.000)')
    expect(screen.getAllByTestId('transit-detail')).toHaveLength(1)
    //  Chỉ một nhãn *Đang vận chuyển* (của dòng kho con), không có dòng phiếu mang nhãn riêng.
    expect(screen.getAllByText('Hàng đang đi đường')).toHaveLength(1)
  })

  it('reports a 404 at the total scope in a single sentence', async () => {
    rejectItem(404)
    renderAt('/inventory/items/KHONGCO', <StockItemPage />, ROUTE)
    const box = await screen.findByTestId('item-error')
    expect(box).toHaveTextContent(/^Không thấy mã KHONGCO trong danh mục sản phẩm\.$/)
  })

  it('shows Đủ, not Chưa đặt mức, for a zero minimum', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, kpi: { ...ITEM.kpi, min_qty: 0, short_qty: 0 } } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Mức tối thiểu 0')).toBeInTheDocument()
    expect(screen.queryByText('Chưa đặt mức tối thiểu')).not.toBeInTheDocument()
  })

  it('says đang vận chuyển, not đang đi, in the total quantity tile', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, site: null, kpi: { ...ITEM.kpi, transit_qty: 1000 } } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Kho tổng \(.*đang vận chuyển 1\.000\)/)).toBeInTheDocument()
    expect(screen.queryByText(/đang đi/)).not.toBeInTheDocument()
  })
})

describe('Screens 3, 7, 8 against doc 05 v0.3', () => {
  const ROUTE = '/inventory/items/:productCode'

  //  A1 chốt 14/12: 20 cột kho thì phải cuộn ngang, nên Mã + Tên hàng ghim trái, Kho tổng ghim phải.
  it('screen 3 pins code and name on the left and Kho tổng as the last, sticky column', async () => {
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    const stockTable = screen.getAllByRole('table')[0]
    const headers = within(stockTable).getAllByRole('columnheader')
    const total = headers.at(-1) as HTMLElement
    expect(total).toHaveTextContent(/^Kho tổng/)
    expect(total.className).toMatch(/sticky/)
    const name = headers.find((h) => /^Tên hàng/.test(h.textContent ?? '')) as HTMLElement
    expect(name.className).toMatch(/sticky/)
  })

  it('screen 3 shows the Danh mục kho / KHOTONG breadcrumb and no Excel button', async () => {
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.getByRole('link', { name: 'Danh mục kho' })).toHaveAttribute('href', '/inventory/warehouses')
    expect(screen.getByText('KHOTONG')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).not.toBeInTheDocument()
  })

  //  A1 chốt sau lần soát 14/12: đường mảnh cùng nguồn với mục menu đang sáng (*Tồn kho*).
  it('screen 7 breadcrumb starts at Tồn kho and adds the site at a site scope', async () => {
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('link', { name: 'Dego Cần Thơ' })).toHaveAttribute('href', '/inventory/warehouses/1')
    expect(screen.getByRole('link', { name: 'Tồn kho' })).toHaveAttribute('href', '/inventory/lookup')
  })

  it('screen 7 at the total scope shows Tồn kho / code', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, site: null } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('link', { name: 'Tồn kho' })).toHaveAttribute('href', '/inventory/lookup')
    expect(screen.queryByRole('link', { name: 'Danh mục kho' })).not.toBeInTheDocument()
  })

  //  Lần soát trên localhost 14/12 (dữ liệu xếp ba cấp).
  it('screen 7 offers Lập phiếu only at a physical site', async () => {
    granted.add('stock_doc.create')
    routeApi({ '/api/stock/items/': { ...ITEM, site: null } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    await screen.findByText('Số lượng ở các kho')
    expect(screen.queryByRole('button', { name: /Lập phiếu/ })).not.toBeInTheDocument()
  })

  it('screen 7 shows Lập phiếu at a physical site', async () => {
    granted.add('stock_doc.create')
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('button', { name: /Lập phiếu/ })).toBeInTheDocument()
  })

  it('screen 7 leaves zero money cells blank and writes 0, not -0, for an empty out total', async () => {
    routeApi({
      '/api/stock/items/': { ...ITEM, period: { ...ITEM.period, out_value: 0 } },
      '/moves': {
        items: [{ date: '2026-12-11', doc_id: 37, doc_code: 'PN00037', reason: 'Nhập khác', in_qty: 10, balance_qty: 10, in_value: 10000, out_value: 0, balance_value: 10000 }],
        total: 1,
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const row = (await screen.findByRole('link', { name: 'PN00037' })).closest('tr') as HTMLElement
    expect(within(row).queryByText('0')).not.toBeInTheDocument()
    expect(screen.queryByText('-0')).not.toBeInTheDocument()
  })

  it('screen 7 writes 0 in the balance column when the opening stock is 0', async () => {
    routeApi({ '/moves': { items: [], total: 0, opening_qty: 0 } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const opening = (await screen.findByText('Tồn đầu kỳ')).closest('tr') as HTMLElement
    expect(within(opening).getByText('0')).toBeInTheDocument()
  })

  it('screen 7 explains what moves the period value at a site and at the total scope', async () => {
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Xuất ra gồm xuất cho sản xuất, chuyển đi kho khác và đưa sang Chờ hủy/)).toBeInTheDocument()
  })

  it('screen 7 at the total scope says transfers do not change the total value', async () => {
    routeApi({ '/api/stock/items/': { ...ITEM, site: null } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Chuyển giữa các kho và sang Đang vận chuyển không làm đổi giá trị kho tổng/)).toBeInTheDocument()
  })

  it('screen 7 says Không có phiếu nào trong kỳ này when the period has no moves', async () => {
    routeApi({ '/moves': { items: [], total: 0, opening_qty: 4580 } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Không có phiếu nào trong kỳ này.')).toBeInTheDocument()
  })

  it('screen 8 shows the held column only while filtering by held', async () => {
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lastParams('/api/stock/lookup')).toMatchObject({ mode: 'item' }))
    expect(screen.queryByRole('columnheader', { name: /Giữ hộ/ })).not.toBeInTheDocument()
  })
})

describe('Stock item page (screen 7), paging (plan 261229 mục 5)', () => {
  const ROUTE = '/inventory/items/:productCode'
  const MOVES_URL = '/api/stock/items/CHA0012/moves'
  const calls = (url: string) => apiGet.mock.calls.filter(([u]) => u === url).length
  const movesTable = async () => (await screen.findByRole('link', { name: 'PCK00039' })).closest('table') as HTMLElement

  it('asks for 10 rows, newest first, and shows the range instead of older / newer buttons', async () => {
    routeApi({ '/moves': { ...MOVES, total: 25 } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('dòng · 1–10 trong 25 dòng phiếu')).toBeInTheDocument()
    expect(lastParams(MOVES_URL)).toEqual({ site_id: 1, page: 1, page_size: 10 })
    const links = within(await movesTable()).getAllByRole('link').map((el) => el.textContent)
    expect(links).toEqual(['PCK00039', 'PNK00208'])
    expect(screen.queryByRole('button', { name: /Xem cũ hơn|Xem mới hơn/ })).not.toBeInTheDocument()
  })

  it('reloads only the document table when the page changes, and shows Tồn đầu kỳ on the last page only', async () => {
    const user = userEvent.setup()
    routeApi({ '/moves': { ...MOVES, total: 25 } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    await screen.findByText('dòng · 1–10 trong 25 dòng phiếu')
    expect(screen.queryByText('Tồn đầu kỳ')).not.toBeInTheDocument()
    const before = [calls('/api/stock/items/CHA0012'), calls('/api/stock/items/CHA0012/lots')]
    await user.click(screen.getByRole('button', { name: 'Trang 3' }))
    await waitFor(() => expect(lastParams(MOVES_URL)).toMatchObject({ page: 3 }))
    expect(await screen.findByText('dòng · 21–25 trong 25 dòng phiếu')).toBeInTheDocument()
    const rows = within(await movesTable()).getAllByRole('row')
    expect(rows.at(-1)).toHaveTextContent('Tồn đầu kỳ')
    expect(rows.at(-1)).toHaveTextContent('4.580')
    expect([calls('/api/stock/items/CHA0012'), calls('/api/stock/items/CHA0012/lots')]).toEqual(before)
  })

  it('returns to page 1 when a filter changes', async () => {
    const user = userEvent.setup()
    routeApi({ '/moves': { ...MOVES, total: 25 }, '/api/system/companies': { items: [] } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    await screen.findByText('dòng · 1–10 trong 25 dòng phiếu')
    await user.click(screen.getByRole('button', { name: 'Trang 2' }))
    await waitFor(() => expect(lastParams(MOVES_URL)).toMatchObject({ page: 2 }))
    await user.click(screen.getByRole('combobox', { name: 'Thương hiệu' }))
    await user.click(await screen.findByRole('option', { name: 'Chưa có thương hiệu' }))
    await waitFor(() => expect(lastParams(MOVES_URL)).toEqual({ site_id: 1, brand_id: 0, page: 1, page_size: 10 }))
    //  Không có lượt nào hỏi trang 2 của bộ lọc mới.
    expect(apiGet.mock.calls.some(([u, o]) => u === MOVES_URL && o.params.brand_id === 0 && o.params.page === 2)).toBe(false)
  })

  it('shows the opening row without money permission', async () => {
    granted.delete('stock_value.read')
    routeApi({
      '/api/stock/items/': { ...ITEM, period: null, can_see_value: false },
      '/moves': { ...MOVES, opening_value: null },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Tồn đầu kỳ')).toBeInTheDocument()
  })

  it('puts Tồn đầu kỳ first when oldest first, and drops it with a note when sorted by another column', async () => {
    routeApi({ '/moves': { ...MOVES, total: 25 } })
    const { unmount } = renderAt('/inventory/items/CHA0012?moves.sort_by=date&moves.sort_dir=asc', <StockItemPage />, ROUTE)
    expect(within(await movesTable()).getAllByRole('row')[1]).toHaveTextContent('Tồn đầu kỳ')
    expect(lastParams(MOVES_URL)).toEqual({ sort: 'date', page: 1, page_size: 10 })
    unmount()
    routeApi()
    renderAt('/inventory/items/CHA0012?moves.sort_by=out_qty&moves.sort_dir=desc', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Tồn sau tính theo thứ tự ngày.')).toBeInTheDocument()
    expect(lastParams(MOVES_URL)).toMatchObject({ sort: '-out_qty' })
    expect(screen.queryByText('Tồn đầu kỳ')).not.toBeInTheDocument()
  })

  it('ignores an unknown sort column from the URL instead of sending it', async () => {
    renderAt('/inventory/items/CHA0012?moves.sort_by=balance_qty', <StockItemPage />, ROUTE)
    await screen.findByText('Tồn đầu kỳ')
    expect(lastParams(MOVES_URL)).toEqual({ page: 1, page_size: 10 })
  })

  it('sorts the bin table over every page and cycles back to the server order', async () => {
    const user = userEvent.setup()
    const subs = Array.from({ length: 12 }, (_, i) => ({ site_id: 1, site_name: 'Dego Cần Thơ', sub_id: 100 + i, sub_name: `Ngăn ${i + 1}`, sub_kind: 1, qty: i === 11 ? 999 : i + 1 }))
    routeApi({ '/api/stock/items/': { ...ITEM, subs } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const head = await screen.findByRole('button', { name: 'Số lượng' })
    const first = () => within(head.closest('table') as HTMLElement).getAllByRole('row')[1]
    await user.click(head)
    expect(first()).toHaveTextContent('Ngăn 12')
    await user.click(head)
    expect(first()).toHaveTextContent('Ngăn 1Dùng được')
    await user.click(screen.getByRole('button', { name: 'Trang 2' }))
    expect(first()).toHaveTextContent('Ngăn 11')
    await user.click(head)
    expect(first()).toHaveTextContent('Ngăn 1')
  })

  //  L-4 (A1 chốt 29/12): Tồn sau không gồm Chờ hủy, Giữ hộ; dòng ở hai ngăn đó vẫn hiện, chữ xám.
  it('marks a move in the scrap or held bin as not counted, others stay as usual', async () => {
    routeApi({
      '/moves': {
        items: [
          { id: 2, date: '2026-12-20', doc_id: 9, doc_code: 'PC00009', reason: 'Chuyển chờ hủy', sub_label: 'Chờ hủy', in_qty: 5, balance_qty: 45, counted: false },
          { id: 1, date: '2026-12-20', doc_id: 9, doc_code: 'PC00009', reason: 'Chuyển chờ hủy', sub_label: 'Dùng được', out_qty: 5, balance_qty: 45, counted: true },
        ],
        total: 2,
        opening_qty: 50,
      },
    })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const mark = await screen.findByText('không tính vào tồn', { selector: 'span' })
    expect(mark.closest('tr')).toHaveTextContent('Chờ hủy')
    expect(screen.getAllByText('không tính vào tồn', { selector: 'span' })).toHaveLength(1)
    expect(within(mark.closest('tr') as HTMLElement).getByText('+5')).toHaveClass('text-muted-foreground')
    expect(screen.getByText('-5')).toHaveClass('text-red-700')
    expect(screen.getByText(/không gồm ngăn Chờ hủy, Giữ hộ/)).toBeInTheDocument()
  })

  it('has no paging bar at all when a table has 10 rows or fewer', async () => {
    routeApi({ '/moves': { ...MOVES, total: 10 } })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    await screen.findByText('Tồn đầu kỳ')
    expect(screen.queryByRole('button', { name: 'Trang sau' })).not.toBeInTheDocument()
    expect(screen.queryByText(/trong 10 dòng phiếu/)).not.toBeInTheDocument()
  })

  it('pages the bin table on screen and keeps the whole total on every page', async () => {
    const user = userEvent.setup()
    const subs = Array.from({ length: 23 }, (_, i) => ({
      site_id: 1 + Math.floor(i / 12),
      site_name: i < 12 ? 'Dego Cần Thơ' : 'Agrifuture',
      sub_id: 100 + i,
      sub_name: `Ngăn ${i + 1}`,
      sub_kind: 1,
      qty: 10,
    }))
    routeApi({ '/api/stock/items/': { ...ITEM, site: null, subs, kpi: { ...ITEM.kpi, qty: 230 } } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const card = (await screen.findByText('Số lượng ở các kho')).parentElement as HTMLElement
    expect(await within(card).findByText('Ngăn 10')).toBeInTheDocument()
    expect(within(card).queryByText('Ngăn 11')).not.toBeInTheDocument()
    await user.click(within(card).getByRole('button', { name: 'Trang 2' }))
    //  Kho bắt đầu từ trang trước vẫn ghi lại tên ở đầu trang sau.
    expect(within(card).getByText('Ngăn 11').closest('tr')).toHaveTextContent('Dego Cần Thơ')
    expect(within(card).getByText('230')).toBeInTheDocument()
    expect(within(card).getByText('dòng · 11–20 trong 23 dòng')).toBeInTheDocument()
  })

  it('asks the server for one page of purchase orders, sorted over the whole list', async () => {
    const user = userEvent.setup()
    const url = '/api/stock/items/CHA0012/purchase-orders'
    routeApi({ '/purchase-orders': { ...ORDERS, total: 12 } })
    renderAt('/inventory/items/CHA0012?site_id=1&company_id=2&brand_id=3&date_from=2026-12-01', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('po-card')
    //  ĐMH không có thương hiệu kho, và không theo kỳ của bảng phiếu.
    expect(lastParams(url)).toEqual({ site_id: 1, company_id: 2, page: 1, page_size: 10 })
    await user.click(within(card).getByRole('button', { name: 'Trang 2' }))
    await waitFor(() => expect(lastParams(url)).toMatchObject({ page: 2 }))
    await user.click(within(screen.getByTestId('po-card')).getByText('Ngày đặt', { selector: 'th span' }))
    await waitFor(() => expect(lastParams(url)).toMatchObject({ page: 1, sort: '-order_date' }))
    expect(screen.getByTestId('po-card')).toBeInTheDocument()
  })

  it('filters purchase orders by order date from the URL and keeps the card when nothing matches', async () => {
    routeApi({ '/purchase-orders': { items: [], total: 0, visible: true } })
    renderAt('/inventory/items/CHA0012?po_from=2026-01-01&po_to=2026-01-31', <StockItemPage />, ROUTE)
    expect(await screen.findByText('Không có đơn mua hàng nào đặt trong khoảng ngày này.')).toBeInTheDocument()
    expect(lastParams('/api/stock/items/CHA0012/purchase-orders')).toMatchObject({ date_from: '2026-01-01', date_to: '2026-01-31' })
    //  Khoảng ngày của ĐMH không lọc bảng phiếu.
    expect(lastParams(MOVES_URL)).not.toHaveProperty('date_from')
  })

  it('hides the purchase order card for an item without any order', async () => {
    routeApi({ '/purchase-orders': { items: [], total: 0, visible: true } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    await screen.findByText('Tồn đầu kỳ')
    expect(screen.queryByTestId('po-card')).not.toBeInTheDocument()
  })
})

describe('Stock item page (screen 7), lots of the item (plan 261229 mục 3.3)', () => {
  const ROUTE = '/inventory/items/:productCode'
  const LOTS_URL = '/api/stock/items/CHA0012/lots'
  const LOTS = {
    items: [
      { lot_id: 12, lot_no: 'DEMO-L01', supplier: { id: 9, name: 'Nhà A' }, exp_date: '2099-01-10', warehouse: { id: 11, name: 'Dego Cần Thơ' }, qty: '297' },
      { lot_id: 12, lot_no: 'DEMO-L01', supplier: { id: 9, name: 'Nhà A' }, exp_date: '2099-01-10', warehouse: { id: 21, name: 'Agrifuture' }, qty: '3' },
      { lot_id: 13, lot_no: 'DEMO-L02', supplier: null, exp_date: null, warehouse: { id: 11, name: 'Dego Cần Thơ' }, qty: '50' },
    ],
    total: 3,
    lot_count: 2,
    no_lot_qty: '8200',
    total_qty: '8550',
  }

  it('lists the lots with the page filters, the lot-less part and a total equal to the stock of the item', async () => {
    routeApi({ '/lots': LOTS })
    renderAt('/inventory/items/CHA0012?site_id=1&company_id=2&brand_id=3&date_from=2026-12-01', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-lots')
    expect(await within(card).findByText('2 lô còn hàng')).toBeInTheDocument()
    //  Tồn hiện tại: theo kho, công ty, thương hiệu, không theo kỳ.
    expect(lastParams(LOTS_URL)).toEqual({ site_id: 1, company_id: 2, brand_id: 3, page: 1, page_size: 10 })
    const rows = within(card).getAllByRole('row')
    expect(rows.at(-2)).toHaveTextContent('Chưa ghi lô8.200')
    expect(rows.at(-1)).toHaveTextContent('Tổng8.550')
    expect(within(card).getByText('DEMO-L02').closest('tr')).toHaveTextContent('DEMO-L02Chưa ghiChưa ghiDego Cần Thơ50')
  })

  it('opens the lot when its row is clicked', async () => {
    const user = userEvent.setup()
    routeApi({ '/lots': LOTS })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-lots')
    const link = (await within(card).findAllByRole('link', { name: 'DEMO-L01' }))[0]
    expect(link).toHaveAttribute('href', '/inventory/lots/12')
    await user.click(within(card).getByText('50'))
    expect(screen.queryByTestId('item-lots')).not.toBeInTheDocument()
  })

  it('sends the chosen sort and goes back to page 1', async () => {
    const user = userEvent.setup()
    routeApi({ '/lots': { ...LOTS, total: 14 } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-lots')
    await user.click(await within(card).findByRole('button', { name: 'Trang 2' }))
    await waitFor(() => expect(lastParams(LOTS_URL)).toMatchObject({ page: 2 }))
    await user.click(await within(card).findByRole('button', { name: 'Tồn' }))
    await waitFor(() => expect(lastParams(LOTS_URL)).toEqual({ sort: '-qty', page: 1, page_size: 10 }))
  })

  it('says the item has no lot, with the stock that has none', async () => {
    routeApi({ '/lots': { items: [], total: 0, lot_count: 0, no_lot_qty: '8550', total_qty: '8550' } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    expect(await screen.findByText(/Mã này chưa ghi lô nào\. Tồn 8\.550 Cái đều chưa ghi lô\./)).toBeInTheDocument()
  })

  it('keeps the total over every page and reports a failed load inside the card only', async () => {
    routeApi({ '/lots': { ...LOTS, total: 14 } })
    renderAt('/inventory/items/CHA0012', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-lots')
    expect(await within(card).findByText('dòng · 1–10 trong 14 dòng')).toBeInTheDocument()
    expect(within(card).getAllByRole('row').at(-1)).toHaveTextContent('Tổng (mọi trang)8.550')
  })
})

describe('Common minimum and hidden incoming (A1, 14/12)', () => {
  const ROUTE = '/inventory/items/:productCode'
  const row = MATRIX.items[0]

  it('screen 3 marks a common minimum and shows — with a hint instead of 0 when incoming is hidden', async () => {
    routeApi({
      '/api/stock/total-matrix': {
        ...MATRIX,
        can_see_incoming: false,
        items: [{ ...row, min_qty: 12000, level_common: true, incoming_qty: null }],
      },
    })
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('(mức chung)')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /cần quyền xem ĐMH/ })).toBeInTheDocument()
    expect(screen.getByTitle('cần quyền xem ĐMH')).toHaveTextContent('—')
  })

  it('screen 3 keeps the plain header and no common mark by default', async () => {
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await screen.findByText('Chai PET 500ml trong')
    expect(screen.queryByText('(mức chung)')).not.toBeInTheDocument()
    expect(screen.queryByTitle('cần quyền xem ĐMH')).not.toBeInTheDocument()
  })

  it('screen 3 and the item card tell the part ordered in a unit that cannot be converted yet', async () => {
    const incoming_unconverted = [{ unit_name: 'Thùng', qty: '10' }]
    routeApi({
      '/api/stock/total-matrix': { ...MATRIX, items: [{ ...row, incoming_qty: 100, incoming_unconverted }] },
      '/api/stock/items/': { ...ITEM, kpi: { ...ITEM.kpi, incoming_unconverted } },
    })
    const { unmount } = renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    expect(await screen.findByText('và 10 Thùng chưa quy đổi')).toBeInTheDocument()
    unmount()
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('ĐMH đang về kho này, và 10 Thùng chưa quy đổi')).toBeInTheDocument()
  })

  it('screen 8 item mode applies the same rules', async () => {
    routeApi({
      '/api/stock/lookup': {
        mode: 'item',
        items: [{ ...row, total_qty: 11550, min_qty: 12000, level_common: true, incoming_qty: null }],
        total: 1,
        can_see_incoming: false,
      },
    })
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    expect(await screen.findByText('(mức chung)')).toBeInTheDocument()
    expect(screen.getByTitle('cần quyền xem ĐMH')).toHaveTextContent('—')
  })

  it('screen 7 tiles show — for hidden incoming and mark a common minimum', async () => {
    routeApi({
      '/api/stock/items/': {
        ...ITEM,
        can_see_incoming: false,
        kpi: { ...ITEM.kpi, incoming_qty: null, level_common: true },
      },
    })
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByText('ĐMH đang về (cần quyền xem ĐMH)')).toBeInTheDocument()
    expect(screen.getByText('Thiếu so với mức tối thiểu 10.000 (mức chung)')).toBeInTheDocument()
  })
})

describe('Old production stock path', () => {
  //  Lượt rà phần C, gợi ý 1: chuyển hướng trước đây làm mất ô tìm `q`.
  it('redirects to the lookup page and keeps the search keyword only', async () => {
    render(
      <MemoryRouter initialEntries={['/inventory/production-stock?q=COC&warehouse_id=5']}>
        <Routes>
          <Route path="/inventory/production-stock" element={<StockLookupRedirect />} />
          <Route path="/inventory/lookup" element={<LocationProbe />} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/lookup\?q=COC$/)
  })

  //  bao-CR-810, 21/12/2026: màn Tồn kho theo Thu mua cũ đã gỡ; link cũ (chuông, dấu trang) sang màn 8, giữ `q`.
  it('redirects the old purchasing stock path to the lookup page, dropping its old filters', async () => {
    render(
      <MemoryRouter initialEntries={['/inventory/stock?q=%20CHA0012%20&company_id=2&qty_status=in_stock']}>
        <Routes>
          <Route path="/inventory/stock" element={<StockLookupRedirect />} />
          <Route path="/inventory/lookup" element={<LocationProbe />} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/lookup\?q=CHA0012$/)
  })

  it('lands on the bare lookup page when the old link had only blank keyword', async () => {
    render(
      <MemoryRouter initialEntries={['/inventory/stock?q=%20%20']}>
        <Routes>
          <Route path="/inventory/stock" element={<StockLookupRedirect />} />
          <Route path="/inventory/lookup" element={<LocationProbe />} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/lookup$/)
  })
})

describe('Transit docs table without action column (D16)', () => {
  it('has no Mở phiếu column; clicking the row opens the doc, the code stays a link for the keyboard', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '*')
    const code = await screen.findByRole('link', { name: 'PCK00041' })
    expect(screen.queryByRole('columnheader', { name: 'Mở phiếu' })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Mở phiếu' })).not.toBeInTheDocument()
    await user.click(within(code.closest('tr') as HTMLElement).getByText('Agri'))
    expect(screen.getByTestId('location')).toHaveTextContent('/inventory/docs/41')
  })
})

describe('Stock item page (screen 7), cancellation rows (L8)', () => {
  const ROUTE = '/inventory/items/:productCode'
  const withMoves = (moves: Array<Record<string, unknown>>) =>
    routeApi({ '/moves': { items: moves, total: moves.length } })
  const cancelRow = (over: Record<string, unknown> = {}) => ({
    date: '2026-12-12',
    doc_id: 52,
    doc_code: 'PN00052',
    reason: 'Hủy phiếu PN26-00001',
    is_reversal: true,
    reverses_doc_id: 37,
    out_qty: 10,
    balance_qty: 0,
    ...over,
  })

  it('shows the server label in grey italics and opens the original doc from it', async () => {
    withMoves([cancelRow()])
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const label = await screen.findByRole('link', { name: 'Hủy phiếu PN26-00001' })
    expect(label).toHaveClass('italic', 'text-muted-foreground')
    expect(label).toHaveAttribute('href', '/inventory/docs/37')
  })

  it('keeps the doc number opening the cancellation doc itself', async () => {
    withMoves([cancelRow()])
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('link', { name: 'PN00052' })).toHaveAttribute('href', '/inventory/docs/52')
  })

  it('shows the label as plain grey text when the server sends no original doc id', async () => {
    withMoves([cancelRow({ reverses_doc_id: undefined })])
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const label = await screen.findByText('Hủy phiếu PN26-00001')
    expect(label.closest('a')).toBeNull()
    expect(label).toHaveClass('italic')
  })

  it('leaves an ordinary row as plain text', async () => {
    withMoves([cancelRow({ reason: 'Nhập khác', is_reversal: false, reverses_doc_id: null, doc_code: 'PN00037', doc_id: 37 })])
    renderAt('/inventory/items/CHA0012?site_id=1', <StockItemPage />, ROUTE)
    const label = await screen.findByText('Nhập khác')
    expect(label.closest('a')).toBeNull()
    expect(label).not.toHaveClass('italic')
  })
})
