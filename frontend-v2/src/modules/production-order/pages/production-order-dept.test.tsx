import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const confirmMock = vi.hoisted(() => vi.fn(async (_options: { message: string }) => true))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'


function openPage(id: number) {
  const router = createMemoryRouter([{ path: `${appRoutes.production.orders}/:id`, element: <ProductionOrderDetailPage /> }], {
    initialEntries: [appRoutes.production.orderDetail(id)],
  })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!
const cell = (name: string) => screen.findByRole('listitem', { name })

/** Đơn 50 vừa gửi duyệt: Pháp lý đến lượt. */
function submitted50() {
  const target = order(50)
  target.approval_state = 2
  target.branches = target.branches.map((b) => ({ ...b, state: b.dept === 'pl' ? 2 : 1 }))
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  confirmMock.mockClear()
})

/** Bấm cả ô của bộ phận để mở khung. */
async function openDept(user: ReturnType<typeof userEvent.setup>, name: string) {
  await user.click(within(await cell(name)).getByRole('button'))
  const dialog = await screen.findByRole('dialog')
  await within(dialog).findAllByRole('region')
  return dialog
}

describe('Lưới bảy bộ phận và khung ghi (plan điều 66, 69; dữ liệu mẫu)', () => {
  it('dòng tóm tắt và ô tới lượt ghi Cần bạn duyệt; duyệt trong khung mở sáu nhánh chặng 2', async () => {
    submitted50()
    const user = openPage(50)
    await screen.findByRole('heading', { name: 'DHSX00050' })
    expect(await screen.findByText('Đã duyệt 0/7')).toBeInTheDocument()
    expect(within(await cell('Pháp lý')).getByText('Cần bạn duyệt')).toBeInTheDocument()
    expect(within(await cell('Giá vốn')).getByText('Chưa tới lượt')).toBeInTheDocument()

    const dialog = await openDept(user, 'Pháp lý')
    expect(within(dialog).getByText('Đang chờ bạn duyệt')).toBeInTheDocument()
    expect(within(dialog).getAllByRole('region')).toHaveLength(2)
    await user.type(within(dialog).getByRole('textbox', { name: 'Đơn vị sản xuất trên nhãn dòng 1' }), 'Nơi gia công 2')
    await user.type(within(dialog).getByRole('textbox', { name: /Ý kiến khi duyệt/ }), 'Đủ hồ sơ')
    //  Plan điều 40: còn ô chưa ghi thì hỏi trước; bấm Ghi tiếp thì không gửi.
    confirmMock.mockResolvedValueOnce(false)
    await user.click(within(dialog).getByRole('button', { name: 'Lưu và duyệt' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalledTimes(1))
    expect(confirmMock.mock.calls[0][0]).toMatchObject({ message: expect.stringMatching(/^Còn \d+ ô chưa ghi/) })
    expect(order(50).branches.find((b) => b.dept === 'pl')?.state).toBe(2)
    await user.click(within(dialog).getByRole('button', { name: 'Lưu và duyệt' }))

    await waitFor(() => expect(order(50).branches.find((b) => b.dept === 'pl')?.state).toBe(3))
    expect(order(50).branches.filter((b) => b.dept !== 'pl').every((b) => b.state === 2)).toBe(true)
    expect(order(50).lines[0].depts.pl.fields.label_maker).toBe('Nơi gia công 2')
    //  Không chọn kết quả thì máy ghi Duyệt (điều 69).
    expect(order(50).lines.every((line) => line.depts.pl.state === 'Duyệt')).toBe(true)
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })

  it('chuyển qua lại giữa các bộ phận: chữ đang gõ dở được giữ, dãy bộ phận ghi chưa lưu', async () => {
    submitted50()
    const user = openPage(50)
    const dialog = await openDept(user, 'Pháp lý')
    await user.type(within(dialog).getByRole('textbox', { name: 'Dòng hóa đơn dòng 1' }), 'Phân bón')
    const nav = within(dialog).getByRole('navigation', { name: 'Các bộ phận' })
    await user.click(within(nav).getByRole('button', { name: /^Giá vốn/ }))
    expect(await within(dialog).findByText(/Giá vốn · DHSX00050/)).toBeInTheDocument()
    expect(within(nav).getByText('(chưa lưu)')).toBeInTheDocument()
    await user.click(within(nav).getByRole('button', { name: /^Pháp lý/ }))
    expect(await within(dialog).findByRole('textbox', { name: 'Dòng hóa đơn dòng 1' })).toHaveValue('Phân bón')
  })

  it('kết quả là dãy nút, bấm lại là bỏ chọn; Chép sang các dòng còn lại', async () => {
    submitted50()
    const user = openPage(50)
    const dialog = await openDept(user, 'Pháp lý')
    const group = within(dialog).getByRole('group', { name: 'Kết quả cho sản phẩm dòng 1' })
    const reject = within(group).getByRole('button', { name: 'Hủy' })
    await user.click(reject)
    expect(reject).toHaveAttribute('aria-pressed', 'true')
    await user.type(within(dialog).getByRole('textbox', { name: 'Dòng hóa đơn dòng 1' }), 'Phân bón')
    await user.click(within(dialog).getByRole('button', { name: 'Chép sang 1 dòng còn lại' }))
    expect(within(dialog).getByRole('textbox', { name: 'Dòng hóa đơn dòng 2' })).toHaveValue('Phân bón')
    expect(within(within(dialog).getByRole('group', { name: 'Kết quả cho sản phẩm dòng 2' })).getByRole('button', { name: 'Hủy' })).toHaveAttribute(
      'aria-pressed',
      'true',
    )
    await user.click(reject)
    expect(reject).toHaveAttribute('aria-pressed', 'false')
  })

  it('bộ phận đã duyệt: chỉ xem, không ô xám, ô trống gom một dòng; hai ngày đủ vẫn sửa được và lưu ngay (L16)', async () => {
    const user = openPage(43)
    await screen.findByRole('heading', { name: 'DHSX00043' })
    const dialog = await openDept(user, 'Nguyên liệu, BTP')
    expect(within(dialog).getByText(/Phần này đã khóa, trừ các ô ghi Tự lưu/)).toBeInTheDocument()
    expect(within(dialog).getByText('Đủ tồn')).toBeInTheDocument()
    expect(dialog.querySelector('.bg-locked')).toBeNull()
    expect(within(dialog).getAllByText(/^Chưa ghi: /).length).toBeGreaterThan(0)
    expect(within(dialog).queryByRole('button', { name: 'Lưu' })).toBeNull()
    const date = within(dialog).getByRole('textbox', { name: 'Ngày đủ (nội bộ) dòng 1' })
    await user.clear(date)
    await user.type(date, '05/01/2027')
    await user.tab()
    await waitFor(() => expect(order(43).lines[0].depts.nl.fields.ready_date_internal).toBe('2027-01-05'))
  })

  it('khối Sự cố: số mẫu Lab gõ ngay trong khung, Lưu là ghi vào dòng đơn (L17)', async () => {
    submitted50()
    const user = openPage(50)
    const dialog = await openDept(user, 'Sự cố')
    const sample = within(dialog).getByRole('textbox', { name: 'Số lượng mẫu dòng 1' })
    await user.clear(sample)
    await user.type(sample, '7')
    await user.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(order(50).lines[0].qty_sample).toBe(7))
  })

  it('đã gõ rồi bấm Đóng thì hỏi; Ghi tiếp giữ hộp, Đóng không lưu thì đóng và không ghi gì', async () => {
    submitted50()
    const user = openPage(50)
    const dialog = await openDept(user, 'Pháp lý')
    await user.type(within(dialog).getByRole('textbox', { name: 'Dòng hóa đơn dòng 1' }), 'Dòng 1')
    confirmMock.mockResolvedValueOnce(false)
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('dialog')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(order(50).lines[0].depts.pl.fields.invoice_line).toBeUndefined()
  })

  it('Trả lại ở chân khung: lý do trống báo tại ô; có lý do thì đơn bị trả lại, khung đóng', async () => {
    submitted50()
    const user = openPage(50)
    await user.click(within(await openDept(user, 'Pháp lý')).getByRole('button', { name: 'Trả lại' }))
    const dialog = await screen.findByRole('dialog', { name: 'Trả lại đơn' })
    await user.click(within(dialog).getByRole('button', { name: 'Trả lại' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Thiếu hồ sơ công bố')
    await user.click(within(dialog).getByRole('button', { name: 'Trả lại' }))
    await waitFor(() => expect(order(50).approval_state).toBe(4))
    expect(order(50).branches.find((b) => b.dept === 'pl')).toMatchObject({ state: 4, note: 'Thiếu hồ sơ công bố' })
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })
})
