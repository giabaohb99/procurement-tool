import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { UnitSuggestionRow } from '../types/unit-suggestion'
import { UnitSuggestionPage } from './unit-suggestion-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const confirmMock = vi.fn()
const toastError = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  downloadFile: vi.fn(() => Promise.resolve()),
  extractErrorMessage: () => 'Lỗi máy chủ',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (...args: unknown[]) => confirmMock(...args) }))
vi.mock('sonner', () => ({
  toast: { error: (...args: unknown[]) => toastError(...args), success: vi.fn(), info: vi.fn() },
}))

const CAI = 7
const BO = 8

function row(over: Partial<UnitSuggestionRow> = {}): UnitSuggestionRow {
  return {
    product_id: 1,
    code: 'HH00123',
    name: 'Nắp chai nhựa',
    item_group: 'Bao bì',
    is_active: true,
    unit_text: null,
    kind: 'one',
    options: [{ unit_id: CAI, name: 'Cái', count: 15, last_date: '2026-12-03' }],
    suggested_unit_id: CAI,
    reason: '15 lần mua đều ghi Cái; gần nhất PO00850 (03/12/2026)',
    warnings: [],
    ...over,
  }
}

const ONE = row()
const MANY = row({
  product_id: 2,
  code: 'HH00456',
  name: 'Bộ vòi xịt',
  kind: 'many',
  options: [
    { unit_id: CAI, name: 'Cái', count: 8, last_date: '2026-12-03' },
    { unit_id: BO, name: 'Bộ', count: 2, last_date: '2026-11-02' },
  ],
  suggested_unit_id: null,
  reason: 'Cái (8 lần, gần nhất PO00850) · Bộ (2 lần, gần nhất PO00712)',
})
const PACK = row({
  product_id: 3,
  code: 'TP00001',
  name: 'Nước rửa tay 500ml',
  options: [{ unit_id: 9, name: 'Thùng', count: 4, last_date: '2026-10-01' }],
  suggested_unit_id: null,
  reason: '4 lần mua đều ghi Thùng; gần nhất 01/10/2026',
  warnings: ['Thùng là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì.'],
})
const NONE = row({
  product_id: 4,
  code: 'HH00999',
  name: 'Kẹp giấy',
  kind: 'none',
  options: [],
  suggested_unit_id: null,
  reason: '',
  unit_text: 'cai',
})

const LIST = {
  items: [ONE, MANY, PACK, NONE],
  total: 4,
  page: 1,
  page_size: 50,
  summary: { missing: 6415, one: 2700, many: 25, packaging: 3, none: 3690 },
}
const UNITS = {
  items: [
    { id: CAI, name: 'Cái' },
    { id: BO, name: 'Bộ' },
    { id: 9, name: 'Thùng' },
  ],
  total: 3,
}

function renderPage(url = '/inventory/unit-suggestions') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[url]}>
        <UnitSuggestionPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

const listCalls = () => apiGet.mock.calls.filter(([url]) => url === '/api/stock/unit-suggestions')
const applyCalls = () => apiPost.mock.calls.filter(([url]) => url === '/api/stock/unit-suggestions/apply')

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  confirmMock.mockReset()
  toastError.mockReset()
  confirmMock.mockResolvedValue(true)
  granted = new Set(['stock.read', 'product.read', 'product.write', 'product.import', 'unit.read'])
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/units') return Promise.resolve(UNITS)
    if (url === '/api/item-groups') return Promise.resolve({ items: [], total: 0 })
    if (url === '/api/stock/unit-suggestions/quick-pick')
      return Promise.resolve({ items: [{ product_id: 1, unit_id: CAI }, { product_id: 77, unit_id: CAI }], total: 2691 })
    if (url.startsWith('/api/stock/unit-suggestions/'))
      return Promise.resolve({
        ...MANY,
        purchases: [
          { source: 'po', doc_no: 'PO00850', date: '2026-12-03', unit: 'Cái', qty: 120, supplier_name: 'NCC A' },
          { source: 'misa', doc_no: null, date: '2025-10-15', unit: 'Bộ', qty: 5, supplier_name: null },
        ],
        hidden_purchases: 3,
      })
    return Promise.resolve(LIST)
  })
  apiPost.mockImplementation((url: string) =>
    Promise.resolve(
      url.endsWith('/import')
        ? {
            rows: [
              { row_no: 2, code: 'HH00123', unit_text: 'Cái', product_id: 1, name: 'Nắp chai nhựa', unit_id: CAI, status: 'ready' },
              { row_no: 3, code: 'HH77777', unit_text: 'Cái', product_id: null, name: null, unit_id: null, status: 'not_found' },
              { row_no: 4, code: 'HH00456', unit_text: 'Cặp', product_id: 2, name: 'Bộ vòi xịt', unit_id: null, status: 'unit_unknown' },
            ],
          }
        : {
            written: 1,
            skipped: [{ code: 'HH00789', reason: 'vừa được người khác ghi đơn vị Chai lúc 10:42, không ghi đè' }],
            remaining: { missing: 6414, one: 2699, many: 25, packaging: 3, none: 3690 },
          },
    ),
  )
})

const unitButton = (code: string) => screen.getByRole('button', { name: `Đơn vị chọn cho ${code}` })

/** Màn Mã chưa có đơn vị (bao-CR-810, plan 261224 gợi ý đơn vị mục 3). */
describe('UnitSuggestionPage', () => {
  it('shows the count line, the suggestion with its reason, and presets only one-unit rows without warning', async () => {
    renderPage()
    expect(
      await screen.findByText(
        /^Còn 6\.415 mã chưa có đơn vị: 2\.700 có gợi ý một đơn vị, 25 nhiều đơn vị, 3\.690 chưa mua lần nào\. Máy gợi ý/,
      ),
    ).toBeInTheDocument()
    expect(screen.getByText('15 lần mua đều ghi Cái; gần nhất PO00850 (03/12/2026)')).toBeInTheDocument()
    expect(screen.getByText('Cái (8 lần) · Bộ (2 lần)')).toBeInTheDocument()
    expect(screen.getByText('Chưa mua lần nào trên hệ thống')).toBeInTheDocument()
    expect(screen.getByText('Chữ đang ghi: cai, chưa khớp danh mục')).toBeInTheDocument()
    expect(screen.getByText(/Thùng là đơn vị đóng gói/)).toBeInTheDocument()
    expect(unitButton('HH00123')).toHaveTextContent('Cái')
    expect(unitButton('HH00456')).toHaveTextContent('Chọn đơn vị')
    expect(unitButton('TP00001')).toHaveTextContent('Chọn đơn vị')
    expect(unitButton('HH00999')).toHaveTextContent('Chọn đơn vị')
    expect(listCalls()[0][1]).toEqual({ params: { page: 1, page_size: 50 } })
  })

  it('without product.write shows the suggestions but no tick, no unit box, no Save', async () => {
    granted = new Set(['stock.read', 'product.read'])
    renderPage()
    expect(await screen.findByText('HH00123')).toBeInTheDocument()
    expect(screen.queryByRole('checkbox', { name: 'Chọn HH00123' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Đơn vị chọn cho/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Ghi đơn vị/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Nhập Excel/ })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Xuất Excel/ })).toBeInTheDocument()
  })

  it('does not send when a ticked row has no unit, and says how many', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00123' }))
    await user.click(screen.getByRole('checkbox', { name: 'Chọn HH00456' }))
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    expect(toastError).toHaveBeenCalledWith('1 mã chưa chọn đơn vị. Chọn đơn vị hoặc bỏ tick các mã đó.')
    expect(confirmMock).not.toHaveBeenCalled()
    expect(applyCalls()).toHaveLength(0)
  })

  it('saves the ticked rows after confirming, then shows what was written and skipped', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00123' }))
    //  Dòng nhiều đơn vị: tự chọn Bộ ở ô Đơn vị chọn thì dòng được tick luôn.
    await user.click(unitButton('HH00456'))
    await user.click(within(screen.getByRole('listbox', { name: 'Danh mục đơn vị' })).getByRole('option', { name: 'Bộ' }))
    expect(screen.getByRole('checkbox', { name: 'Chọn HH00456' })).toBeChecked()
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    expect(confirmMock).toHaveBeenCalledWith(
      expect.objectContaining({
        message: 'Ghi đơn vị cho 2 mã. Sau khi ghi, đổi đơn vị của mã đã có tồn kho sẽ bị chặn. Ghi?',
      }),
    )
    await waitFor(() => expect(applyCalls()).toHaveLength(1))
    expect(applyCalls()[0][1]).toEqual({
      items: [
        { product_id: 1, unit_id: CAI },
        { product_id: 2, unit_id: BO },
      ],
    })
    expect(await screen.findByText(/Đã ghi 1 mã\./)).toBeInTheDocument()
    expect(screen.getByText(/Còn 2\.699 mã một đơn vị/)).toBeInTheDocument()
    expect(screen.getByText('HH00789: vừa được người khác ghi đơn vị Chai lúc 10:42, không ghi đè')).toBeInTheDocument()
    expect(screen.getByText('Đã chọn 0 mã')).toBeInTheDocument()
  })

  it('shows the server sentence about receipts moved to the stock book, in warning colours while some still wait (f41d10c21)', async () => {
    const reply = (posted: number, pending: number, message: string) =>
      apiPost.mockImplementation(() =>
        Promise.resolve({
          written: 1,
          skipped: [],
          remaining: { missing: 6414, one: 0, many: 25, packaging: 3, none: 3690 },
          receipt_sync: { posted, pending, reason: pending ? 'kho chưa bật sổ' : null },
          message,
        }),
      )
    const user = userEvent.setup()
    reply(1, 1, 'Đã ghi đơn vị cho 1 mã. 1 lần nhận đang chờ đã sang sổ kho. 1 lần nhận còn chờ: kho chưa bật sổ')
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00123' }))
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    const box = await screen.findByText(/1 lần nhận còn chờ: kho chưa bật sổ/)
    expect(box.closest('[role="status"]')).toHaveClass('border-amber-500/50')
    expect(screen.queryByText(/Đã ghi 1 mã\./)).not.toBeInTheDocument()
  })

  it('stays green when every waiting receipt went to the stock book', async () => {
    apiPost.mockImplementation(() =>
      Promise.resolve({
        written: 1,
        skipped: [],
        remaining: { missing: 6414, one: 0, many: 25, packaging: 3, none: 3690 },
        receipt_sync: { posted: 1, pending: 0, reason: null },
        message: 'Đã ghi đơn vị cho 1 mã. 1 lần nhận đang chờ đã sang sổ kho.',
      }),
    )
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00123' }))
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    const box = await screen.findByText(/1 lần nhận đang chờ đã sang sổ kho\./)
    expect(box.closest('[role="status"]')).toHaveClass('border-emerald-500/40')
  })

  it('cancelling the confirm sends nothing', async () => {
    confirmMock.mockResolvedValue(false)
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00123' }))
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalled())
    expect(applyCalls()).toHaveLength(0)
  })

  it('quick pick takes the codes the server returns for the filter, across pages, and keeps manual picks', async () => {
    const user = userEvent.setup()
    renderPage('/inventory/unit-suggestions?unit_id=7')
    await screen.findByText('HH00123')
    await user.click(unitButton('HH00123'))
    await user.click(within(screen.getByRole('listbox', { name: 'Danh mục đơn vị' })).getByRole('option', { name: 'Bộ' }))
    await user.click(screen.getByRole('button', { name: 'Chọn nhanh các mã một đơn vị' }))
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/unit-suggestions/quick-pick', { params: { unit_id: 7 } }),
    )
    expect(await screen.findByText('Đã chọn 2 mã')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    //  Rà M2: hộp xác nhận nói rõ phần đã chọn nằm trong bao nhiêu mã khớp bộ lọc.
    expect(confirmMock).toHaveBeenCalledWith(
      expect.objectContaining({ message: expect.stringContaining('Ghi đơn vị cho 2 mã trong 2.691 mã một đơn vị khớp bộ lọc') }),
    )
    //  Kiểm dev A5: dòng đếm có 2.700 mã một đơn vị, Chọn nhanh trả 2.691 vì bỏ 9 mã có cảnh báo đóng gói: nói rõ phần bị bỏ.
    expect(confirmMock).toHaveBeenCalledWith(
      expect.objectContaining({
        message: expect.stringContaining('9 mã một đơn vị có cảnh báo đóng gói không được chọn nhanh, chọn tay nếu cần.'),
      }),
    )
    await waitFor(() => expect(applyCalls()).toHaveLength(1))
    expect(applyCalls()[0][1]).toEqual({
      items: [
        { product_id: 1, unit_id: BO },
        { product_id: 77, unit_id: CAI },
      ],
    })
    expect(applyCalls()[0][2]).toEqual({ params: { unit_id: 7 } })
  })

  //  R2 rà gộp 25/12: dòng đếm không theo ô Kiểu dòng; lọc Nhiều đơn vị thì không có mã nào *bị bỏ vì cảnh báo*.
  it('does not claim packaging-warned codes were skipped when the kind filter is not one unit', async () => {
    const user = userEvent.setup()
    renderPage('/inventory/unit-suggestions?kind=many')
    await screen.findByText('HH00123')
    await user.click(screen.getByRole('button', { name: 'Chọn nhanh các mã một đơn vị' }))
    expect(await screen.findByText('Đã chọn 2 mã')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalled())
    expect(confirmMock.mock.calls[0][0].message).not.toContain('cảnh báo đóng gói không được chọn nhanh')
  })

  //  n1 rà gộp 25/12: Chọn nhanh ở bộ lọc này rồi đổi bộ lọc, hộp xác nhận không nói số mã theo bộ lọc cũ.
  it('forgets the quick pick totals once the filter changes', async () => {
    const user = userEvent.setup()
    renderPage('/inventory/unit-suggestions?unit_id=7')
    await screen.findByText('HH00123')
    await user.click(screen.getByRole('button', { name: 'Chọn nhanh các mã một đơn vị' }))
    expect(await screen.findByText('Đã chọn 2 mã')).toBeInTheDocument()
    await user.type(screen.getByRole('textbox', { name: 'Tìm mã hoặc tên hàng' }), 'HH')
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/unit-suggestions', expect.objectContaining({ params: expect.objectContaining({ q: 'HH' }) })),
    )
    await user.click(screen.getByRole('button', { name: 'Ghi đơn vị' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalled())
    const message: string = confirmMock.mock.calls[0][0].message
    expect(message).not.toContain('khớp bộ lọc')
    expect(message).not.toContain('cảnh báo đóng gói')
  })

  //  Rà U1: danh mục /api/item-groups thiếu tên đang có trong bảng; dùng danh sách máy chủ trả theo các mã chưa có đơn vị.
  it('lists the item groups the server returns and filters by the chosen name', async () => {
    const base = apiGet.getMockImplementation()!
    apiGet.mockImplementation((url: string, config?: unknown) =>
      url === '/api/stock/unit-suggestions' ? Promise.resolve({ ...LIST, item_groups: ['Bao', 'Can'] }) : base(url, config),
    )
    const user = userEvent.setup()
    renderPage()
    await screen.findByText('HH00123')
    await user.click(screen.getByRole('combobox', { name: 'Phân loại hàng' }))
    const names = (await screen.findAllByRole('option')).map((option) => option.textContent)
    expect(names).toEqual(['Phân loại hàng: Tất cả', 'Bao', 'Can'])
    await user.click(screen.getByRole('option', { name: 'Can' }))
    await waitFor(() => expect(listCalls().at(-1)?.[1]).toMatchObject({ params: { item_group: 'Can' } }))
    expect(apiGet.mock.calls.some(([url]) => url === '/api/item-groups')).toBe(false)
  })

  it('fills one unit into the ticked rows without overriding a manual pick', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('checkbox', { name: 'Chọn HH00456' }))
    await user.click(screen.getByRole('checkbox', { name: 'Chọn HH00999' }))
    await user.click(unitButton('TP00001'))
    await user.click(within(screen.getByRole('listbox', { name: 'Danh mục đơn vị' })).getByRole('option', { name: 'Thùng' }))
    await user.click(screen.getByRole('combobox', { name: 'Điền cho các dòng đã tick' }))
    await user.click(screen.getByRole('button', { name: 'Cái' }))
    await user.click(screen.getByRole('button', { name: 'Áp dụng' }))
    expect(unitButton('HH00456')).toHaveTextContent('Cái')
    expect(unitButton('HH00999')).toHaveTextContent('Cái')
    expect(unitButton('TP00001')).toHaveTextContent('Thùng')
    //  Chỉ điền ô trên màn, không gọi máy chủ.
    expect(applyCalls()).toHaveLength(0)
  })

  it('reads an Excel file into a preview without writing, and saves only the ready rows on request', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByRole('button', { name: /Nhập Excel/ }))
    const dialog = await screen.findByRole('dialog')
    const input = dialog.querySelector('input[type="file"]') as HTMLInputElement
    await user.upload(input, new File(['x'], 'don-vi.xlsx'))
    expect(await within(dialog).findByText('Đọc được 3 dòng, 1 dòng sẵn sàng ghi.')).toBeInTheDocument()
    expect(within(dialog).getByText('Không tìm thấy mã')).toBeInTheDocument()
    expect(within(dialog).getByText('Đơn vị chưa có trong danh mục, thêm ở màn Đơn vị trước')).toBeInTheDocument()
    expect(applyCalls()).toHaveLength(0)
    await user.click(within(dialog).getByRole('button', { name: 'Ghi đơn vị (1 mã)' }))
    await waitFor(() => expect(applyCalls()).toHaveLength(1))
    expect(applyCalls()[0][1]).toEqual({ items: [{ product_id: 1, unit_id: CAI }] })
  })

  it('opens the row popup with every column and the purchase lines', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByText('Bộ vòi xịt'))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('HH00456')).toBeInTheDocument()
    expect(within(dialog).getByText('Bao bì')).toBeInTheDocument()
    expect(within(dialog).getByText('Cái (8 lần) · Bộ (2 lần)')).toBeInTheDocument()
    expect(await within(dialog).findByText('PO00850')).toBeInTheDocument()
    expect(within(dialog).getByText('NCC A')).toBeInTheDocument()
    expect(within(dialog).getByText('Sổ Misa')).toBeInTheDocument()
    expect(within(dialog).getByText('3 lần mua khác ngoài phạm vi xem của bạn.')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Đơn vị chọn cho HH00456' })).toBeInTheDocument()
  })

  //  Rà chéo ab5613183: mọi lần mua đều ngoài phạm vi xem thì không nói *Chưa mua lần nào*, chỉ đếm, không lộ đơn nào.
  it('says how many purchases are out of view when none can be shown, never that there were none', async () => {
    const base = apiGet.getMockImplementation()
    apiGet.mockImplementation((url: string, ...rest: unknown[]) =>
      url.startsWith('/api/stock/unit-suggestions/') && !url.endsWith('quick-pick')
        ? Promise.resolve({ ...MANY, purchases: [], hidden_purchases: 2 })
        : base?.(url, ...rest),
    )
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByText('Bộ vòi xịt'))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('2 lần mua ngoài phạm vi xem của bạn.')).toBeInTheDocument()
    expect(within(dialog).queryByText('Chưa mua lần nào trên hệ thống.')).toBeNull()
    expect(within(dialog).queryByRole('table', { name: /Các lần mua/ })).toBeNull()
  })

  it('sends the filters from the address bar and the inactive switch', async () => {
    const user = userEvent.setup()
    renderPage('/inventory/unit-suggestions?kind=packaging&q=nap')
    await screen.findByText('HH00123')
    await waitFor(() =>
      expect(listCalls().at(-1)?.[1]).toEqual({ params: { q: 'nap', kind: 'packaging', page: 1, page_size: 50 } }),
    )
    await user.click(screen.getByRole('checkbox', { name: 'Hiện cả mã ngưng dùng' }))
    await waitFor(() =>
      expect(listCalls().at(-1)?.[1]).toEqual({
        params: { q: 'nap', kind: 'packaging', include_inactive: true, page: 1, page_size: 50 },
      }),
    )
  })
})
