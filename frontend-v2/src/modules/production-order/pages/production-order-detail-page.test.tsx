import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const confirmMock = vi.hoisted(() => vi.fn(async () => true))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))

const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`), canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


const routes = appRoutes.production

function openPage(id: number | string) {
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
  return router
}

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

/** Gõ ngày vào ô ngày gõ được rồi rời ô. */
function typeDate(label: string, text: string) {
  const input = screen.getByRole('textbox', { name: label })
  fireEvent.focus(input)
  fireEvent.change(input, { target: { value: text } })
  fireEvent.blur(input)
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  confirmMock.mockClear()
  state.perms = new Set(['production_order.read', 'production_order.write', 'production_request.read'])
})

describe('M7 chi tiết Đơn hàng sản xuất (dữ liệu mẫu)', () => {
  it('đơn nháp: đầu trang, liên kết yêu cầu, ngày gửi khóa', async () => {
    openPage(50)
    expect(await screen.findByRole('heading', { name: 'DHSX00050' })).toBeInTheDocument()
    //  Một nhãn duy nhất, không kèm Chưa gửi đơn; mã đơn chỉ có ở tiêu đề (plan điều 63).
    expect(screen.getAllByText('Nháp')).toHaveLength(1)
    expect(screen.queryByText('Chưa gửi đơn')).toBeNull()
    expect(screen.getAllByText('DHSX00050')).toHaveLength(1)
    expect(screen.getByRole('link', { name: 'YCSX00027' })).toHaveAttribute('href', routes.requestDetail(27))
    //  Đơn nháp cũng đủ trường (plan điều 72): ngày gửi chờ đủ duyệt, hai ngày của NCC và ba ghi chú ghi được ngay.
    expect(screen.queryByRole('textbox', { name: 'Ngày gửi NCC' })).toBeNull()
    expect(screen.getByText('Mở khi đơn đủ duyệt')).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Ngày NCC đủ NVL' })).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' })).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Ghi chú NCC' })).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Biến động kế hoạch' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Danh sách nhận hàng' })).toBeNull()
    expect(screen.getByRole('note')).toHaveTextContent('dữ liệu mẫu')
  })

  it('Gửi duyệt: Pháp lý chờ duyệt, nút Gửi duyệt mất, lưới hiện Đang duyệt 0/7', async () => {
    openPage(50)
    fireEvent.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
    await waitFor(() => expect(toasts.success).toHaveBeenCalledWith('Đã gửi duyệt DHSX00050'))
    expect(order(50).approval_state).toBe(2)
    expect(order(50).branches.find((b) => b.dept === 'pl')?.state).toBe(2)
    await waitFor(() => expect(screen.queryByRole('button', { name: /Gửi duyệt/ })).toBeNull())
    expect((await screen.findAllByText('Đang duyệt 0/7')).length).toBeGreaterThan(0)
    const legal = screen.getByRole('listitem', { name: 'Pháp lý' })
    expect(within(legal).getByText('Cần bạn duyệt')).toBeInTheDocument()
    expect(within(screen.getByRole('listitem', { name: 'Giá vốn' })).getByText('Chưa tới lượt')).toBeInTheDocument()
  })

  it('đơn đủ duyệt chưa gửi: hai ngày sau chỉ nhắc; ghi ngày gửi thì trạng thái sang Chưa có lịch SX', async () => {
    openPage(43)
    expect(await screen.findByRole('heading', { name: 'DHSX00043' })).toBeInTheDocument()
    expect(screen.getByText('Đủ duyệt 7/7')).toBeInTheDocument()
    expect(screen.getByText('Đủ duyệt, chưa gửi đơn')).toBeInTheDocument()
    //  Plan điều 38: hai ngày sau ghi được trước ngày gửi, chỉ nhắc.
    expect(screen.getAllByText('Chưa có ngày gửi đơn')).toHaveLength(2)
    expect(screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' })).toBeInTheDocument()
    typeDate('Ngày gửi NCC', '26/12/2026')
    await waitFor(() => expect(toasts.info).toHaveBeenCalledWith('Trạng thái đơn: Chưa có lịch SX'))
    expect(order(43).sent_date).toBe('2026-12-26')
    await waitFor(() => expect(screen.queryByText('Chưa có ngày gửi đơn')).toBeNull())
  })

  it('đơn nháp ghi ngày dự kiến: lưu được, không báo Đã có lịch SX trong khi nhãn vẫn là Nháp', async () => {
    openPage(50)
    await screen.findByRole('heading', { name: 'DHSX00050' })
    typeDate('Ngày dự kiến có hàng', '30/12/2026')
    await waitFor(() => expect(order(50).expected_date).toBe('2026-12-30'))
    await waitFor(() => expect(toasts.success).toHaveBeenCalledWith('Đã lưu ngày'))
    expect(toasts.info).not.toHaveBeenCalled()
    expect(screen.getByText('Nháp')).toBeInTheDocument()
  })

  it('điều 26: xóa ngày gửi khi còn ngày dự kiến hỏi ba lựa chọn; Xóa cả hai thì cả hai về trống', async () => {
    openPage(40)
    await screen.findByRole('heading', { name: 'DHSX00040' })
    typeDate('Ngày gửi NCC', '')
    fireEvent.click(await screen.findByRole('button', { name: 'Xóa cả hai' }))
    await waitFor(() => expect(order(40).sent_date).toBeNull())
    expect(order(40).expected_date).toBeNull()
  })

  it('điều 26: Chỉ xóa ngày gửi giữ ngày dự kiến, ô dự kiến vẫn mở và nhắc chưa có ngày gửi', async () => {
    openPage(40)
    await screen.findByRole('heading', { name: 'DHSX00040' })
    typeDate('Ngày gửi NCC', '')
    fireEvent.click(await screen.findByRole('button', { name: 'Chỉ xóa ngày gửi' }))
    await waitFor(() => expect(order(40).sent_date).toBeNull())
    expect(order(40).expected_date).toBe('2026-12-28')
    expect(await screen.findByRole('textbox', { name: 'Ngày dự kiến có hàng' })).toHaveValue('28/12/2026')
    expect(screen.getAllByText('Chưa có ngày gửi đơn').length).toBeGreaterThan(0)
  })

  it('điều 26: Thôi thì không đổi gì, ô trở về ngày đang lưu', async () => {
    openPage(40)
    await screen.findByRole('heading', { name: 'DHSX00040' })
    typeDate('Ngày gửi NCC', '')
    fireEvent.click(await screen.findByRole('button', { name: 'Thôi' }))
    expect(order(40).sent_date).toBe('2026-12-12')
    await waitFor(() => expect(screen.getByRole('textbox', { name: 'Ngày gửi NCC' })).toHaveValue('12/12/2026'))
  })

  it('đơn đã gửi duyệt: ba ô ghi chú tự lưu; chưa sản xuất thì cột Còn lại không có nhãn', async () => {
    openPage(43)
    await screen.findByRole('heading', { name: 'DHSX00043' })
    for (const name of ['Ghi chú đơn', 'Ghi chú NCC', 'Biến động kế hoạch']) {
      expect(screen.getByRole('textbox', { name })).toBeInTheDocument()
    }
    //  Ba ngày và ba ô chữ đều ghi rõ là tự lưu (A1 chốt L30).
    expect(screen.getAllByText('Tự lưu')).toHaveLength(6)
    //  Chưa làm chai nào thì không gắn nhãn thiếu / đủ / vượt.
    expect(screen.queryByText(/^(Chưa SX hết|SX đủ|SX vượt)$/)).toBeNull()
  })

  it('lưu ô chữ hỏng thì giữ chữ đang gõ và báo tại ô (Agent 6 ráp thử, lỗi 2)', async () => {
    openPage(43)
    const box = await screen.findByRole('textbox', { name: 'Ghi chú NCC' })
    expect(box).toHaveAttribute('maxLength', '500')
    const long = 'x'.repeat(700)
    fireEvent.change(box, { target: { value: long } })
    fireEvent.blur(box)
    expect(await screen.findByText('Tối đa 500 ký tự')).toBeInTheDocument()
    expect(box).toHaveValue(long)
  })

  it('ô chữ lưu khi rời ô và chỉ khi đã đổi', async () => {
    openPage(43)
    const box = await screen.findByRole('textbox', { name: 'Ghi chú NCC' })
    fireEvent.blur(box)
    expect(toasts.success).not.toHaveBeenCalled()
    fireEvent.change(box, { target: { value: 'NCC báo thiếu chai, lùi 3 ngày' } })
    fireEvent.blur(box)
    await waitFor(() => expect(order(43).processor_note).toBe('NCC báo thiếu chai, lùi 3 ngày'))
    expect(toasts.success).toHaveBeenCalledWith('Đã lưu')
  })

  it('đơn đặt tay có dải đặt tay kèm lý do; ô chữ hiện chữ đã lưu', async () => {
    getMockDb().orders.find((o) => o.id === 47)!.plan_change_note = 'Lùi lịch'
    openPage(47)
    expect(await screen.findByText(/^Trạng thái .*đặt/)).toHaveTextContent('Đang soát lại nội dung nhãn')
    expect(screen.getByDisplayValue('Lùi lịch')).toBeInTheDocument()
  })

  it('đơn đã đóng (không sửa được ngày): ô ngày khóa, không có gợi ý mở khi nào', async () => {
    const closed = getMockDb().orders.find((o) => o.closed)!
    openPage(closed.id)
    await screen.findByRole('heading', { name: closed.code })
    expect(screen.queryByRole('textbox', { name: 'Ngày gửi NCC' })).toBeNull()
    expect(screen.queryByText('Mở khi đơn đủ duyệt')).toBeNull()
    expect(screen.queryByText('Chưa có ngày gửi đơn')).toBeNull()
  })

  it('lưu ngày bị máy chủ báo lỗi: báo tại ô, ngày vừa gõ còn nguyên (L30)', async () => {
    openPage(40)
    await screen.findByRole('heading', { name: 'DHSX00040' })
    //  Đơn bị đóng ở nơi khác sau khi trang đã mở: máy chủ từ chối lưu ngày.
    getMockDb().orders.find((o) => o.id === 40)!.closed = true
    typeDate('Ngày dự kiến có hàng', '30/12/2026')
    //  Máy chủ từ chối thì hiện đúng câu của máy chủ, nhãn Tự lưu đổi thành Chưa lưu được.
    expect(await screen.findByText('Đơn đã đóng hoặc đã hủy, không sửa ngày được')).toBeInTheDocument()
    expect(screen.getByText('Chưa lưu được')).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' })).toHaveValue('30/12/2026')
  })

  it('mã đơn không có: báo không tìm thấy', async () => {
    openPage(999)
    expect(await screen.findByText('Không tìm thấy đơn hàng sản xuất')).toBeInTheDocument()
  })
})
