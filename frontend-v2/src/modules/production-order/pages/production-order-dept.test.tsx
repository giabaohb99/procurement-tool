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

describe('M9 khung ghi của bộ phận và nút duyệt ở lưới (dữ liệu mẫu)', () => {
  it('Pháp lý đến lượt: Duyệt mở khung ở chế độ duyệt, ô dựng theo định nghĩa; Lưu và duyệt mở sáu nhánh chặng 2', async () => {
    submitted50()
    const user = openPage(50)
    await screen.findByRole('heading', { name: 'DHSX00050' })
    expect(within(await cell('Giá vốn')).queryByRole('button', { name: 'Duyệt' })).toBeNull()
    await user.click(within(await cell('Pháp lý')).getByRole('button', { name: 'Duyệt' }))

    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('Chỉ bộ phận này sửa được')).toBeInTheDocument()
    expect(within(dialog).getAllByRole('region')).toHaveLength(2)
    expect(within(dialog).getByRole('textbox', { name: 'Ngày sản xuất yêu cầu in trên bao bì dòng 1' })).toBeInTheDocument()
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
    expect(toasts.success).toHaveBeenCalledWith('Đã lưu và duyệt')
    //  Hai dòng còn Chờ duyệt (chưa đạt): duyệt vẫn qua, có cảnh báo.
    expect(toasts.warning).toHaveBeenCalledWith(expect.stringMatching(/còn 2 dòng chưa ở trạng thái đạt/))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })

  it('Nguyên liệu có hai cột ngày đủ và bộ trạng thái riêng; bộ phận đã duyệt thì khóa, chỉ có Đóng', async () => {
    const user = openPage(43)
    await screen.findByRole('heading', { name: 'DHSX00043' })
    await user.click(within(await cell('Nguyên liệu, BTP')).getByRole('button', { name: 'Xem thông tin bộ phận' }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText(/Đã duyệt nên khóa/)).toBeInTheDocument()
    expect(within(dialog).getByText('Ngày đủ (nội bộ)')).toBeInTheDocument()
    expect(within(dialog).getByText('Đủ tồn')).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Lưu' })).toBeNull()
    expect(within(dialog).getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
  })

  it('đã gõ rồi bấm Đóng thì hỏi; Ghi tiếp giữ hộp, Đóng không lưu thì đóng và không ghi gì', async () => {
    submitted50()
    const user = openPage(50)
    await screen.findByRole('heading', { name: 'DHSX00050' })
    await user.click(within(await cell('Pháp lý')).getByRole('button', { name: 'Ghi thông tin của bộ phận' }))
    const dialog = await screen.findByRole('dialog')
    await user.type(await within(dialog).findByRole('textbox', { name: 'Dòng hóa đơn dòng 1' }), 'Dòng 1')
    confirmMock.mockResolvedValueOnce(false)
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('dialog')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(order(50).lines[0].depts.pl.fields.invoice_line).toBeUndefined()
  })

  it('Trả lại: lý do trống báo tại ô; có lý do thì đơn bị trả lại', async () => {
    submitted50()
    const user = openPage(50)
    await screen.findByRole('heading', { name: 'DHSX00050' })
    await user.click(within(await cell('Pháp lý')).getByRole('button', { name: 'Trả lại' }))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('button', { name: 'Trả lại' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Thiếu hồ sơ công bố')
    await user.click(within(dialog).getByRole('button', { name: 'Trả lại' }))
    await waitFor(() => expect(order(50).approval_state).toBe(4))
    expect(order(50).branches.find((b) => b.dept === 'pl')).toMatchObject({ state: 4, note: 'Thiếu hồ sơ công bố' })
  })
})
