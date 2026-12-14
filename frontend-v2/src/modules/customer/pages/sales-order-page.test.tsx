import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import {
  PRODUCTION_REQUEST_STATUS_CODE as PR,
  PRODUCTION_STATUS_CODE as PS,
  SALES_ORDER_STATUS_CODE as S,
} from '@/shared/constants/statuses'
import type { SalesOrder } from '../types/sales-order'
import { SalesOrderPage } from './sales-order-page'

/**
 * Trang đơn hàng. Chỗ dễ lủng nhất: nút Duyệt / Trả lại / Từ chối. Quyền `sales_order.approve` ở giao diện KHÔNG đủ — người
 * lập có quyền duyệt mà đã chọn người khác thì không được duyệt thay, người ngoài phạm vi cũng không; chỉ máy chủ biết, qua cờ
 * `can_approve`. Bày nút theo quyền tĩnh là mời người ta bấm để ăn 403.
 */

const apiGet = vi.fn()
const apiPost = vi.fn()
//  Đối chiếu tồn kho chạy ngầm khi còn sửa / chọn lại được: tách khỏi `apiPost` để các bài đếm lượt gọi ghi không bị lẫn.
const stockCheck = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => (String(args[0]).endsWith('/stock-check') ? stockCheck(...args) : apiPost(...args)),
  apiPatch: vi.fn(),
  apiPut: vi.fn(),
  apiDelete: vi.fn(),
}))
const toastError = vi.fn()
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (...a: unknown[]) => toastError(...a), warning: vi.fn() } }))
vi.mock('@/modules/procurement/components/document-comments', () => ({ DocumentComments: () => null }))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => null }))

const base: SalesOrder = {
  id: 5,
  code: 'DH26000005',
  order_date: '2026-12-07',
  status: S.PENDING,
  order_type: 1,
  description: 'Đơn tháng 12',
  customer_id: 9,
  customer_code: 'KH0009',
  customer_name: 'Đại lý Minh Phát',
  contact_id: 0,
  contact_name: '',
  agent_customer_id: 0,
  parent_order_id: 0,
  product_category: '',
  customer_po: '',
  external_ref: '',
  company_id: 1,
  department_id: 2,
  department_name: 'Kinh doanh',
  owner_user_id: 7,
  requester: 'Người lập',
  requester_employee_id: 70,
  currency: 'VND',
  exchange_rate: 1,
  amount_fc: 4_860_000,
  amount: 4_860_000,
  discount_amount: 500_000,
  vat_amount: 360_000,
  settlement_amount: 4_860_000,
  payment_term: 1,
  payment_days: 0,
  payment_due: '2026-12-07',
  paid_amount: 0,
  delivery_due: null,
  production_due: null,
  receiver_name: '',
  receiver_phone: '',
  delivery_address: '',
  approver_user_id: 3,
  approved_by: 0,
  approved_at: null,
  return_note: '',
  cancel_reason: '',
  production_request_status: PR.NOT_SENT,
  production_status: PS.NOT_STARTED,
  production_reject_reason: '',
  production_order_id: 0,
  production_requested_at: null,
  company_name: 'Cty ABA',
  department_head_name: 'Trưởng phòng KD',
  standard_production_days: 21,
  is_urgent: true,
  created_by: 7,
  updated_at: '2026-12-07T08:00:00',
  status_label: 'Chờ duyệt',
  production_request_status_label: 'Chưa gửi',
  production_status_label: 'Chưa sản xuất',
  lines: [
    {
      id: 1,
      product_code: 'TP001',
      product_name: 'Nước rửa chén',
      description: '',
      spec: '',
      unit: 'Thùng',
      warehouse_code: '',
      qty: 100,
      unit_price: 50_000,
      discount_pct: 10,
      vat_pct: 8,
      amount: 4_860_000,
      line_code: 'ATP09042605',
      legal_name: 'TENPL 35WG',
      formula_line: 'Dòng V1',
      btp_color: 'Dạng cốm màu trắng ngà',
      proposed_supplier_id: 112,
      proposed_supplier_name: 'Hà Long',
      coordinator_name: 'Nhân Viên A',
      sample_note: '',
      other_requirements: 'Lấy chẵn thùng',
      customer_materials: '',
      extra_packaging: '',
      production_note: '',
      expected_collect_date: null,
      sellout_date: null,
      stock_qty: 0,
      stock_sellout_date: null,
      stock_choice: 0,
      stock_use_qty: 0,
      batches: [
        { id: 1, batch_no: 1, ready_date: '2026-12-15', ready_qty: 60, received_date: '2026-12-16', received_qty: 60, note: '', committed_date: '2026-12-14', std_days: 7, warehouse_code: 'Dego Cần Thơ', carrier_name: 'Grab', shipping_amount: 300_000, updated_at: '2026-12-16T09:30:00', updated_by_name: 'CVSX' },
        { id: 2, batch_no: 2, ready_date: '2026-12-18', ready_qty: 40, received_date: null, received_qty: 0, note: '', committed_date: null, std_days: 7 },
      ],
    },
  ],
  can_approve: false,
}

const pickOptions = {
  requester: { employee_id: 70, name: 'Người lập', position: '', department_id: 2, department_name: 'Kinh doanh', company_id: 1, head_of_dept_id: 0, head_of_dept: '' },
  companies: [{ id: 1, code: 'ABA', name: 'Cty ABA', short_name: 'ABA' }],
  approvers: [],
  suppliers: [{ id: 112, code: 'Hà Long', name: 'Cty Hà Long', outsourced: true }],
}

function renderAs(userId: number, perms: Record<string, boolean>, order: SalesOrder, path = '/customer/orders/5') {
  useAuthStore.setState({
    user: { id: userId, permissions: { sales_order: { read: true, ...perms } } } as unknown as AuthUser,
  })
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/sales-orders/5') return Promise.resolve(order)
    if (url === '/api/sales-orders/pick-options') return Promise.resolve(pickOptions)
    if (url === '/api/sales-orders/formula-lines') {
      return Promise.resolve({
        legal_name: 'TENPL 35WG',
        items: [
          { line: 'Dòng V1', btp_color: 'Dạng cốm màu trắng ngà', used_by: ['TP001'] },
          { line: 'Dòng V2', btp_color: 'Dạng cốm màu xanh lá', used_by: [] },
        ],
        default_line: 'Dòng V1',
      })
    }
    if (url === '/api/sales-orders/lead-days') return Promise.resolve({ product_code: 'TP001', standard_production_days: 21 })
    if (url === '/api/warehouses') return Promise.resolve({ total: 0, items: [] })
    return Promise.reject(new Error(`unexpected GET ${url}`))
  })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/customer/orders/new" element={<SalesOrderPage />} />
          <Route path="/customer/orders/:id" element={<SalesOrderPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

/** Máy chủ trả lời đối chiếu tồn với `available` hàng dùng được cho mỗi dòng. */
function answerStock(body: { lines: { product_code: string; qty: number }[] }, available: number) {
  return {
    company_id: 1,
    lines: body.lines.map((ln) => ({
      ...ln,
      available,
      free_total: available,
      usable: Math.min(available, ln.qty),
      shortage: Math.max(ln.qty - available, 0),
      on_hand: available,
      held: 0,
      expired: 0,
      other_companies: 0,
      in_production: 0,
      lots: [],
    })),
  }
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  stockCheck.mockReset()
  stockCheck.mockImplementation(async (_url: string, body: { lines: { product_code: string; qty: number }[] }) => answerStock(body, 0))
  toastError.mockReset()
})
afterEach(() => useAuthStore.setState({ user: null }))

describe('SalesOrderPage approval buttons', () => {
  it('hides Duyệt / Trả lại / Từ chối from a user holding approve rights when the server says can_approve is false', async () => {
    //  Người lập (id 7) có quyền duyệt nhưng đã chọn người khác (id 3) làm người duyệt.
    renderAs(7, { approve: true, write: true }, { ...base, can_approve: false })
    expect(await screen.findByRole('tab', { name: 'Thông tin khác' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Duyệt$/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Trả lại/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Từ chối/ })).not.toBeInTheDocument()
  })

  it('shows the three buttons when can_approve is true, and Duyệt calls the approve endpoint once even on a double click', async () => {
    const user = userEvent.setup()
    let release: (v: SalesOrder) => void = () => {}
    apiPost.mockImplementation(() => new Promise<SalesOrder>((resolve) => (release = resolve)))
    renderAs(3, { approve: true }, { ...base, can_approve: true })

    const approve = await screen.findByRole('button', { name: /^Duyệt$/ })
    expect(screen.getByRole('button', { name: /Trả lại/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Từ chối/ })).toBeInTheDocument()
    await user.dblClick(approve)
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/sales-orders/5/approve')
    release({ ...base, status: S.APPROVED, can_approve: false, updated_at: '2026-12-07T09:00:00' })
  })

  it('a pending order is read-only: no save button and no line editor even for someone with write', async () => {
    renderAs(7, { write: true }, base)
    expect(await screen.findByRole('tab', { name: 'Thông tin khác' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Lưu$/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thêm dòng/ })).not.toBeInTheDocument()
  })
})

describe('SalesOrderPage production request', () => {
  it('does not call the server when the production due date is missing, and says why', async () => {
    const user = userEvent.setup()
    renderAs(7, {}, { ...base, status: S.APPROVED, status_label: 'Đã duyệt', production_due: null })
    await user.click(await screen.findByRole('button', { name: /Gửi yêu cầu sản xuất/ }))
    expect(apiPost).not.toHaveBeenCalled()
    expect(toastError).toHaveBeenCalledWith(expect.stringContaining('Ngày sẵn kho NCC'))
  })

  it('offers withdraw (not send) while production has not confirmed, and hides cancel', async () => {
    renderAs(7, {}, { ...base, status: S.APPROVED, production_due: '2026-12-20', production_request_status: PR.UNCONFIRMED })
    expect(await screen.findByRole('button', { name: /Thu hồi yêu cầu sản xuất/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Gửi yêu cầu sản xuất$/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Hủy$/ })).not.toBeInTheDocument()
  })

  it('hides send / withdraw from someone who is neither creator, owner nor writer', async () => {
    renderAs(99, {}, { ...base, status: S.APPROVED, production_due: '2026-12-20' })
    expect(await screen.findByRole('tab', { name: 'Thông tin khác' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Gửi yêu cầu sản xuất/ })).not.toBeInTheDocument()
  })
})

describe('SalesOrderPage KD order book blocks', () => {
  const cardOf = (title: string) =>
    screen.getByText(title, { selector: '[data-slot="card-title"]' }).closest('[data-slot="card"]') as HTMLElement

  it('shows the order lines table with one row per item and no separate Mã hàng / Giá bán blocks', async () => {
    renderAs(7, {}, { ...base, production_due: '2026-12-21' })
    const general = (await screen.findByText('Thông tin chung')).closest('[data-slot="card"]') as HTMLElement
    for (const text of ['DH26000005', 'Người lập', 'Kinh doanh', 'Trưởng phòng KD', 'Cty ABA', 'Đại lý Minh Phát']) {
      expect(within(general).getByText(text)).toBeInTheDocument()
    }
    //  Đơn đã lưu cờ gấp: ô Đơn gấp tick sẵn (đơn chờ duyệt nên chỉ xem).
    expect(within(general).getByRole('checkbox', { name: 'Đơn gấp' })).toBeChecked()
    expect(within(general).queryByText(/Chi phí sản xuất xuất hóa đơn/)).not.toBeInTheDocument()
    expect(screen.queryByText('Giá bán và tồn kho')).not.toBeInTheDocument()
    expect(screen.getByText('Danh sách dòng hàng (1 dòng)')).toBeInTheDocument()
    //  Tiến độ nhận 60/100 và tổng giá trị đặt hàng dưới bảng.
    expect(screen.getByText('60/100')).toBeInTheDocument()
    expect(screen.getByText('Đang nhận hàng')).toBeInTheDocument()
    expect(screen.getByText('Giá trị đặt hàng (trước thuế)')).toBeInTheDocument()
    expect(screen.getByText('Tổng giá trị (sau thuế)')).toBeInTheDocument()
    //  Khối Tóm tắt đơn hàng tạm ẩn (10/12/2026).
    expect(screen.queryByText('Tóm tắt đơn hàng')).not.toBeInTheDocument()
    //  Mã ruột (bảo mật cấp 2) không hiện ở đâu.
    expect(screen.queryByText(/BTPM/)).not.toBeInTheDocument()
    expect(screen.queryByText(/Tạo mã mới/)).not.toBeInTheDocument()
  })

  it('opens the line detail popup with product info and the production batches, read-only for sales', async () => {
    const user = userEvent.setup()
    renderAs(7, {}, base)
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Chi tiết dòng: Nước rửa chén')).toBeInTheDocument()
    expect(within(dialog).getByText(/Đã sẵn kho 100 · Đã nhận 60/)).toBeInTheDocument()
    expect(within(dialog).getByText('Các lần sản xuất và nhận hàng')).toBeInTheDocument()
    expect(within(dialog).getByText('16/12/2026')).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: /Lưu các lần SX/ })).not.toBeInTheDocument()
    //  Kinh doanh (không có production_order.read) không thấy cột vận chuyển / chi phí / hóa đơn.
    expect(within(dialog).queryByText('Đơn vị vận chuyển')).not.toBeInTheDocument()
    expect(within(dialog).queryByText('Thành tiền VC')).not.toBeInTheDocument()
    expect(within(dialog).getByText('Trễ QĐ-KD')).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: /Áp dụng/ })).not.toBeInTheDocument()
  })

  it('leaves Đơn gấp unticked when the order is not urgent and the ready date leaves the standard days', async () => {
    renderAs(7, {}, { ...base, production_due: '2027-01-07', is_urgent: false })
    const general = (await screen.findByText('Thông tin chung')).closest('[data-slot="card"]') as HTMLElement
    expect(within(general).getByRole('checkbox', { name: 'Đơn gấp' })).not.toBeChecked()
  })

  it('ticks Đơn gấp by itself on an editable order whose ready date falls inside the standard days, and locks it', async () => {
    renderAs(7, { write: true }, { ...base, status: S.DRAFT, production_due: '2026-12-21', is_urgent: false })
    const general = (await screen.findByText('Thông tin chung')).closest('[data-slot="card"]') as HTMLElement
    const box = within(general).getByRole('checkbox', { name: 'Đơn gấp' })
    await waitFor(() => expect(box).toBeChecked())
    expect(box).toBeDisabled()
  })

  it('lets the user tick Đơn gấp by hand when the schedule is not urgent', async () => {
    const user = userEvent.setup()
    renderAs(7, { write: true }, { ...base, status: S.DRAFT, production_due: '2027-01-07', is_urgent: false })
    const general = (await screen.findByText('Thông tin chung')).closest('[data-slot="card"]') as HTMLElement
    const box = within(general).getByRole('checkbox', { name: 'Đơn gấp' })
    await waitFor(() => expect(box).toBeEnabled())
    await user.click(box)
    expect(box).toBeChecked()
    expect(screen.getByRole('button', { name: /^Lưu$/ })).toBeEnabled()
  })

  it('clones an order from ?copyFrom: prefills customer, company and lines but not the code or the due dates', async () => {
    renderAs(7, { create: true }, { ...base, production_due: '2026-12-21' }, '/customer/orders/new?copyFrom=5')
    expect(await screen.findByText('Lập đơn hàng (nhân bản từ DH26000005)')).toBeInTheDocument()
    const general = cardOf('Thông tin chung')
    expect(within(general).getByText('— (tự sinh khi lưu)')).toBeInTheDocument()
    await waitFor(() => expect(within(general).getByText('Cty ABA')).toBeInTheDocument())
    expect((general.querySelector('#so-production_due') as HTMLInputElement | null)?.value ?? '').toBe('')
    expect(screen.getByText('Danh sách dòng hàng (1 dòng)')).toBeInTheDocument()
    //  Không chép các lần sản xuất: dòng nhân bản chưa nhận gì.
    expect(screen.getByText('0/100')).toBeInTheDocument()
  })

  it('picking another formula line in the popup makes Màu BTP ruột follow it', async () => {
    const user = userEvent.setup()
    renderAs(7, { write: true }, { ...base, status: S.DRAFT })
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    await user.click(await within(dialog).findByRole('combobox', { name: 'Dòng công thức' }))
    await user.click(await screen.findByText('Dòng V2'))
    expect(within(dialog).getByDisplayValue('Dạng cốm màu xanh lá')).toBeInTheDocument()
    expect(within(dialog).getByPlaceholderText('NVL khách mang qua (ghi rõ chi tiết)')).toBeInTheDocument()
    expect(within(dialog).getByPlaceholderText('VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng)')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Áp dụng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.getByRole('button', { name: /^Lưu$/ })).toBeEnabled()
  })

  it('shows the full receiving table (transport, cost, invoice) to a production coordinator', async () => {
    const user = userEvent.setup()
    useAuthStore.setState({ user: null })
    renderAs(7, {}, { ...base, status: S.APPROVED, production_order_id: 3 })
    useAuthStore.setState({
      user: {
        id: 7,
        permissions: { sales_order: { read: true }, production_order: { read: true } },
      } as unknown as AuthUser,
    })
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Đơn vị vận chuyển')).toBeInTheDocument()
    expect(within(dialog).getByText('Grab')).toBeInTheDocument()
    expect(within(dialog).getByText(/16\/12\/2026 09:30 · CVSX/)).toBeInTheDocument()
    //  Chỉ có quyền đọc: không có nút ghi.
    expect(within(dialog).queryByRole('button', { name: /Lưu các lần SX/ })).not.toBeInTheDocument()
  })

  it('shows Gửi lại cho sản xuất when production sent the order back, and resubmits through the production order', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue({ id: 3, dispatch_status: 1 })
    renderAs(7, { write: true }, {
      ...base,
      status: S.APPROVED,
      production_order_id: 3,
      production_dispatch_status: 4,
      production_reject_reason: 'Thiếu file nhãn mới',
    })
    expect(await screen.findByText('Thiếu file nhãn mới')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /Gửi lại cho sản xuất/ }))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('button', { name: 'Gửi lại' }))
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/production-orders/3/dispatch/resubmit', { note: '' }),
    )
  })

  it('hides Gửi lại when the production order is not sent back', async () => {
    renderAs(7, { write: true }, { ...base, status: S.APPROVED, production_order_id: 3, production_dispatch_status: 3 })
    expect(await screen.findByRole('tab', { name: 'Thông tin khác' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Gửi lại cho sản xuất/ })).not.toBeInTheDocument()
  })
})

describe('SalesOrderPage stock choice', () => {
  const withStock = (available: number) =>
    stockCheck.mockImplementation(async (_u: string, body: Parameters<typeof answerStock>[0]) => answerStock(body, available))
  const draft = { ...base, status: S.DRAFT, status_label: 'Nháp', production_due: '2027-01-07' }

  it('warns that stock is short and will not submit until sales decides whether to use what is left', async () => {
    const user = userEvent.setup()
    withStock(40)
    renderAs(7, { write: true }, draft)
    expect(await screen.findByText('Hàng không đủ tồn kho')).toBeInTheDocument()
    expect(screen.getByText(/TP001 thiếu 60/)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /Trình duyệt/ }))
    expect(apiPost).not.toHaveBeenCalled()
    const dialog = await screen.findByRole('dialog')
    await user.click(await within(dialog).findByRole('radio', { name: 'Dùng tồn kho' }))
    expect(within(dialog).getByLabelText('SL dùng tồn TP001')).toHaveValue('40')
    expect(within(dialog).getByText('còn 60 lập đơn sản xuất')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Áp dụng' }))
    expect(await screen.findByText('Dùng tồn 40, SX 60')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /^Lưu$/ })).toBeEnabled()
  })

  it('sends a fully stocked order without asking for a production date', async () => {
    const user = userEvent.setup()
    withStock(500)
    const line = { ...base.lines![0], batches: [], stock_choice: 1, stock_use_qty: 100 }
    const order = { ...base, status: S.APPROVED, production_due: null, lines: [line] }
    apiPost.mockResolvedValue(order)
    renderAs(7, {}, order)
    await user.click(await screen.findByRole('button', { name: /Gửi duyệt dùng tồn kho/ }))
    expect(apiPost).toHaveBeenCalledWith('/api/sales-orders/5/request-production')
    expect(screen.getByText('Lấy từ tồn kho')).toBeInTheDocument()
  })

  it('shows why the coordinator sent the plan back and resubmits a new choice', async () => {
    const user = userEvent.setup()
    withStock(80)
    const line = { ...base.lines![0], batches: [], stock_choice: 1, stock_use_qty: 100 }
    const order = {
      ...base,
      status: S.IN_PROGRESS,
      lines: [line],
      stock_plan: { id: 9, code: 'PATK2612001', status: 3, status_label: 'Trả Kinh doanh chọn lại', return_reason: 'Lô bị ẩm', lines: [] },
    } as unknown as SalesOrder
    apiPost.mockResolvedValue(order)
    renderAs(7, {}, order)
    expect(await screen.findByText(/Lô bị ẩm/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Gửi/ })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Chọn lại' }))
    const dialog = await screen.findByRole('dialog')
    await user.click(await within(dialog).findByRole('button', { name: /Không dùng tồn, sản xuất tất cả/ }))
    await user.click(within(dialog).getByRole('button', { name: 'Gửi lại' }))
    expect(apiPost).toHaveBeenCalledWith('/api/sales-orders/5/stock-choice', {
      note: '',
      lines: [{ line_id: 1, stock_choice: 2, stock_use_qty: 0 }],
    })
  })

  it('does not offer a choice to someone who only reads the order', async () => {
    withStock(40)
    renderAs(99, {}, { ...base, status: S.APPROVED })
    expect(await screen.findByText('Hàng không đủ tồn kho')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Chọn dùng tồn kho/ })).not.toBeInTheDocument()
  })
})
