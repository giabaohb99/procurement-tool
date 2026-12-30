import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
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
const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (e: string, a: string) => state.perms.has(`${e}.${a}`),
    canAccess: () => true,
  }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import { MOCK_VIEWER } from '../mock/mock-catalog'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

//  Bài chạy trên kho mẫu.
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'
DATA_SOURCE.payable = 'mock'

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

const card = async () =>
  (await screen.findByText('Công nợ nơi gia công')).closest('[data-slot="card"]') as HTMLElement

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  MOCK_VIEWER.canPrice = true
  MOCK_VIEWER.canViewPrice = true
  state.perms = new Set([
    'production_order.read',
    'production_price.read',
    'production_price.write',
    'payment_request.create',
    'payment_request.read',
  ])
})

describe('Thẻ Công nợ nơi gia công (plan điều 25, 49; dữ liệu mẫu)', () => {
  it('bốn số, khoản theo phiếu nhập, yêu cầu thanh toán như bản mẫu 1.1', async () => {
    openPage(31)
    const body = await card()
    expect(await within(body).findByText('Còn nợ 1.000.000 đ')).toBeInTheDocument()
    expect(within(body).getByText('Phải trả nơi gia công').nextSibling).toHaveTextContent(
      '3.000.000 đ',
    )
    expect(within(body).getByText('Đã đề nghị thanh toán').nextSibling).toHaveTextContent(
      '2.500.000 đ',
    )
    expect(within(body).getByText('Đã trả').nextSibling).toHaveTextContent('2.000.000 đ')
    expect(within(body).getByText('PN00120')).toBeInTheDocument()
    expect(within(body).getByText('Yêu cầu thanh toán (2 phiếu)')).toBeInTheDocument()
    expect(within(body).getByRole('link', { name: 'YCTT00021' })).toHaveAttribute(
      'href',
      appRoutes.finance.paymentRequestDetail(21),
    )
    expect(within(body).getByText('Đã chi')).toBeInTheDocument()
  })

  it('sửa đơn giá rồi rời ô thì khoản phải trả tính lại', async () => {
    openPage(31)
    const body = await card()
    const input = await within(body).findByLabelText('Đơn giá gia công HH-A (đ, không bắt buộc)')
    fireEvent.change(input, { target: { value: '1.200' } })
    fireEvent.blur(input)
    await waitFor(() =>
      expect(getMockDb().orders.find((o) => o.id === 31)!.lines[0].unit_price).toBe(1200),
    )
    expect(await within(body).findByText('Còn nợ 1.600.000 đ')).toBeInTheDocument()
  })

  it('gõ đơn giá rồi bấm Enter cũng lưu, như rời ô', async () => {
    openPage(31)
    const body = await card()
    const input = await within(body).findByLabelText('Đơn giá gia công HH-A (đ, không bắt buộc)')
    input.focus()
    fireEvent.change(input, { target: { value: '1.300' } })
    fireEvent.keyDown(input, { key: 'Enter' })
    await waitFor(() =>
      expect(getMockDb().orders.find((o) => o.id === 31)!.lines[0].unit_price).toBe(1300),
    )
  })

  it('thuế suất theo nơi gia công (chỉ xem) cộng vào khoản phải trả', async () => {
    const { MOCK_PROCESSOR_VAT } = await import('../api/production-payable-mock')
    MOCK_PROCESSOR_VAT[1] = 8
    openPage(31)
    const body = await card()
    expect(await within(body).findByText('Còn nợ 1.240.000 đ')).toBeInTheDocument()
    expect(within(body).getByText('8%')).toBeInTheDocument()
    expect(within(body).queryByLabelText(/Thuế suất/)).toBeNull()
    MOCK_PROCESSOR_VAT[1] = null
  })

  it('chỉ có quyền lập yêu cầu thanh toán, không có quyền xem tiền (plan 57): thẻ chỉ chỉ sang Tài chính, không gọi công nợ', async () => {
    const payableApi = await import('../api/production-payable-api')
    const spy = vi.spyOn(payableApi, 'getOrderPayables')
    state.perms = new Set([
      'production_order.read',
      'payment_request.create',
      'payment_request.read',
    ])
    MOCK_VIEWER.canViewPrice = false
    openPage(31)
    const body = await card()
    expect(
      within(body).getByText(/ở màn Yêu cầu thanh toán của phân hệ Tài chính/),
    ).toBeInTheDocument()
    expect(within(body).queryByText('PN00120')).toBeNull()
    expect(within(body).queryByRole('button', { name: /Tạo yêu cầu thanh toán/ })).toBeNull()
    expect(spy).not.toHaveBeenCalled()
    spy.mockRestore()
  })

  it('không có quyền đơn giá: không có thẻ Công nợ', async () => {
    state.perms = new Set(['production_order.read'])
    MOCK_VIEWER.canViewPrice = false
    openPage(31)
    await screen.findByRole('heading', { name: 'DHSX00031' })
    expect(screen.queryByText('Công nợ nơi gia công')).toBeNull()
  })

  it('chỉ có quyền xem đơn giá (không write): đơn giá là ô khóa', async () => {
    state.perms = new Set(['production_order.read', 'production_price.read'])
    MOCK_VIEWER.canPrice = false
    openPage(31)
    const body = await card()
    await within(body).findByText('PN00120')
    expect(within(body).queryByLabelText('Đơn giá gia công HH-A (đ, không bắt buộc)')).toBeNull()
    expect(within(body).queryByRole('button', { name: /Tạo yêu cầu thanh toán/ })).toBeNull()
  })

  it('máy chủ trả can_create_payment_request false: không có nút Tạo yêu cầu thanh toán dù có quyền', async () => {
    const { MOCK_PAYABLE_EXTRA } = await import('../api/production-payable-mock')
    MOCK_PAYABLE_EXTRA.canCreate = false
    openPage(31)
    const body = await card()
    await within(body).findByText('PN00120')
    expect(within(body).queryByRole('button', { name: /Tạo yêu cầu thanh toán/ })).toBeNull()
    MOCK_PAYABLE_EXTRA.canCreate = undefined
  })

  it('khoản giữ số (plan điều 50): dòng ghi giữ số, đầu thẻ có câu nhắc', async () => {
    const { MOCK_PAYABLE_EXTRA } = await import('../api/production-payable-mock')
    MOCK_PAYABLE_EXTRA.keptFirst = true
    openPage(31)
    const body = await card()
    expect(await within(body).findByText('(giữ số)')).toBeInTheDocument()
    expect(within(body).getByRole('status')).toHaveTextContent('xử lý với Tài chính')
    MOCK_PAYABLE_EXTRA.keptFirst = false
  })
})
