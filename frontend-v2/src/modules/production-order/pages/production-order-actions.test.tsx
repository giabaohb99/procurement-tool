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

  it('nút chính Gửi duyệt đứng cuối hàng nút, sau Đổi trạng thái', async () => {
    openPage(50)
    const submit = await screen.findByRole('button', { name: 'Gửi duyệt' })
    const status = screen.getByRole('button', { name: 'Đổi trạng thái' })
    expect(status.compareDocumentPosition(submit) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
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

  it('Đổi trạng thái: lý do bắt buộc báo tại ô, Hủy đơn chỉ Quản lý, Hoàn thành không chọn tay; ghi rồi Trả về tự động', async () => {
    const { user } = openPage(43)
    await user.click(await screen.findByRole('button', { name: 'Đổi trạng thái' }))
    const dialog = await screen.findByRole('dialog')
    expect(dialog).toHaveTextContent('Luật tự động lúc này cho ra: Chưa gửi đơn')
    expect(within(dialog).queryByRole('button', { name: 'Trả về tự động' })).toBeNull()

    await user.click(within(dialog).getByRole('combobox', { name: 'Trạng thái mới' }))
    expect(await screen.findByRole('option', { name: /Hủy đơn \(chỉ Quản lý sản xuất\)/ })).toHaveAttribute('aria-disabled', 'true')
    expect(screen.getByRole('option', { name: /Hoàn thành \(đi qua Đóng đơn\)/ })).toHaveAttribute('aria-disabled', 'true')
    await user.click(screen.getByRole('option', { name: 'Kiểm tra nhãn' }))

    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'NCC báo chờ kiểm nhãn')
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    await waitFor(() => expect(order(43).manual?.status).toBe(130))
    expect(toasts.info).toHaveBeenCalledWith('Trạng thái đơn: Kiểm tra nhãn')
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(await screen.findByText(/Trạng thái đang đặt tay/)).toHaveTextContent('NCC báo chờ kiểm nhãn')

    //  Nút Trả về tự động ngay trong dải đặt tay (M7-05).
    await user.click(screen.getByRole('button', { name: 'Trả về tự động' }))
    await waitFor(() => expect(order(43).manual).toBeNull())
    await waitFor(() => expect(screen.queryByText(/Trạng thái đang đặt tay/)).toBeNull())
  })

  it('Quản lý sản xuất hủy đơn đã nhận hàng: thấy nhắc số đã nhận vẫn tính, máy chủ cảnh báo has_receipts', async () => {
    MOCK_VIEWER.canCancel = true
    const target = getMockDb().orders.find((o) => o.receipts.some((r) => !r.is_cancelled) && !o.closed && !o.manual)!
    const { user } = openPage(target.id)
    await user.click(await screen.findByRole('button', { name: 'Đổi trạng thái' }))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('combobox', { name: 'Trạng thái mới' }))
    await user.click(await screen.findByRole('option', { name: 'Hủy đơn' }))
    expect(within(dialog).getByText(/số đã nhận vẫn tính cho yêu cầu/)).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Khách hủy hàng')
    await user.click(within(dialog).getByRole('button', { name: 'Ghi' }))
    await waitFor(() => expect(order(target.id).manual?.status).toBe(180))
    expect(toasts.warning).toHaveBeenCalledWith(expect.stringMatching(/số đã nhận vẫn tính/))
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
