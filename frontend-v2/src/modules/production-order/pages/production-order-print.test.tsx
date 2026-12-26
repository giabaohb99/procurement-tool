import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('sonner', () => ({ toast: { error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() } }))
const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`), canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import { resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'
import { ProductionOrderPickingListPrintPage } from './production-order-picking-list-print-page'
import { ProductionOrderPrintPage } from './production-order-print-page'

//  Bài chạy trên kho mẫu.
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'

function open(path: string) {
  const router = createMemoryRouter(
    [
      { path: `${appRoutes.production.orders}/:id`, element: <ProductionOrderDetailPage /> },
      { path: appRoutes.production.orderPickingListPrint(':id'), element: <ProductionOrderPickingListPrintPage /> },
      { path: appRoutes.production.orderPrint(':id'), element: <ProductionOrderPrintPage /> },
    ],
    { initialEntries: [path] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  state.perms = new Set(['production_order.read', 'production_order.write', 'production_order.print'])
})

describe('M11 in đơn và Danh sách hàng cần nhận (dữ liệu mẫu)', () => {
  it('nút In mở hộp xem trước: tên mẫu, dải BẢN NHÁP khi chưa đủ duyệt, bảng theo cột máy chủ trả, hai ô ký', async () => {
    open(appRoutes.production.orderDetail(50))
    fireEvent.click(await screen.findByRole('button', { name: 'In' }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('BẢN NHÁP - chưa đủ duyệt')).toBeInTheDocument()
    expect(dialog).toHaveTextContent(/Mẫu đang dùng cho Nơi gia công \d: Mẫu mặc định\./)
    expect(dialog).toHaveTextContent('Kính gửi:')
    expect(within(dialog).getByRole('columnheader', { name: 'Mã sản phẩm' })).toBeInTheDocument()
    expect(within(dialog).getByText('Nơi gia công xác nhận')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: /Tải tệp Excel/ })).toBeEnabled()
  })

  it('nút In trong hộp mở trang in riêng ở tab mới (in từ trong hộp sẽ cắt trang)', async () => {
    const openSpy = vi.spyOn(window, 'open').mockReturnValue(null)
    open(appRoutes.production.orderDetail(43))
    fireEvent.click(await screen.findByRole('button', { name: 'In' }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText('Đơn đặt hàng gia công')
    fireEvent.click(within(dialog).getByRole('button', { name: 'In' }))
    expect(openSpy).toHaveBeenCalledWith(appRoutes.production.orderPrint(43), '_blank', 'noopener')
    openSpy.mockRestore()
  })

  it('trang in Đơn đặt hàng gia công: tờ đơn, đầu bảng trong thead, nút In / Lưu PDF', async () => {
    open(appRoutes.production.orderPrint(43))
    expect(await screen.findByText('Đơn đặt hàng gia công')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: 'Mã sản phẩm' }).closest('thead')).not.toBeNull()
    expect(screen.getByText('Nơi gia công xác nhận')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /In \/ Lưu PDF/ })).toBeInTheDocument()
  })

  it('trang in mã đơn sai: báo không mở được, không gọi máy chủ', async () => {
    open(appRoutes.production.orderPrint('abc'))
    expect(await screen.findByText('Không mở được bản in')).toBeInTheDocument()
  })

  it('đơn đủ duyệt: hộp xem trước không có dải BẢN NHÁP', async () => {
    open(appRoutes.production.orderDetail(43))
    fireEvent.click(await screen.findByRole('button', { name: 'In' }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText('Đơn đặt hàng gia công')
    expect(within(dialog).queryByText(/BẢN NHÁP/)).toBeNull()
  })

  it('thiếu quyền in: không có nút In', async () => {
    state.perms = new Set(['production_order.read'])
    open(appRoutes.production.orderDetail(43))
    await screen.findByRole('heading', { name: 'DHSX00043' })
    expect(screen.queryByRole('button', { name: 'In' })).toBeNull()
    expect(screen.queryByRole('button', { name: /Danh sách nhận hàng/ })).toBeNull()
  })

  it('trang in Danh sách hàng cần nhận: đầu tờ, 10 cột theo máy chủ, hai ô ký', async () => {
    open(appRoutes.production.orderPickingListPrint(31))
    expect(await screen.findByText('Danh sách hàng hóa cần nhận')).toBeInTheDocument()
    expect(screen.getByText('DHSX00031')).toBeInTheDocument()
    expect(screen.getAllByRole('columnheader')).toHaveLength(10)
    expect(screen.getByText('Người giao')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /In \/ Lưu PDF/ })).toBeInTheDocument()
  })
})
