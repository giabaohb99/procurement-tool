import { onlineManager, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({
  error: vi.fn(),
  success: vi.fn(),
  warning: vi.fn(),
  info: vi.fn(),
}))
vi.mock('sonner', () => ({ toast: toasts }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: vi.fn(async () => true) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import * as orderApi from '../api/production-order-api'
import { OFFLINE_SAVE_TOAST_ID } from '@/core/api'
import { OFFLINE_MESSAGE } from '../hooks/use-save-mutation'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

//  Bài chạy trên kho mẫu: khu đơn và nhập kho đều về dữ liệu mẫu.
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'

function openPage(id: number) {
  const router = createMemoryRouter(
    [{ path: `${appRoutes.production.orders}/:id`, element: <ProductionOrderDetailPage /> }],
    {
      initialEntries: [appRoutes.production.orderDetail(id)],
    },
  )
  render(
    <QueryClientProvider
      client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}
    >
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

//  Lỗi axios khi không tới được máy chủ: không có `response`.
const OFFLINE_ERROR = Object.assign(new Error('Network Error'), { isAxiosError: true, response: undefined })

describe('M8 popup dòng đơn, nửa trên (dữ liệu mẫu)', () => {
  it('mở từ nút của dòng: tiêu đề, dòng phụ, ô khóa của dòng và từ yêu cầu', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText(/^Dòng 1: /)).toBeInTheDocument()
    expect(dialog).toHaveTextContent('DHSX00031')
    expect(within(dialog).getByText('YCSX00012')).toBeInTheDocument()
    expect(within(dialog).getByText('Quy cách thùng')).toBeInTheDocument()
    expect(within(dialog).getByRole('textbox', { name: 'SL đặt' })).toBeInTheDocument()
  })

  it('bốn ô nhãn, khảo sát, dự trù: ô chữ lưu khi rời ô; ô không có trong can_set_checks thì chỉ xem', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(/^Dòng 1: /)
    expect(within(dialog).getByLabelText('Trạng thái NCC duyệt nhãn')).toHaveTextContent(
      'Chưa duyệt',
    )
    expect(within(dialog).getByLabelText('Khảo sát VTBB')).toHaveTextContent('Chưa khảo sát')
    const ref = within(dialog).getByLabelText('Đã dự trù nhãn, mã yêu cầu')
    fireEvent.change(ref, { target: { value: ' YC-12 ' } })
    fireEvent.blur(ref)
    await waitFor(() => expect(order(31).lines[0].checks).toEqual({ label_plan_ref: 'YC-12' }))
    expect(toasts.success).toHaveBeenCalledWith('Đã lưu')
  })

  it('mã dự trù đổi từ nơi khác khi popup đang mở: ô chữ theo mã mới, rời ô không gõ thì không ghi đè', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(/^Dòng 1: /)
    const ref = within(dialog).getByLabelText<HTMLInputElement>('Đã dự trù BTP, mã yêu cầu')
    expect(ref.value).toBe('')
    //  Người khác vừa lưu mã mới; lượt lưu ô khác ở đây làm popup tải lại gói dòng.
    order(31).lines[0].checks = { semi_plan_ref: 'BTP-NGUOI-KHAC' }
    const plan = within(dialog).getByLabelText('Đã dự trù nhãn, mã yêu cầu')
    fireEvent.change(plan, { target: { value: 'YC-1' } })
    fireEvent.blur(plan)
    await waitFor(() => expect(ref.value).toBe('BTP-NGUOI-KHAC'))
    fireEvent.focus(ref)
    fireEvent.blur(ref)
    await waitFor(() => expect(order(31).lines[0].checks).toEqual({ semi_plan_ref: 'BTP-NGUOI-KHAC', label_plan_ref: 'YC-1' }))
  })

  it('mất mạng: rời ô dự trù báo ngay chưa lưu được, chữ đang gõ còn nguyên, có mạng rời ô lại thì lưu', async () => {
    const spy = vi.spyOn(orderApi, 'patchLineChecks').mockRejectedValueOnce(OFFLINE_ERROR)
    try {
      openPage(31)
      fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
      const dialog = await screen.findByRole('dialog')
      await within(dialog).findByText(/^Dòng 1: /)
      onlineManager.setOnline(false)
      const ref = within(dialog).getByLabelText<HTMLInputElement>('Đã dự trù nhãn, mã yêu cầu')
      fireEvent.change(ref, { target: { value: 'YC-OFF' } })
      fireEvent.blur(ref)
      await waitFor(() => expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE, { id: OFFLINE_SAVE_TOAST_ID }))
      expect(ref.value).toBe('YC-OFF')
      expect(order(31).lines[0].checks).toBeUndefined()
      onlineManager.setOnline(true)
      fireEvent.focus(ref)
      fireEvent.blur(ref)
      await waitFor(() => expect(order(31).lines[0].checks).toEqual({ label_plan_ref: 'YC-OFF' }))
    } finally {
      onlineManager.setOnline(true)
      spy.mockRestore()
    }
  })

  it('mất mạng: ô Ghi chú NCC báo ngay chưa lưu được, chữ còn nguyên', async () => {
    const spy = vi.spyOn(orderApi, 'patchProductionOrder').mockRejectedValueOnce(OFFLINE_ERROR)
    try {
      openPage(31)
      const note = await screen.findByLabelText<HTMLTextAreaElement>('Ghi chú NCC')
      onlineManager.setOnline(false)
      fireEvent.change(note, { target: { value: 'gọi lại NCC' } })
      fireEvent.blur(note)
      await waitFor(() => expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE, { id: OFFLINE_SAVE_TOAST_ID }))
      expect(note.value).toBe('gọi lại NCC')
    } finally {
      onlineManager.setOnline(true)
      spy.mockRestore()
    }
  })

  it('đơn đã đóng: bốn ô chỉ xem', async () => {
    order(31).closed = true
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(/^Dòng 1: /)
    expect(within(dialog).getByText('Đã dự trù BTP, mã yêu cầu')).toBeInTheDocument()
    expect(within(dialog).queryByLabelText('Đã dự trù BTP, mã yêu cầu')).toBeNull()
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

  it('SL đặt về 0 thì báo đỏ ngay tại ô', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const input = await within(await screen.findByRole('dialog')).findByRole('textbox', {
      name: 'SL đặt',
    })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '0' } })
    fireEvent.blur(input)
    expect(await screen.findByText('Số đặt phải lớn hơn 0')).toBeInTheDocument()
  })

  it('sửa số đặt rồi Lưu: bảng nhập kho hỏi một lần rồi lưu số đặt', async () => {
    openPage(31)
    fireEvent.click(await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ }))
    const dialog = await screen.findByRole('dialog')
    const input = await within(dialog).findByRole('textbox', { name: 'SL đặt' })
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '5200' } })
    fireEvent.blur(input)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    //  Hộp hỏi của bảng nhập kho (plan điều 17) đè trong popup.
    const confirmButton = await within(dialog).findByRole('button', { name: /Xác nhận/ })
    fireEvent.click(confirmButton)
    await waitFor(() => expect(order(31).lines[0].qty_ordered).toBe(5200))
  })
})
