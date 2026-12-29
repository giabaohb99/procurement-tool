import { onlineManager, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAccess: () => true }) }))
/** Mọi đường ghi không tới được máy chủ (mất mạng, máy chủ đang khởi động lại): lỗi không có `response`. */
const offline = vi.hoisted(() => vi.fn(async (..._args: unknown[]): Promise<unknown> => Promise.reject(new Error('Network Error'))))
vi.mock('../api/production-order-api', async (load) => ({
  ...(await load<object>()),
  patchProductionOrder: offline,
  patchOrderDates: offline,
  patchLineChecks: offline,
}))
vi.mock('../api/production-payable-api', async (load) => ({
  ...(await load<object>()),
  patchLinePrice: offline,
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import * as orderMock from '../api/production-order-mock'
import { NOT_CONNECTED } from '../hooks/use-auto-save'
import { OFFLINE_MESSAGE } from '../hooks/use-save-mutation'
import { MOCK_VIEWER } from '../mock/mock-catalog'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'
DATA_SOURCE.payable = 'mock'

async function openPage() {
  const router = createMemoryRouter([{ path: `${appRoutes.production.orders}/:id`, element: <ProductionOrderDetailPage /> }], {
    initialEntries: [appRoutes.production.orderDetail(40)],
  })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  await screen.findByRole('heading', { name: 'DHSX00040' })
}

function typeAndLeave(box: HTMLElement, value: string) {
  fireEvent.focus(box)
  fireEvent.change(box, { target: { value } })
  fireEvent.blur(box)
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  MOCK_VIEWER.canCancel = true
  offline.mockClear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
})
afterEach(() => {
  MOCK_VIEWER.canCancel = false
  onlineManager.setOnline(true)
})

/** Máy chủ có trả lời nhưng từ chối, đúng dạng lỗi của ERP. */
const refused = (status: number, message: string, errors: object[] = []) =>
  Object.assign(new Error(message), { response: { status, data: { success: false, error: { message, details: { errors } } } } })
const failedMarks = () => screen.queryAllByText('Chưa lưu được')
const leaving = () => {
  const event = new Event('beforeunload', { cancelable: true })
  window.dispatchEvent(event)
  return event.defaultPrevented
}

describe('Ô tự lưu không lưu được (A1 chốt 29/12): giữ giá trị, báo tại ô, có Thử lại', () => {
  it('mất mạng: ngày, ghi chú, đơn giá giữ giá trị vừa nhập và báo vì mất kết nối; rời trang thì hỏi', async () => {
    await openPage()
    expect(leaving()).toBe(false)
    onlineManager.setOnline(false)
    const date = screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' })
    typeAndLeave(date, '30/12/2026')
    const note = screen.getByRole('textbox', { name: 'Ghi chú NCC' })
    typeAndLeave(note, 'gọi trước')
    const price = screen.getAllByRole('textbox', { name: /^Đơn giá gia công/ })[0]
    typeAndLeave(price, '1250')
    await waitFor(() => expect(failedMarks()).toHaveLength(3))
    expect(screen.getAllByText(NOT_CONNECTED)).toHaveLength(3)
    expect(date).toHaveValue('30/12/2026')
    expect(note).toHaveValue('gọi trước')
    expect(price).toHaveValue('1250')
    expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE)
    expect(toasts.success).not.toHaveBeenCalled()
    expect(leaving()).toBe(true)
  })

  it('Thử lại gửi đúng lượt vừa hỏng; lưu được thì hết báo, rời trang không hỏi nữa', async () => {
    await openPage()
    typeAndLeave(screen.getByRole('textbox', { name: 'Ghi chú NCC' }), 'gọi trước')
    fireEvent.click(await screen.findByRole('button', { name: 'Thử lại' }))
    await waitFor(() => expect(offline).toHaveBeenCalledTimes(2))
    expect(offline).toHaveBeenLastCalledWith(40, { processor_note: 'gọi trước' })
    expect(failedMarks()).toHaveLength(1)
    offline.mockImplementationOnce(((id: number, patch: object) => orderMock.mockPatchOrder(id, patch)) as never)
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
    await waitFor(() => expect(failedMarks()).toHaveLength(0))
    expect(getMockDb().orders.find((row) => row.id === 40)!.processor_note).toBe('gọi trước')
    expect(leaving()).toBe(false)
  })

  it('đổi về giá trị cũ thì hết báo', async () => {
    await openPage()
    const note = screen.getByRole('textbox', { name: 'Ghi chú NCC' })
    const before = (note as HTMLTextAreaElement).value
    typeAndLeave(note, 'gọi trước')
    await waitFor(() => expect(failedMarks()).toHaveLength(1))
    typeAndLeave(note, before)
    expect(failedMarks()).toHaveLength(0)
  })

  it.each([
    [409, 'Phiếu vừa có người khác lưu', []],
    [422, 'Dữ liệu chưa đúng', [{ field: 'expected_date', message: 'Ngày dự kiến không hợp lệ' }]],
  ])('máy chủ từ chối %i: hiện đúng câu của máy chủ', async (status, message, errors) => {
    offline.mockImplementationOnce(async () => Promise.reject(refused(status, message, errors)))
    await openPage()
    typeAndLeave(screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' }), '30/12/2026')
    expect(await screen.findByText(errors.length ? 'Ngày dự kiến không hợp lệ' : message)).toBeInTheDocument()
    expect(failedMarks()).toHaveLength(1)
    expect(toasts.error).not.toHaveBeenCalledWith(OFFLINE_MESSAGE)
  })

  it('ô chọn Người phụ trách và ô mã dự trù cũng giữ giá trị vừa chọn, vừa gõ', async () => {
    await openPage()
    const owner = await screen.findByRole('combobox', { name: 'Người phụ trách' })
    const before = owner.textContent!
    fireEvent.click(owner)
    const name = getMockDb().users.find((user) => (user.id === 2 || user.id === 3) && !before.includes(user.name))!.name
    const other = (await screen.findAllByRole('button', { name: new RegExp(name) })).at(-1)!
    onlineManager.setOnline(false)
    fireEvent.click(other)
    await waitFor(() => expect(failedMarks()).toHaveLength(1))
    expect(owner).toHaveTextContent(name)

    onlineManager.setOnline(true)
    fireEvent.click(screen.getByRole('button', { name: /^Chi tiết.*dòng 1$/ }))
    const dialog = await screen.findByRole('dialog')
    const ref = await within(dialog).findByRole('textbox', { name: 'Đã dự trù nhãn (mã yêu cầu)' })
    onlineManager.setOnline(false)
    typeAndLeave(ref, 'YC-01')
    expect(await within(dialog).findByText('Chưa lưu được')).toBeInTheDocument()
    expect(ref).toHaveValue('YC-01')
  })
})
