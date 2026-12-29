import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { LookupItemRow, StockItemDetail } from '../types/stock-matrix'
import type { StockSerialRow } from '../types/stock-serial'
import { StockSerialsRedirect } from '../components/stock-serials-redirect'
import { StockItemPage } from './stock-item-page'
import { StockLookupPage } from './stock-lookup-page'
import { TotalStockPage } from './total-stock-page'

/**
 * Tìm theo số seri ở ô tìm màn Tồn kho, Kho tổng và ô Thương hiệu ở chi tiết mã (bao-CR-810, plan
 * `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` bản 0.2 mục 2). Máy chủ khớp seri và gắn cờ `matched_serial`; giao diện
 * chỉ mở chi tiết mã khi còn đúng một dòng có cờ đó. Mock ở `@/core/api`.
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

function stockRow(over: Partial<LookupItemRow> = {}): LookupItemRow {
  return {
    product_id: 5,
    product_code: 'HH00005',
    product_name: 'Hàng demo',
    brand_id: 3,
    brand_name: 'ICARE',
    unit_name: 'Chai',
    total_qty: 10,
    ...over,
  } as LookupItemRow
}

const ITEM = {
  product: { code: 'HH00005', name: 'Hàng demo', unit_name: 'Chai' },
  site: null,
  sites: [{ id: 1, name: 'Kho Lab Dego' }],
  kpi: { qty: 10, usable_qty: 10 },
  subs: [],
  transit: [],
  period: null,
  moves: [],
  can_see_value: true,
} as unknown as StockItemDetail

function serialRow(over: Partial<StockSerialRow> = {}): StockSerialRow {
  return {
    id: 4,
    serial_no: 'DEMO-IT004',
    product_id: 5,
    product_code: 'HH00005',
    product_name: 'Hàng demo',
    lot_id: null,
    lot_no: null,
    status: 1,
    status_label: 'Trong kho',
    company_id: 1,
    warehouse_id: 10,
    warehouse_name: 'Dùng được',
    warehouse_kind: 1,
    site_name: 'Kho Lab Dego',
    last_doc_id: 69,
    last_doc_code: 'PN00069',
    last_doc_date: '2026-12-22',
    last_partner_name: null,
    ...over,
  }
}

/** Mã có seri: đủ các khóa S2, S3, S5 theo máy chủ 22bc5b6c8. */
const SERIAL_ITEM = {
  ...ITEM,
  product: { id: 5, code: 'HH00005', name: 'Hàng demo', unit_name: 'Chai' },
  has_serials: true,
  kpi: { qty: 247, usable_qty: 247, serial_in_stock_qty: 7, serial_left_qty: 3 },
  subs: [
    {
      site_id: 1,
      site_name: 'Kho Lab Dego',
      sub_id: 10,
      sub_name: 'Dùng được',
      sub_kind: 1,
      site_kind: 'site',
      qty: 240,
      serial_qty: 7,
      serial_ranges: { ranges: ['IT004 → IT010'], more: 0 },
    },
    { site_id: 1, site_name: 'Kho Lab Dego', sub_id: 13, sub_name: 'Lỗi', sub_kind: 3, site_kind: 'site', qty: 7, serial_qty: 0 },
  ],
  moves: [
    {
      date: '2026-12-22',
      doc_id: 69,
      doc_line_id: 690,
      doc_code: 'PN00069',
      reason: 'Mua hàng',
      in_qty: 20,
      balance_qty: 247,
      serial_ranges: { ranges: ['IT001 → IT010'], more: 5 },
    },
  ],
} as unknown as StockItemDetail

/** Dữ liệu từng đường; bài nào cần khác thì gán lại trước khi dựng màn. */
let item: StockItemDetail = ITEM
let serials: StockSerialRow[] = []

/** Bảng Tồn kho, Kho tổng trả `rows` khi có chuỗi tìm, rỗng khi không; chi tiết mã trả `item`; sổ seri trả `serials`. */
function routeApi(rows: LookupItemRow[], total = rows.length) {
  apiGet.mockImplementation((url: string, options?: { params?: Record<string, unknown> }) => {
    if (url === '/api/stock/lookup' || url === '/api/stock/total-matrix') {
      return Promise.resolve(options?.params?.q ? { items: rows, total, sites: [] } : { items: [], total: 0, sites: [] })
    }
    if (url === '/api/stock/serials') return Promise.resolve({ items: serials, total: serials.length })
    if (url === '/api/stock/docs/69') {
      return Promise.resolve({ id: 69, code: 'PN00069', lines: [{ id: 690, serial_nos: ['IT001', 'IT002', 'IT015'] }] })
    }
    if (url.endsWith('/purchase-orders')) return Promise.resolve({ items: [], total: 0, visible: false })
    if (url.endsWith('/lots')) return Promise.resolve({ items: [], total: 0, lot_count: 0, no_lot_qty: 0, total_qty: 0 })
    if (url.endsWith('/moves')) {
      return Promise.resolve({ items: item.moves ?? [], total: item.moves?.length ?? 0, opening_qty: options?.params?.serial ? null : 227 })
    }
    if (url.startsWith('/api/stock/items/')) return Promise.resolve(item)
    return Promise.resolve({ items: [], total: 0 })
  })
}

function serialCalls() {
  return apiGet.mock.calls.filter(([url]) => url === '/api/stock/serials')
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
          <Route path={routePath} element={element} />
          <Route path="*" element={null} />
        </Routes>
        <LocationProbe />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

const location = () => screen.getByTestId('location')
const searchBox = () => screen.getByRole('textbox', { name: 'Tìm kiếm' })

function lookupCalledWith(q: string) {
  return apiGet.mock.calls.some(([url, options]) => url === '/api/stock/lookup' && options?.params?.q === q)
}

beforeEach(() => {
  apiGet.mockReset()
  item = ITEM
  serials = []
  granted = new Set(['stock.read', 'stock_doc.read', 'product.read', 'company.read'])
  routeApi([stockRow({ matched_serial: true })])
})

describe('Search by serial number on the stock pages (plan 261223 v0.2 section 2)', () => {
  it('names serial numbers in the search hint', () => {
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    expect(searchBox()).toHaveAttribute('placeholder', 'Tìm mã, tên hàng, số seri...')
  })

  it('opens the item with the serial brand when one row matched by serial is left', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'DEMO-IT004')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004'))
  })

  it('sends brand_id=0 for a serial without brand', async () => {
    routeApi([stockRow({ matched_serial: true, brand_id: null })])
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'DEMO-SN005')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/items/HH00005?brand_id=0&serial=DEMO-SN005'))
  })

  it('does not open the item when one row is left by code or name', async () => {
    routeApi([stockRow()])
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'HH00005')
    await waitFor(() => expect(lookupCalledWith('HH00005')).toBe(true))
    expect(await screen.findByText('HH00005')).toBeInTheDocument()
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/lookup?q=HH00005'))
  })

  it('stays on the table when a serial matches rows of several items or brands', async () => {
    routeApi([stockRow({ matched_serial: true }), stockRow({ matched_serial: true, product_code: 'NAP0070' })])
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'DEMO-IT004')
    await waitFor(() => expect(lookupCalledWith('DEMO-IT004')).toBe(true))
    expect(await screen.findByText('NAP0070')).toBeInTheDocument()
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/lookup?q=DEMO-IT004'))
  })

  it('stays on the table when the server reports more rows than the page holds', async () => {
    routeApi([stockRow({ matched_serial: true })], 2)
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'DEMO-IT004')
    await waitFor(() => expect(lookupCalledWith('DEMO-IT004')).toBe(true))
    expect(await screen.findByText('HH00005')).toBeInTheDocument()
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/lookup?q=DEMO-IT004'))
  })

  //  Bấm Quay lại từ chi tiết mã: đường dẫn còn `q` là số seri. Tự nhảy lần nữa thì người dùng không quay lại được bảng.
  it('does not jump again when the page opens with the serial already in the URL', async () => {
    renderAt('/inventory/lookup?q=DEMO-IT004', <StockLookupPage />, '/inventory/lookup')
    await waitFor(() => expect(lookupCalledWith('DEMO-IT004')).toBe(true))
    expect(await screen.findByText('HH00005')).toBeInTheDocument()
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/lookup?q=DEMO-IT004'))
  })

  //  Soát dev b99b1dfe0: quay lại bảng, xóa ô rồi quét lại đúng seri cũ thì vẫn phải mở.
  it('opens again when the box is cleared and the same serial is scanned', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/lookup?q=DEMO-IT004', <StockLookupPage />, '/inventory/lookup')
    expect(await screen.findByText('HH00005')).toBeInTheDocument()
    await user.clear(searchBox())
    await waitFor(() => expect(location()).toHaveTextContent(/^\/inventory\/lookup$/))
    await user.type(searchBox(), 'DEMO-IT004')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004'))
  })

  it('works the same on the total stock page', async () => {
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await user.type(searchBox(), 'DEMO-IT004')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004'))
  })
})

describe('Item page brand filter (plan 261223 v0.2 section 2)', () => {
  const ROUTE = '/inventory/items/:productCode'

  it('sends brand_id 0 (no brand) to the item and the flow block, and names it on the filter', async () => {
    renderAt('/inventory/items/HH00005?brand_id=0', <StockItemPage />, ROUTE)
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/HH00005', { params: { brand_id: 0, with_moves: 0, with_orders: 0 } }))
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith(
        '/api/stock/items/HH00005/flow',
        expect.objectContaining({ params: expect.objectContaining({ brand_id: 0 }) }),
      ),
    )
    expect(screen.getByRole('combobox', { name: 'Thương hiệu' })).toHaveTextContent('Chưa có thương hiệu')
  })

  it('keeps a brand id that is not in the catalog visible on the filter', async () => {
    renderAt('/inventory/items/HH00005?brand_id=42', <StockItemPage />, ROUTE)
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/HH00005', { params: { brand_id: 42, with_moves: 0, with_orders: 0 } }))
    expect(screen.getByRole('combobox', { name: 'Thương hiệu' })).toHaveTextContent('Thương hiệu 42')
  })

  it('treats a malformed brand_id as every brand', async () => {
    renderAt('/inventory/items/HH00005?brand_id=abc', <StockItemPage />, ROUTE)
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/HH00005', { params: { with_moves: 0, with_orders: 0 } }))
    expect(screen.getByRole('combobox', { name: 'Thương hiệu' })).toHaveTextContent('Mọi thương hiệu')
  })
})

describe('Serial that left the warehouse leaves the stock table empty (plan 261223 R3)', () => {
  it('says the serial has left and links to the item page of that serial', async () => {
    routeApi([])
    serials = [serialRow({ serial_no: 'DEMO-IT001', status: 2, status_label: 'Đã ra khỏi kho', warehouse_id: null })]
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'demo-it001')
    const notice = await screen.findByTestId('left-serial-notice')
    expect(notice).toHaveTextContent('Seri demo-it001 đã ra khỏi kho.')
    expect(within(notice).getByRole('link', { name: 'Xem seri ở trang mã HH00005' })).toHaveAttribute(
      'href',
      '/inventory/items/HH00005?serial=DEMO-IT001',
    )
    expect(serialCalls().at(-1)?.[1]).toMatchObject({ params: { q: 'demo-it001', status: 2 } })
  })

  //  N4 rà 24/12: seri do nhà cung cấp đặt có thể đã ra ở hai mã; bản cũ chỉ lấy dòng đầu.
  it('links every item the left serial belongs to', async () => {
    routeApi([])
    serials = [
      serialRow({ serial_no: 'DEMO-IT001', status: 2, status_label: 'Đã ra khỏi kho', warehouse_id: null }),
      serialRow({ id: 5, serial_no: 'DEMO-IT001', product_id: 6, product_code: 'HH00006', status: 2, status_label: 'Đã ra khỏi kho', warehouse_id: null }),
    ]
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'DEMO-IT001')
    const notice = await screen.findByTestId('left-serial-notice')
    expect(within(notice).getByRole('link', { name: 'Xem seri ở trang mã HH00005' })).toBeInTheDocument()
    expect(within(notice).getByRole('link', { name: 'Xem seri ở trang mã HH00006' })).toHaveAttribute(
      'href',
      '/inventory/items/HH00006?serial=DEMO-IT001',
    )
  })

  it('says nothing when only a longer serial starts with the text', async () => {
    routeApi([])
    serials = [serialRow({ serial_no: 'DEMO-IT0010', status: 2, status_label: 'Đã ra khỏi kho' })]
    const user = userEvent.setup()
    renderAt('/inventory/total', <TotalStockPage />, '/inventory/total')
    await user.type(searchBox(), 'DEMO-IT001')
    await waitFor(() => expect(serialCalls()).toHaveLength(1))
    expect(screen.queryByTestId('left-serial-notice')).toBeNull()
  })

  it('does not ask the serial book while the table has rows', async () => {
    routeApi([stockRow()])
    const user = userEvent.setup()
    renderAt('/inventory/lookup', <StockLookupPage />, '/inventory/lookup')
    await user.type(searchBox(), 'HH00005')
    expect(await screen.findByText('HH00005')).toBeInTheDocument()
    expect(serialCalls()).toHaveLength(0)
  })
})

describe('Serial places on the item page (plan 261223 section 4, 5)', () => {
  const ROUTE = '/inventory/items/:productCode'

  it('shows no serial place for an item that never had serials', async () => {
    renderAt('/inventory/items/HH00005?serial=DEMO-IT004', <StockItemPage />, ROUTE)
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/items/HH00005/moves', {
        params: { serial: 'DEMO-IT004', page: 1, page_size: 10 },
      }))
    expect(screen.queryByTestId('item-serials')).toBeNull()
    expect(screen.queryByText('Có seri')).toBeNull()
    expect(screen.queryByText('Có seri trong kho')).toBeNull()
    expect(screen.queryByRole('columnheader', { name: 'Số seri' })).toBeNull()
  })

  it('S1: shows the scanned serial at the top and drops it with x, keeping the brand', async () => {
    item = SERIAL_ITEM
    const user = userEvent.setup()
    renderAt('/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004', <StockItemPage />, ROUTE)
    expect(await screen.findByTestId('serial-chip')).toHaveTextContent('Seri DEMO-IT004')
    await user.click(screen.getByRole('button', { name: 'Bỏ seri' }))
    await waitFor(() => expect(location()).not.toHaveTextContent('serial='))
    expect(location()).toHaveTextContent('brand_id=3')
    expect(screen.queryByTestId('serial-chip')).toBeNull()
  })

  it('S2: counts serials in stock over the stock and adds the left count at the total scope only', async () => {
    item = SERIAL_ITEM
    renderAt('/inventory/items/HH00005', <StockItemPage />, ROUTE)
    const tile = (await screen.findByText('Có seri trong kho')).closest('[data-kpi]') as HTMLElement
    expect(tile).toHaveTextContent('7 / 247')
    expect(tile).toHaveTextContent('3 đã ra')
  })

  it('S2: hides the left count when viewing one site (the server sends null there)', async () => {
    item = { ...SERIAL_ITEM, site: { id: 1, name: 'Kho Lab Dego' }, kpi: { ...SERIAL_ITEM.kpi, serial_left_qty: null } }
    renderAt('/inventory/items/HH00005?site_id=1', <StockItemPage />, ROUTE)
    const tile = (await screen.findByText('Có seri trong kho')).closest('[data-kpi]') as HTMLElement
    expect(tile).toHaveTextContent('7 / 247')
    expect(tile).not.toHaveTextContent('đã ra')
  })

  it('S3: shows the serial count and compact range per bin, and 0 (chưa ghi) for a bin without serials', async () => {
    item = SERIAL_ITEM
    renderAt('/inventory/items/HH00005', <StockItemPage />, ROUTE)
    expect(await screen.findByRole('columnheader', { name: 'Có seri' })).toBeInTheDocument()
    const bins = screen.getByRole('columnheader', { name: 'Có seri' }).closest('table') as HTMLElement
    expect(bins).toHaveTextContent('7IT004 → IT010')
    expect(within(bins).getByText('0 (chưa ghi)')).toHaveClass('whitespace-nowrap')
    //  Mỗi số seri một khối không ngắt: cột hẹp không tách DEMO- khỏi IT004.
    expect(within(bins).getByText('IT004')).toHaveClass('whitespace-nowrap')
  })

  it('S4: lists the serials of this item with the page filters, without the product column', async () => {
    item = SERIAL_ITEM
    serials = [serialRow(), serialRow({ id: 5, serial_no: 'DEMO-IT005' })]
    renderAt('/inventory/items/HH00005?site_id=1&company_id=2&brand_id=0', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-serials')
    expect(await within(card).findByText('DEMO-IT005')).toBeInTheDocument()
    expect(within(card).queryByRole('columnheader', { name: 'Mã hàng' })).toBeNull()
    //  Lọc theo kho thì chỉ còn seri Trong kho (R5).
    expect(serialCalls().at(-1)?.[1]).toMatchObject({
      params: { product_id: 5, warehouse_id: 1, company_id: 2, brand_id: 0, status: 1, page: 1 },
    })
  })

  it('S4: filters by the date of the last move and sends the sort', async () => {
    item = SERIAL_ITEM
    serials = [serialRow()]
    renderAt(
      '/inventory/items/HH00005?serial_from=2026-12-01&serial_to=2026-12-31&serials.sort_by=last_date&serials.sort_dir=desc',
      <StockItemPage />,
      ROUTE,
    )
    await screen.findByTestId('item-serials')
    await waitFor(() =>
      expect(serialCalls().at(-1)?.[1]).toMatchObject({
        params: { date_from: '2026-12-01', date_to: '2026-12-31', sort: '-last_date', page: 1, page_size: 10 },
      }),
    )
  })

  it('S4: puts the serial from the URL first with a frame and opens its history on click', async () => {
    item = SERIAL_ITEM
    serials = [serialRow({ id: 5, serial_no: 'DEMO-IT005' }), serialRow()]
    const user = userEvent.setup()
    renderAt('/inventory/items/HH00005?serial=DEMO-IT004', <StockItemPage />, ROUTE)
    const card = await screen.findByTestId('item-serials')
    await waitFor(() => expect(within(card).getAllByRole('row')[1]).toHaveTextContent('DEMO-IT004'))
    expect(within(card).getAllByRole('row')[1]).toHaveClass('ring-1')
    expect(within(card).getAllByText('DEMO-IT004')).toHaveLength(1)
    await user.click(within(card).getByText('DEMO-IT004'))
    expect(await screen.findByRole('dialog')).toHaveTextContent('DEMO-IT004')
  })

  it('S5: shows the compact serials of each document line and opens the full list from the document', async () => {
    item = SERIAL_ITEM
    const user = userEvent.setup()
    renderAt('/inventory/items/HH00005', <StockItemPage />, ROUTE)
    const cell = await screen.findByRole('button', { name: 'IT001 → IT010 và 5 seri khác' })
    await user.click(cell)
    const dialog = await screen.findByRole('dialog')
    expect(dialog).toHaveTextContent('Số seri trên phiếu PN00069')
    expect(await within(dialog).findByText('IT015')).toBeInTheDocument()
  })

  it('S5: the serial filter of the document table edits the same serial and hides the opening row', async () => {
    item = SERIAL_ITEM
    const user = userEvent.setup()
    renderAt('/inventory/items/HH00005?serial=DEMO-IT004', <StockItemPage />, ROUTE)
    const box = await screen.findByRole('textbox', { name: 'Lọc phiếu theo số seri' })
    expect(box).toHaveValue('DEMO-IT004')
    await waitFor(() => expect(screen.getByText('PN00069')).toBeInTheDocument())
    expect(screen.queryByText('Tồn đầu kỳ')).toBeNull()
    await user.clear(box)
    await user.type(box, 'DEMO-IT005')
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/items/HH00005/moves', {
        params: { serial: 'DEMO-IT005', page: 1, page_size: 10 },
      }),
    )
    expect(screen.getByTestId('serial-chip')).toHaveTextContent('DEMO-IT005')
  })

  it('S5: shows the serials as text without stock_doc.read', async () => {
    granted.delete('stock_doc.read')
    item = SERIAL_ITEM
    renderAt('/inventory/items/HH00005', <StockItemPage />, ROUTE)
    expect(await screen.findByText('IT001')).toBeInTheDocument()
    expect(screen.getByText('IT001').closest('td')).toHaveTextContent('IT001 → IT010 và 5 seri khác')
    expect(screen.queryByRole('button', { name: 'IT001 → IT010 và 5 seri khác' })).toBeNull()
  })
})

/** Màn Số seri đã gỡ (24/12/2026): đường cũ `/inventory/serials` chuyển đi, không ra trang trắng. */
describe('Old serial list path', () => {
  it('opens the item page when the serial gives exactly one code', async () => {
    routeApi([stockRow({ matched_serial: true })])
    renderAt('/inventory/serials?q=DEMO-IT004', <StockSerialsRedirect />, '/inventory/serials')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004'))
    expect(lookupCalledWith('DEMO-IT004')).toBe(true)
  })

  it('falls back to the stock lookup with the search filled when no single code matches', async () => {
    routeApi([])
    renderAt('/inventory/serials?q=DEMO-IT001', <StockSerialsRedirect />, '/inventory/serials')
    await waitFor(() => expect(location()).toHaveTextContent('/inventory/lookup?q=DEMO-IT001'))
  })

  it('goes to the stock lookup without asking the server when there is no search', async () => {
    routeApi([])
    renderAt('/inventory/serials', <StockSerialsRedirect />, '/inventory/serials')
    await waitFor(() => expect(location()).toHaveTextContent(/^\/inventory\/lookup$/))
    expect(apiGet).not.toHaveBeenCalled()
  })
})
