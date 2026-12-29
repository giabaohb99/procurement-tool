import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const confirmMock = vi.hoisted(() => vi.fn(async () => true))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { MOCK_VIEWER } from '../mock/mock-catalog'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


const routes = appRoutes.production

function openPage(id: number) {
  const router = createMemoryRouter(
    [
      { path: `${routes.orders}/:id`, element: <ProductionOrderDetailPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [routes.orderDetail(id)] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  confirmMock.mockClear()
})
afterEach(() => {
  MOCK_VIEWER.canCancel = false
})

describe('Nhân bản đơn ở trang chi tiết (plan điều 58)', () => {
  it('hỏi lại, lập đơn nháp mới không gắn yêu cầu rồi mở đơn đó; bấm đúp chỉ lập một đơn', async () => {
    const before = getMockDb().orders.length
    const { router } = openPage(50)
    const button = await screen.findByRole('button', { name: 'Nhân bản' })
    fireEvent.click(button)
    fireEvent.click(button)
    await waitFor(() => expect(router.state.location.pathname).not.toBe(routes.orderDetail(50)))
    expect(confirmMock).toHaveBeenCalledWith(expect.objectContaining({ title: 'Nhân bản đơn hàng' }))
    expect(getMockDb().orders).toHaveLength(before + 1)
    const created = getMockDb().orders.at(-1)!
    expect(router.state.location.pathname).toBe(routes.orderDetail(created.id))
    expect(toasts.success).toHaveBeenCalledWith(`Đã nhân bản thành đơn nháp ${created.code}`)
    expect(created.lines.every((line) => line.request_line_id == null)).toBe(true)
  })

  it('không đồng ý ở hộp hỏi lại thì không lập đơn', async () => {
    confirmMock.mockResolvedValueOnce(false)
    const before = getMockDb().orders.length
    openPage(50)
    fireEvent.click(await screen.findByRole('button', { name: 'Nhân bản' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalled())
    expect(getMockDb().orders).toHaveLength(before)
  })
})

describe('M12 hộp thoại của chi tiết đơn (dữ liệu mẫu)', () => {
  it('Tách đơn: báo khi chưa tick hoặc tick hết; tách một dòng sang đơn mới rồi mở đơn mới', async () => {
    const { router } = openPage(50)
    fireEvent.click(await screen.findByRole('button', { name: 'Tách đơn' }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tách' }))
    expect(within(dialog).getByRole('alert')).toHaveTextContent('Chọn ít nhất một dòng')
    fireEvent.click(within(dialog).getByRole('checkbox', { name: 'Tách dòng HH-C' }))
    fireEvent.click(within(dialog).getByRole('checkbox', { name: 'Tách dòng HH-D' }))
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tách' }))
    expect(within(dialog).getByRole('alert')).toHaveTextContent('Phải để lại ít nhất một dòng ở đơn gốc')
    fireEvent.click(within(dialog).getByRole('checkbox', { name: 'Tách dòng HH-C' }))
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tách' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
    expect(toasts.success).toHaveBeenCalledWith('Đã tách sang DHSX00053')
    expect(order(50).lines.map((l) => l.product_id)).toEqual([3])
    expect(order(53)).toMatchObject({ split_from_id: 50, approval_state: 1 })
    expect(order(53).lines.map((l) => [l.product_id, l.request_line_id])).toEqual([[4, 2702]])
  })

  it('lỗi 400 ở ô lý do của máy chủ hiện ngay tại ô ở hộp Đổi trạng thái và Đóng đơn', async () => {
    const long = 'x'.repeat(600)
    const target = getMockDb().orders.find((o) => o.receipts.some((r) => !r.is_cancelled && r.kind !== 5) && !o.closed && !o.manual)!
    const { user } = openPage(target.id)
    await user.click(await screen.findByRole('button', { name: 'Đổi trạng thái' }))
    let dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('combobox', { name: 'Trạng thái mới' }))
    await user.click(await screen.findByRole('option', { name: 'Kiểm tra nhãn' }))
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: long } })
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    expect(await within(dialog).findByText('Lý do tối đa 500 ký tự')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Bỏ qua' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())

    await user.click(screen.getByRole('button', { name: 'Đóng đơn' }))
    dialog = await screen.findByRole('dialog')
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: long } })
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    expect(await within(dialog).findByText('Lý do tối đa 500 ký tự')).toBeInTheDocument()
    expect(order(target.id).closed).toBe(false)
  })

  it('tách sang đơn nháp có sẵn cùng công ty, cùng nơi gia công', async () => {
    Object.assign(order(52), { company_id: 1, processor_id: 2 })
    const { user, router } = openPage(50)
    await user.click(await screen.findByRole('button', { name: 'Tách đơn' }))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('checkbox', { name: 'Tách dòng HH-D' }))
    await user.click(within(dialog).getByRole('combobox', { name: 'Chuyển sang' }))
    await user.click(await screen.findByRole('option', { name: /DHSX00052 \(nháp/ }))
    await user.click(within(dialog).getByRole('button', { name: 'Tách' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(52)))
    expect(order(52).lines.map((l) => l.product_id)).toEqual([2, 4])
    expect(order(50).lines).toHaveLength(1)
  })

  it('đơn một dòng: nút Tách đơn tắt, rê chuột thấy lý do', async () => {
    openPage(43)
    const button = await screen.findByRole('button', { name: 'Tách đơn' })
    expect(button).toBeDisabled()
    expect(button.parentElement).toHaveAttribute('title', 'Đơn chỉ có một dòng')
  })

  /** Hộp Đổi trạng thái mở bằng nhãn trạng thái cạnh số đơn, không còn nút riêng (plan điều 70). */
  const openStatus = async (user: ReturnType<typeof userEvent.setup>) => {
    await user.click(await screen.findByRole('button', { name: /^Đổi trạng thái, đang là/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByRole('radio', { name: /^Để máy tự đặt/ })
    return dialog
  }

  it('Để máy tự đặt đứng đầu, ghi máy đang tính ra gì; chưa đổi thì Lưu tắt; chỉ hiện trạng thái hợp, Xem thêm hiện hết', async () => {
    const { user } = openPage(43)
    const dialog = await openStatus(user)
    const radios = within(dialog).getAllByRole('radio')
    expect(radios[0]).toHaveTextContent('Theo tiến độ hiện tại là: Chưa gửi đơn')
    expect(radios[0]).toHaveAttribute('aria-checked', 'true')
    expect(within(dialog).getByRole('button', { name: 'Lưu' })).toBeDisabled()
    //  Không có quyền hủy thì không thấy nút Hủy đơn; Hoàn thành không nằm trong danh sách.
    expect(within(dialog).queryByRole('button', { name: 'Hủy đơn' })).toBeNull()
    expect(within(dialog).queryByRole('radio', { name: /Hoàn thành/ })).toBeNull()

    expect(within(dialog).queryByRole('radio', { name: /^Đủ điều kiện giao hàng/ })).toBeNull()
    await user.click(within(dialog).getByRole('button', { name: /^Xem thêm \d+ trạng thái/ }))
    expect(within(dialog).getByRole('radio', { name: /^Đủ điều kiện giao hàng/ })).toBeInTheDocument()
  })

  it('Tạm ngưng bắt buộc lý do; Kiểm tra nhãn thì không; đặt rồi thì dải ghi ai đặt và có nút Để máy tự đặt lại', async () => {
    const { user } = openPage(43)
    const dialog = await openStatus(user)
    await user.click(within(dialog).getByRole('radio', { name: /^Tạm ngưng/ }))
    await user.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    expect(order(43).manual).toBeNull()

    await user.click(within(dialog).getByRole('radio', { name: /^Kiểm tra nhãn/ }))
    expect(within(dialog).queryByText('Cần ghi lý do')).toBeNull()
    await user.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(order(43).manual?.status).toBe(130))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())

    expect(await screen.findByText(/^Trạng thái do .* đặt/)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Để máy tự đặt lại' }))
    await waitFor(() => expect(order(43).manual).toBeNull())
  })

  it('tiến độ sang bước khác sau khi đặt tay: dải nhắc đơn đã sang bước nào, máy không tự đè', async () => {
    order(43).manual = { status: 130, reason: '', by_name: 'Người A', at: '2026-12-20', auto: 60 }
    openPage(43)
    expect(await screen.findByText(/Đơn đã sang bước Chưa gửi đơn/)).toBeInTheDocument()
    expect(order(43).manual?.status).toBe(130)
  })

  it('Quản lý sản xuất hủy đơn đã nhận hàng: nút đỏ riêng, bắt buộc lý do, nhắc số đã nhận vẫn tính', async () => {
    MOCK_VIEWER.canCancel = true
    const target = getMockDb().orders.find((o) => o.receipts.some((r) => !r.is_cancelled && r.kind === 4) && !o.closed && !o.manual)!
    const { user } = openPage(target.id)
    await user.click(within(await openStatus(user)).getByRole('button', { name: 'Hủy đơn' }))
    const dialog = await screen.findByRole('dialog', { name: /^Hủy đơn/ })
    expect(dialog).toHaveTextContent(/số đã nhận vẫn tính cho yêu cầu/)
    await user.click(within(dialog).getByRole('button', { name: 'Hủy đơn' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Khách hủy hàng')
    await user.click(within(dialog).getByRole('button', { name: 'Hủy đơn' }))
    await waitFor(() => expect(order(target.id).manual?.status).toBe(180))
    expect(toasts.warning).toHaveBeenCalledWith(expect.stringMatching(/số đã nhận vẫn tính/))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })

  it('Người phụ trách: Quản lý đổi được và lưu ngay, kể cả đơn nháp đang gõ dở; người khác chỉ xem', async () => {
    MOCK_VIEWER.canCancel = true
    const { user } = openPage(50)
    const before = order(50).owner_id
    await user.click(await screen.findByRole('combobox', { name: 'Người phụ trách' }))
    const other = getMockDb().users.find((u) => (u.id === 2 || u.id === 3) && u.id !== before)!
    await user.click(await screen.findByRole('button', { name: new RegExp(other.name) }))
    await waitFor(() => expect(order(50).owner_id).toBe(other.id))
  })

  it('Chuyên viên không có ô đổi Người phụ trách', async () => {
    openPage(50)
    await screen.findByText('Người phụ trách')
    expect(screen.queryByRole('combobox', { name: 'Người phụ trách' })).toBeNull()
  })

  it('Đóng đơn nhận thiếu hỏi lý do (báo tại ô), ghi xong đơn Hoàn thành; Quản lý mở lại được', async () => {
    MOCK_VIEWER.canCancel = true
    const target = getMockDb().orders.find((o) => o.receipts.some((r) => !r.is_cancelled && r.kind !== 5) && !o.closed && !o.manual)!
    const { user } = openPage(target.id)
    await user.click(await screen.findByRole('button', { name: 'Đóng đơn' }))
    const dialog = await screen.findByRole('dialog')
    expect(dialog).toHaveTextContent('Đơn chưa nhận đủ số đặt')
    //  Plan điều 41: phần chưa nhận của dòng từ yêu cầu quay lại Chờ lên đơn.
    if (target.lines.some((l) => l.request_line_id != null)) {
      expect(dialog).toHaveTextContent(/chưa nhận sẽ quay lại Chờ lên đơn; không cần nữa thì bấm Bỏ phần còn lại/)
    }
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Nơi gia công hết nguyên liệu')
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    await waitFor(() => expect(order(target.id).closed).toBe(true))
    expect(await screen.findByText(/Đóng đơn khi nhận thiếu/)).toHaveTextContent('Nơi gia công hết nguyên liệu')

    await user.click(await screen.findByRole('button', { name: 'Mở lại đơn' }))
    await waitFor(() => expect(order(target.id).closed).toBe(false))
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })
})
