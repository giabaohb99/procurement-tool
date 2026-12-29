import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: vi.fn(async () => true) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

//  Bài chạy trên kho mẫu: khu đơn và nhập kho đều về dữ liệu mẫu.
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
}

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
})

describe('M8 popup dòng đơn, nửa trên (dữ liệu mẫu)', () => {
  it('mở từ nút của dòng: tiêu đề, dòng phụ, ô khóa của dòng và từ yêu cầu', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText(/^Dòng 1: /)).toBeInTheDocument()
    expect(dialog).toHaveTextContent('DHSX00031')
    expect(within(dialog).getByText('YCSX00012')).toBeInTheDocument()
    for (const name of ['Thời gian', 'Tiến độ', 'Số lượng và giá', 'Nhãn và vật tư bao bì', 'Kinh doanh ghi ở yêu cầu', 'Từ danh mục sản phẩm']) {
      expect(within(dialog).getByRole('region', { name })).toBeInTheDocument()
    }
    expect(within(dialog).getByRole('textbox', { name: 'Số đặt' })).toBeInTheDocument()
  })

  it('không đổi gì thì Đóng đóng luôn, không gọi lưu', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(/^Dòng 1: /)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(order(31).lines[0].qty_ordered).toBe(5000)
  })

  it('Số đặt về 0 thì báo đỏ ngay tại ô', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const input = await within(await screen.findByRole('dialog')).findByRole('textbox', { name: 'Số đặt' })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '0' } })
    fireEvent.blur(input)
    expect(await screen.findByText('Số đặt phải lớn hơn 0')).toBeInTheDocument()
  })

  it('sửa số đặt rồi Lưu: bảng nhập kho hỏi một lần rồi lưu số đặt', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    const input = await within(dialog).findByRole('textbox', { name: 'Số đặt' })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '5200' } })
    fireEvent.blur(input)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    //  Hộp hỏi của bảng nhập kho (plan điều 17) đè trong popup.
    const confirmButton = await within(dialog).findByRole('button', { name: /Xác nhận/ })
    fireEvent.click(confirmButton)
    await waitFor(() => expect(order(31).lines[0].qty_ordered).toBe(5200))
  })

  const openLine = async (id: number) => {
    openPage(id)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(/^Dòng 1: /)
    return dialog
  }

  it('sửa ngày dự kiến ngay trên timeline: tự lưu cho cả đơn, Thông tin chung đổi theo (plan điều 68)', async () => {
    const dialog = await openLine(31)
    const input = within(dialog).getByRole('textbox', { name: 'Ngày dự kiến có hàng' })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '30/12/2026' } })
    fireEvent.blur(input)
    await waitFor(() => expect(order(31).expected_date).toBe('2026-12-30'))
  })

  it('duyệt nhãn đổi là lưu ngay; ghi chú của Sản xuất tự lưu khi rời ô', async () => {
    const dialog = await openLine(31)
    const plan = within(dialog).getByRole('textbox', { name: 'Đã dự trù nhãn (mã yêu cầu)' })
    fireEvent.change(plan, { target: { value: 'YCN-12' } })
    fireEvent.blur(plan)
    await waitFor(() => expect(order(31).lines[0].checks?.label_plan_ref).toBe('YCN-12'))
    const note = within(dialog).getByRole('textbox', { name: 'Ghi chú của Sản xuất' })
    fireEvent.change(note, { target: { value: 'đổi nắp' } })
    fireEvent.blur(note)
    await waitFor(() => expect(order(31).lines[0].note).toBe('đổi nắp'))
  })

  it('đơn đã đóng: timeline, nhãn, ghi chú chỉ xem', async () => {
    const closed = getMockDb().orders.find((row) => row.closed)!
    const dialog = await openLine(closed.id)
    expect(within(dialog).queryByRole('textbox', { name: /^Ngày/ })).toBeNull()
    expect(within(dialog).queryByRole('combobox', { name: 'NCC duyệt nhãn' })).toBeNull()
    expect(within(dialog).queryByRole('textbox', { name: 'Ghi chú của Sản xuất' })).toBeNull()
  })

  it('hạ số đặt dưới số đã nhận về: nhắc, không chặn (L13)', async () => {
    const target = getMockDb().orders.find(
      (row) => !row.closed && row.approval_state === 3 && row.receipts.some((r) => r.kind === 4 && !r.is_cancelled && r.order_line_id === row.lines[0].id),
    )!
    const dialog = await openLine(target.id)
    const input = within(dialog).getByRole('textbox', { name: 'Số đặt' })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '1' } })
    fireEvent.blur(input)
    expect(within(dialog).getByText(/Thấp hơn số đã nhận về/)).toBeInTheDocument()
  })
})
