import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useParams } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { LookupResult, LookupSubRow } from '../types/stock-matrix'
import type { WarehouseTree } from '../types/warehouse-site'
import { DEGO_CT } from '../utils/warehouse-site-fixture'
import { StockLookupPage } from './stock-lookup-page'

/**
 * Màn 8 chọn nhiều dòng để chuyển hủy (bao-CR-810, hợp đồng của Agent 2 ngày 15/12): bật chế độ chọn thì gửi `by_stock_line=1`,
 * dòng mang khóa dòng tồn; chỉ chọn dòng của một kho con, một công ty; hàng giữ hộ, kho hệ thống không chọn được; lập xong mở
 * thẳng phiếu nháp máy trả về. Dữ liệu giả, máy chủ thật chưa đẩy.
 */

const apiGet = vi.fn()
const apiPost = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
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

const LINE = {
  product_id: 151,
  product_code: 'CHT0151',
  product_name: 'Vỏ chai 500 ml',
  brand_id: 3,
  unit_name: 'Cái',
  site_id: 10,
  site_name: 'Dego Cần Thơ',
  site_kind: 'site' as const,
  sub_id: 12,
  sub_name: 'Bao bì',
  sub_kind: 1,
  company_id: 4,
  condition: 1,
  lot_id: 31,
  lot_code: 'L2611',
  owner_type: 1,
  owner_id: 0,
  qty: 4000,
  avg_cost: 2000,
  value: 8_000_000,
}

/** Cùng mã, cùng kho con, khác công ty: hai dòng tồn. Thêm một dòng kho con khác, một dòng giữ hộ, một dòng Kho cảng. */
const LINES: LookupResult<LookupSubRow> = {
  items: [
    LINE,
    { ...LINE, company_id: 6, lot_id: null, lot_code: '', qty: 50 },
    { ...LINE, product_id: 77, product_code: 'NL0077', product_name: 'Đường', sub_id: 11, sub_name: 'Nguyên liệu', lot_id: null, qty: 10 },
    { ...LINE, product_id: 88, product_code: 'KH0088', sub_id: 24, sub_name: 'Giữ hộ', sub_kind: 4, owner_type: 2, owner_id: 9 },
    { ...LINE, product_id: 99, product_code: 'NK0099', site_id: 91, site_name: 'Kho cảng', site_kind: 'port', sub_id: 92, sub_name: 'Hàng về cảng', sub_kind: null },
  ],
  total: 5,
  can_see_value: true,
}

const TREE: WarehouseTree = { total: { ...DEGO_CT, id: 1, subs: [] }, sites: [DEGO_CT], system_sites: [] }

function DocProbe() {
  return <p>Phiếu {useParams().id}</p>
}

function renderPage(path = '/inventory/lookup?mode=sub') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/lookup" element={<StockLookupPage />} />
          <Route path="/inventory/docs/:id" element={<DocProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

function lookupCalls(): Record<string, unknown>[] {
  return apiGet.mock.calls
    .filter(([url]) => url === '/api/stock/lookup')
    .map(([, options]) => (options as { params: Record<string, unknown> }).params)
}

function rowBox(code: string, sub: string): HTMLElement {
  return screen.getByRole('checkbox', { name: `Chọn dòng ${code} ${sub}` })
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  granted = new Set(['stock.read', 'stock_value.read', 'stock_doc.read', 'stock_doc.create'])
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/stock/lookup') return Promise.resolve(LINES)
    if (url === '/api/stock/warehouse-tree') return Promise.resolve(TREE)
    return Promise.resolve({ items: [], total: 0 })
  })
  apiPost.mockResolvedValue({ id: 171, code: 'PC20171' })
})

describe('Stock lookup page (screen 8), multi-select scrap', () => {
  it('sends by_stock_line=1 only while the select mode is on', async () => {
    const user = renderPage()
    await waitFor(() => expect(lookupCalls().length).toBeGreaterThan(0))
    expect(lookupCalls().at(-1)).not.toHaveProperty('by_stock_line')
    await user.click(screen.getByRole('button', { name: 'Chọn để chuyển hủy' }))
    await waitFor(() => expect(lookupCalls().at(-1)).toMatchObject({ mode: 'sub', by_stock_line: 1 }))
    await user.click(screen.getByRole('button', { name: 'Thôi chọn chuyển hủy' }))
    await waitFor(() => expect(lookupCalls().at(-1)).not.toHaveProperty('by_stock_line'))
  })

  it('has no select mode without stock_doc.create or in item mode', async () => {
    granted.delete('stock_doc.create')
    renderPage()
    await waitFor(() => expect(lookupCalls().length).toBeGreaterThan(0))
    expect(screen.queryByRole('button', { name: 'Chọn để chuyển hủy' })).not.toBeInTheDocument()
  })

  //  Y8 rà 22/12: kho chỉ có một ngăn Dùng được thì ghi tên kho, không ghi *Kho › Hàng DEGO*.
  it('names the picked place by its site when the usable bin is the only one', async () => {
    const site = { ...DEGO_CT, subs: DEGO_CT.subs.filter((sub) => sub.sub_kind !== 1 || sub.id === LINE.sub_id) }
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/lookup') return Promise.resolve(LINES)
      if (url === '/api/stock/warehouse-tree') return Promise.resolve({ ...TREE, sites: [site] })
      return Promise.resolve({ items: [], total: 0 })
    })
    const user = renderPage()
    await user.click(await screen.findByRole('button', { name: 'Chọn để chuyển hủy' }))
    await user.click((await screen.findAllByRole('checkbox', { name: 'Chọn dòng CHT0151 Bao bì' }))[0])
    expect(screen.getByRole('status')).toHaveTextContent('Dego Cần Thơ')
    expect(screen.getByRole('status')).not.toHaveTextContent('Bao bì')
  })

  it('blocks held and system-warehouse lines, and lines of another sub or company once one is picked', async () => {
    const user = renderPage()
    await user.click(await screen.findByRole('button', { name: 'Chọn để chuyển hủy' }))
    await screen.findByRole('checkbox', { name: 'Chọn dòng KH0088 Giữ hộ' })
    expect(rowBox('KH0088', 'Giữ hộ')).toBeDisabled()
    expect(rowBox('NK0099', 'Hàng về cảng')).toBeDisabled()

    const boxes = screen.getAllByRole('checkbox', { name: 'Chọn dòng CHT0151 Bao bì' })
    expect(boxes).toHaveLength(2)
    await user.click(boxes[0])
    expect(boxes[0]).toBeChecked()
    //  Cùng mã, cùng kho con nhưng khác công ty; và dòng kho con Nguyên liệu: đều mờ.
    expect(boxes[1]).toBeDisabled()
    expect(rowBox('NL0077', 'Nguyên liệu')).toBeDisabled()
    expect(screen.getByRole('status')).toHaveTextContent('Đã chọn 1 dòng')
    expect(screen.getByRole('status')).toHaveTextContent('Dego Cần Thơ › Bao bì')
  })

  it('opens the draft dialog and goes straight to the returned doc', async () => {
    const user = renderPage()
    await user.click(await screen.findByRole('button', { name: 'Chọn để chuyển hủy' }))
    const [first] = await screen.findAllByRole('checkbox', { name: 'Chọn dòng CHT0151 Bao bì' })
    await user.click(first)
    await user.click(await screen.findByRole('button', { name: 'Chuyển hủy' }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText(/Lý do/), 'Vỏ chai móp')
    await user.click(within(dialog).getByRole('button', { name: /Lập phiếu/ }))

    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    const [url, payload] = apiPost.mock.calls[0]
    expect(url).toContain('/docs/scrap-draft')
    expect(payload).toMatchObject({
      company_id: 4,
      from_sub_id: 12,
      to_sub_id: 16,
      note: 'Vỏ chai móp',
      lines: [{ product_id: 151, brand_id: 3, condition: 1, lot_id: 31, owner_type: 1, owner_id: 0, qty: 4000 }],
    })
    expect(await screen.findByText('Phiếu 171')).toBeInTheDocument()
  })

  it('drops the picks when the page changes the filter set', async () => {
    const user = renderPage()
    await user.click(await screen.findByRole('button', { name: 'Chọn để chuyển hủy' }))
    const [first] = await screen.findAllByRole('checkbox', { name: 'Chọn dòng CHT0151 Bao bì' })
    await user.click(first)
    expect(screen.getByRole('status')).toHaveTextContent('Đã chọn 1 dòng')
    //  bao-CR-810 rút gọn kho con: cách xem đổi tên thành Theo mã / Theo kho.
    await user.click(screen.getByRole('radio', { name: 'Theo mã' }))
    await user.click(screen.getByRole('radio', { name: 'Theo kho' }))
    expect(screen.queryByText(/Đã chọn/)).not.toBeInTheDocument()
  })
})
