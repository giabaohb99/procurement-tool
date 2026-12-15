import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockBalance } from '../types/stock-doc'
import { DEGO_CT } from '../utils/warehouse-site-fixture'
import { InternalMoveDialog } from './internal-move-dialog'

const apiGet = vi.fn()
const apiPost = vi.fn()
const onClose = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'Mất kết nối',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

//  Dòng tồn có lô và chủ hàng: bảng tồn của màn 2 không mang `lot_id` / `owner_id`, hộp này phải lấy từ `/api/stock/balances`.
const LOT_LINE: StockBalance = {
  id: 501,
  company_id: 7,
  warehouse_id: 11,
  product_id: 300,
  product_code: 'NL0001',
  product_name: 'Gừng khô',
  unit_name: 'kg',
  brand_id: 3,
  brand_name: 'Dego',
  condition: 1,
  lot_id: 44,
  lot_no: 'L2611',
  owner_type: 1,
  owner_id: 0,
  qty: '12.5',
}

function DocFormProbe() {
  const location = useLocation()
  return <p data-testid="doc-form">{location.search}</p>
}

//  Hủy (16) bật sổ như dữ liệu local: để thử nhánh đi từ Hủy.
const SITE_SCRAP_ON = { ...DEGO_CT, subs: DEGO_CT.subs.map((sub) => (sub.id === 16 ? { ...sub, uses_stock_ledger: true } : sub)) }

function renderDialog(fromSubId = 11, site = DEGO_CT) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/warehouses/10']}>
        <Routes>
          <Route path="/inventory/warehouses/:id" element={<InternalMoveDialog site={site} fromSubId={fromSubId} onClose={onClose} />} />
          <Route path="/inventory/docs/new" element={<DocFormProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

async function chooseSelect(user: ReturnType<typeof userEvent.setup>, label: string, option: string) {
  await user.click(screen.getByRole('combobox', { name: label }))
  //  L7: ô chọn ghi kho con kèm tên kho vật lý (*Dego Cần Thơ › Bao bì*).
  await user.click(await screen.findByRole('option', { name: `${DEGO_CT.name} › ${option}` }))
}

async function typeQty(user: ReturnType<typeof userEvent.setup>, text: string) {
  //  Một lần bấm rồi gõ, như người dùng (`user.type` tự bấm thêm lần nữa, lần bấm thứ hai đặt con trỏ cuối chữ).
  await user.click(screen.getByLabelText('Số lượng'))
  await user.keyboard(text)
}

async function chooseLine(user: ReturnType<typeof userEvent.setup>) {
  await user.click(screen.getByRole('combobox', { name: 'Mã hàng' }))
  await user.click(await screen.findByText('NL0001 · Gừng khô'))
}

function balanceParams(): Record<string, unknown> | undefined {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/balances')
  return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  onClose.mockReset()
  //  Dòng tồn nằm ở đúng kho con đang hỏi, như máy chủ trả.
  apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
    Promise.resolve(
      url === '/api/stock/balances'
        ? { items: [{ ...LOT_LINE, warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }
        : { items: [], total: 0 },
    ),
  )
  apiPost.mockResolvedValue({ posted: true, errors: [], warnings: [], lines: [] })
})

describe('InternalMoveDialog (D15)', () => {
  it('loads only lines that still have stock in the from sub warehouse', async () => {
    renderDialog()
    await waitFor(() => expect(balanceParams()).toMatchObject({ warehouse_id: 11, has_stock: 1 }))
  })

  //  A1 15/12: hai dòng cùng mã khác công ty từng hiện giống hệt nhau trong ô chọn mã (chọn vẫn đúng id, nhưng người dùng
  //  không biết dòng nào của công ty nào).
  it('names the company of each stock line only when the list mixes two companies or more', async () => {
    const other = { ...LOT_LINE, id: 502, company_id: 8, company_name: 'Dego Organic', qty: '3' }
    const own = { ...LOT_LINE, company_name: 'Dego Holding' }
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/balances' ? { items: [own, other], total: 2 } : { items: [], total: 0 }),
    )
    const user = renderDialog()
    await user.click(screen.getByRole('combobox', { name: 'Mã hàng' }))
    expect(await screen.findByText('Dego Holding · Dego · Lô L2611 · tồn 12,5 kg')).toBeInTheDocument()
    expect(screen.getByText('Dego Organic · Dego · Lô L2611 · tồn 3 kg')).toBeInTheDocument()
  })

  it('leaves the company out when every stock line belongs to one company', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/balances' ? { items: [{ ...LOT_LINE, company_name: 'Dego Holding' }], total: 1 } : { items: [], total: 0 },
      ),
    )
    const user = renderDialog()
    await user.click(screen.getByRole('combobox', { name: 'Mã hàng' }))
    expect(await screen.findByText('Dego · Lô L2611 · tồn 12,5 kg')).toBeInTheDocument()
    expect(screen.queryByText(/Dego Holding/)).toBeNull()
  })

  it('offers only active ledger subs of this site, never the from sub as destination', async () => {
    const user = renderDialog()
    await user.click(screen.getByRole('combobox', { name: 'Kho con đến' }))
    const names = within(await screen.findByRole('listbox')).getAllByRole('option').map((option) => option.textContent)
    //  Hủy (16) chưa bật sổ nên không nhận phiếu; Nguyên liệu (11) là kho con đi.
    expect(names).toEqual(['Bao bì', 'Thành phẩm', 'Chờ kiểm', 'Lỗi'].map((name) => `Dego Cần Thơ › ${name}`))
  })

  it('records an internal move in one step, carrying lot, owner and the company of the stock line', async () => {
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    //  L1: không điền sẵn số tồn (gõ tiếp vào số có sẵn thì thành 1001.000).
    expect(screen.getByLabelText('Số lượng')).toHaveValue('')
    await user.clear(screen.getByLabelText('Số lượng'))
    await user.type(screen.getByLabelText('Số lượng'), '5')
    await user.type(screen.getByLabelText('Ghi chú'), 'xếp lại kệ')
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][0]).toBe('/api/stock/docs/internal-move')
    expect(apiPost.mock.calls[0][1]).toEqual({
      company_id: 7,
      from_sub_id: 11,
      to_sub_id: 12,
      note: 'xếp lại kệ',
      lines: [{ product_id: 300, brand_id: 3, condition: 1, lot_id: 44, owner_type: 1, owner_id: 0, qty: 5 }],
    })
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(screen.queryByTestId('doc-form')).toBeNull()
  })

  it('does not call internal-move when the destination is the defect sub, opens the transfer form instead', async () => {
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Lỗi')
    await chooseLine(user)
    expect(screen.queryByLabelText('Ghi chú')).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(apiPost).not.toHaveBeenCalled()
    expect(Object.fromEntries(search)).toEqual({
      type: '3',
      company_id: '7',
      warehouse_id: '11',
      to_warehouse_id: '15',
      product_id: '300',
      product_code: 'NL0001',
      product_name: 'Gừng khô',
      unit_name: 'kg',
      condition: '1',
      brand_id: '3',
      lot_id: '44',
      lot_no: 'L2611',
      //  L6: Loại nhập xuất điền sẵn, hàng vào Lỗi là *Phát hiện lỗi*.
      reason_code: 'PHAT_HIEN_LOI',
    })
    //  Hàng của mình (owner_type 1) không gửi chủ hàng: thiếu tham số thì phiếu mặc định là hàng của mình.
    expect(search.has('owner_type')).toBe(false)
    expect(search.has('owner_id')).toBe(false)
  })

  it('goes to the transfer form when goods leave the defect sub for a usable one, never internal-move (N4-1)', async () => {
    const user = renderDialog(15)
    await chooseSelect(user, 'Kho con đến', 'Nguyên liệu')
    await chooseLine(user)
    expect(screen.queryByRole('button', { name: 'Ghi nhận' })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(apiPost).not.toHaveBeenCalled()
    expect(search.get('warehouse_id')).toBe('15')
    expect(search.get('to_warehouse_id')).toBe('11')
    expect(search.get('reason_code')).toBe('XU_LY_XONG')
  })

  it('goes to the transfer form when goods leave the scrap sub for a normal one (N4-1)', async () => {
    const user = renderDialog(16, SITE_SCRAP_ON)
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(apiPost).not.toHaveBeenCalled()
    expect(search.get('warehouse_id')).toBe('16')
    expect(search.get('to_warehouse_id')).toBe('12')
  })

  it('switches back to internal-move when the from sub changes from defect to a normal one', async () => {
    const user = renderDialog(15)
    expect(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' })).toBeInTheDocument()
    await chooseSelect(user, 'Kho con đi', 'Nguyên liệu')
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    expect(screen.getByRole('button', { name: 'Ghi nhận' })).toBeInTheDocument()
  })

  it('carries the owner of held goods to the transfer form', async () => {
    apiGet.mockResolvedValue({ items: [{ ...LOT_LINE, owner_type: 3, owner_id: 40 }], total: 1 })
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Lỗi')
    await chooseLine(user)
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(search.get('owner_type')).toBe('3')
    expect(search.get('owner_id')).toBe('40')
  })

  it('opens the transfer form to the defect sub even before a line is chosen', async () => {
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Lỗi')
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(apiPost).not.toHaveBeenCalled()
    expect(search.get('to_warehouse_id')).toBe('15')
    expect(search.get('product_id')).toBeNull()
  })

  //  Ô số chung bỏ dấu trừ và chữ ngay lúc gõ: chữ thành 0, số âm không gõ được.
  it.each([
    ['0', /lớn hơn 0/],
    ['abc', /lớn hơn 0/],
    ['12,6', /vượt tồn/],
    //  Dấu chấm là ngăn nghìn: 12.6 là 126, vượt tồn 12,5.
    ['12.6', /vượt tồn/],
  ])('blocks quantity %s without calling the server', async (qty, message) => {
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await user.clear(screen.getByLabelText('Số lượng'))
    await user.type(screen.getByLabelText('Số lượng'), qty)
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(message)
    expect(apiPost).not.toHaveBeenCalled()
  })

  //  C1 (rà phần B): ô số tự đọc dấu chấm là dấu thập phân nên thủ kho gõ 1.000 (một nghìn) bị ghi sổ thành 1.
  it.each([
    ['1.000', 1000, 'Sẽ chuyển 1.000 kg'],
    ['1,5', 1.5, 'Sẽ chuyển 1,5 kg'],
    ['2.500,25', 2500.25, 'Sẽ chuyển 2.500,25 kg'],
  ])('reads %s the Vietnamese way, shows the amount under the field and sends it', async (typed, qty, shown) => {
    apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
      Promise.resolve(
        url === '/api/stock/balances'
          ? { items: [{ ...LOT_LINE, qty: '5000', warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }
          : { items: [], total: 0 },
      ),
    )
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await user.clear(screen.getByLabelText('Số lượng'))
    await user.type(screen.getByLabelText('Số lượng'), typed)
    expect(screen.getByText(shown)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect((apiPost.mock.calls[0][1] as { lines: { qty: number }[] }).lines[0].qty).toBe(qty)
  })

  it('carries the quantity read the Vietnamese way to the transfer form', async () => {
    apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
      Promise.resolve(
        url === '/api/stock/balances'
          ? { items: [{ ...LOT_LINE, qty: '5000', warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }
          : { items: [], total: 0 },
      ),
    )
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Lỗi')
    await chooseLine(user)
    await user.clear(screen.getByLabelText('Số lượng'))
    await user.type(screen.getByLabelText('Số lượng'), '1.000')
    await user.click(screen.getByRole('button', { name: 'Mở phiếu chuyển lỗi / hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(search.get('qty')).toBe('1000')
  })

  //  N3 (rà phần B): bảng tồn giữ dữ liệu cũ trong lúc tải, nên ô mã vẫn bày dòng của kho con vừa bỏ.
  it('clears the old lines at once when the from sub changes, before the new ones arrive', async () => {
    const user = renderDialog()
    await chooseLine(user)
    apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
      url === '/api/stock/balances' && config?.params?.warehouse_id === 12
        ? new Promise(() => undefined)
        : Promise.resolve({ items: [{ ...LOT_LINE, warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }),
    )
    await chooseSelect(user, 'Kho con đi', 'Bao bì')
    await waitFor(() => expect(balanceParams()).toMatchObject({ warehouse_id: 12 }))
    await user.click(screen.getByRole('combobox', { name: 'Mã hàng' }))
    expect(screen.queryByText('NL0001 · Gừng khô')).toBeNull()
  })

  it('asks for a destination and a line before saving', async () => {
    const user = renderDialog()
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Chọn kho con đến.')
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Chọn mã cần chuyển.')
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('keeps the dialog open and shows the blocking rule the server returned', async () => {
    apiPost.mockRejectedValue({
      response: {
        data: {
          error: {
            code: 'stock_doc_blocked',
            details: { errors: [{ rule: 7, level: 'error', message: 'Kho con đi không đủ tồn' }], warnings: [], lines: [] },
          },
        },
      },
    })
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await typeQty(user, '5')
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Kho con đi không đủ tồn')
    expect(onClose).not.toHaveBeenCalled()
  })

  it('sends one request on a double click', async () => {
    let finish: (value: unknown) => void = () => undefined
    apiPost.mockReturnValue(new Promise((resolve) => (finish = resolve)))
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await typeQty(user, '5')
    const save = screen.getByRole('button', { name: 'Ghi nhận' })
    await user.dblClick(save)
    finish({ posted: true, errors: [], warnings: [], lines: [] })
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(apiPost).toHaveBeenCalledTimes(1)
  })

  it('reloads the line list when the from sub changes and drops the chosen line', async () => {
    const user = renderDialog()
    await chooseLine(user)
    await typeQty(user, '3')
    await chooseSelect(user, 'Kho con đi', 'Bao bì')
    await waitFor(() => expect(balanceParams()).toMatchObject({ warehouse_id: 12 }))
    expect(screen.getByLabelText('Số lượng')).toHaveValue('')
  })

  //  L1 (chạy thử phiếu kho 14/12): ô điền sẵn số tồn 100, bấm vào gõ 1.000 thành 1001.000. Bấm vào ô là bôi đen hết.
  it('replaces the number already in the field when clicked and typed, never glues digits onto it', async () => {
    apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
      Promise.resolve(
        url === '/api/stock/balances'
          ? { items: [{ ...LOT_LINE, qty: '5000', warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }
          : { items: [], total: 0 },
      ),
    )
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Bao bì')
    await chooseLine(user)
    await user.click(screen.getByRole('button', { name: 'Chuyển hết 5.000 kg' }))
    expect(screen.getByLabelText('Số lượng')).toHaveValue('5.000')
    await typeQty(user, '1.000')
    expect(screen.getByText('Sẽ chuyển 1.000 kg')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ghi nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect((apiPost.mock.calls[0][1] as { lines: { qty: number }[] }).lines[0].qty).toBe(1000)
  })

  //  Luật thương hiệu mới (2ddb395cb): dòng tồn không thương hiệu ghi *Chưa có thương hiệu*, bỏ chữ cũ *Dùng chung*.
  it('names a stock line without brand as having no brand yet', async () => {
    apiGet.mockImplementation((url: string, config?: { params?: { warehouse_id?: number } }) =>
      Promise.resolve(
        url === '/api/stock/balances'
          ? { items: [{ ...LOT_LINE, brand_id: null, brand_name: '', warehouse_id: config?.params?.warehouse_id ?? 11 }], total: 1 }
          : { items: [], total: 0 },
      ),
    )
    const user = renderDialog()
    await chooseLine(user)
    expect(screen.getAllByText(/^Chưa có thương hiệu · Lô L2611/).length).toBeGreaterThan(0)
    expect(screen.queryByText(/Dùng chung/)).toBeNull()
  })

  it('names the defect sub with its physical site in the notice (L7)', async () => {
    const user = renderDialog()
    await chooseSelect(user, 'Kho con đến', 'Lỗi')
    expect(screen.getByText(/kho con Dego Cần Thơ › Lỗi cần phiếu chuyển/)).toBeInTheDocument()
  })
})
