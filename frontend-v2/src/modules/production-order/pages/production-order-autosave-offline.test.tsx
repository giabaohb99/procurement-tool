import { onlineManager, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAccess: () => true }) }))
/** Mọi đường ghi không tới được máy chủ (mất mạng, máy chủ đang khởi động lại): lỗi không có `response`. */
const offline = vi.hoisted(() => vi.fn(async () => Promise.reject(new Error('Network Error'))))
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

describe('Ô tự lưu khi mất mạng: phải báo, không treo im lặng', () => {
  it('ngày, ghi chú, đơn giá: báo ngay tại ô, giữ chữ vừa gõ; có nút Thử lại', async () => {
    await openPage()
    onlineManager.setOnline(false)
    const date = screen.getByRole('textbox', { name: 'Ngày dự kiến có hàng' })
    typeAndLeave(date, '30/12/2026')
    expect(await screen.findByText(/Chưa lưu được\. Ngày vẫn giữ trong ô/)).toBeInTheDocument()
    expect(date).toHaveValue('30/12/2026')

    const note = screen.getByRole('textbox', { name: 'Ghi chú NCC' })
    typeAndLeave(note, 'gọi trước')
    expect(await screen.findByText(/Chưa lưu được\. Chữ vẫn giữ trong ô/)).toBeInTheDocument()
    expect(note).toHaveValue('gọi trước')

    const price = screen.getAllByRole('textbox', { name: /^Đơn giá gia công/ })[0]
    typeAndLeave(price, '1250')
    expect(await screen.findByText('Chưa lưu được, số vẫn giữ trong ô')).toBeInTheDocument()
    expect(price).toHaveValue('1250')
    expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE)
    expect(toasts.success).not.toHaveBeenCalled()

    //  Nút Thử lại gửi đúng lượt vừa hỏng: ngày, ghi chú, đơn giá.
    const retries = screen.getAllByRole('button', { name: 'Thử lại' })
    expect(retries).toHaveLength(3)
    offline.mockClear()
    fireEvent.click(retries[0])
    await waitFor(() => expect(offline).toHaveBeenCalledWith(40, { expected_date: '2026-12-30' }))
  })

  it('ô chọn (Người phụ trách, duyệt nhãn): báo và trở về số máy chủ đang giữ; ô mã dự trù giữ chữ', async () => {
    await openPage()
    const owner = await screen.findByRole('combobox', { name: 'Người phụ trách' })
    const before = owner.textContent!
    fireEvent.click(owner)
    const name = getMockDb().users.find((user) => (user.id === 2 || user.id === 3) && !before.includes(user.name))!.name
    const other = (await screen.findAllByRole('button', { name: new RegExp(name) })).at(-1)!
    onlineManager.setOnline(false)
    fireEvent.click(other)
    await waitFor(() => expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE))
    expect(owner).toHaveTextContent(before)

    onlineManager.setOnline(true)
    fireEvent.click(screen.getByRole('button', { name: /^Chi tiết.*dòng 1$/ }))
    const dialog = await screen.findByRole('dialog')
    const ref = await within(dialog).findByRole('textbox', { name: 'Đã dự trù nhãn (mã yêu cầu)' })
    onlineManager.setOnline(false)
    typeAndLeave(ref, 'YC-01')
    expect(await within(dialog).findByText('Chưa lưu được, chữ vẫn giữ trong ô')).toBeInTheDocument()
    expect(ref).toHaveValue('YC-01')
  })
})
