import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`), canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderDetailPage } from './production-order-detail-page'

//  Bài chạy trên kho mẫu.
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'
DATA_SOURCE.payable = 'mock'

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

const card = async () => (await screen.findByText('Công nợ nơi gia công')).closest('[data-slot="card"]') as HTMLElement

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  state.perms = new Set([
    'production_order.read',
    'production_price.read',
    'production_price.write',
    'payment_request.create',
    'payment_request.read',
  ])
})

const PRICE = 'Đơn giá gia công HH-A'

describe('Thẻ Công nợ nơi gia công (plan điều 64; dữ liệu mẫu)', () => {
  it('một số lớn, ba phần cộng lại đúng tổng phải trả, một bảng khoản', async () => {
    openPage(31)
    const body = await card()
    expect(within(body).getByText('Còn nợ nơi gia công').nextSibling).toHaveTextContent('1.000.000 đ')
    expect(body).toHaveTextContent('trên tổng phải trả 3.000.000 đ, không tính thuế')
    const part = (label: string) => within(body).getByText(label, { selector: 'li > span' }).parentElement!
    expect(part('Đã trả')).toHaveTextContent('2.000.000 đ')
    expect(part('Đang đề nghị')).toHaveTextContent('500.000 đ')
    expect(part('Chưa đề nghị')).toHaveTextContent('500.000 đ')
    expect(within(body).getAllByRole('table')).toHaveLength(1)
    expect(within(body).getAllByRole('link', { name: 'YCTT00021' })[0]).toHaveAttribute('href', appRoutes.finance.paymentRequestDetail(21))
    //  Không còn ô đơn giá rời trong thẻ: đơn giá ở bảng sản phẩm.
    expect(within(body).queryByRole('textbox')).toBeNull()
  })

  it('bấm dòng xem phiếu nhập, trước thuế, thuế', async () => {
    openPage(31)
    const body = await card()
    expect(within(body).queryByText('Trước thuế')).toBeNull()
    fireEvent.click(within(body).getAllByRole('button', { name: /^Chi tiết khoản/ })[0])
    expect(within(body).getByText('Phiếu nhập').nextSibling).toHaveTextContent('PN00120')
    expect(within(body).getByText('Trước thuế')).toBeInTheDocument()
  })

  it('sửa đơn giá ở bảng sản phẩm thì công nợ tính lại; Enter cũng lưu', async () => {
    openPage(31)
    const body = await card()
    const input = await screen.findByLabelText(PRICE)
    input.focus()
    fireEvent.change(input, { target: { value: '1.200' } })
    fireEvent.keyDown(input, { key: 'Enter' })
    await waitFor(() => expect(getMockDb().orders.find((o) => o.id === 31)!.lines[0].unit_price).toBe(1200))
    await waitFor(() => expect(within(body).getByText('Còn nợ nơi gia công').nextSibling).toHaveTextContent('1.600.000 đ'))
  })

  it('đơn giá gõ sai: báo tại ô, không lưu', async () => {
    openPage(31)
    const input = await screen.findByLabelText(PRICE)
    fireEvent.change(input, { target: { value: '12a' } })
    fireEvent.blur(input)
    expect(await screen.findByText('Gõ số, ví dụ 1.250')).toBeInTheDocument()
    expect(getMockDb().orders.find((o) => o.id === 31)!.lines[0].unit_price).not.toBe(12)
  })

  it('đã nhập hàng mà chưa có đơn giá: thẻ chỉ có một câu nhắc', async () => {
    getMockDb().orders.find((o) => o.id === 31)!.lines[0].unit_price = null
    openPage(31)
    const body = await card()
    expect(within(body).getByRole('status')).toHaveTextContent(/HH-A đã nhập [\d.]+ \S+ nhưng chưa có đơn giá nên chưa tính nợ/)
    expect(within(body).queryByRole('table')).toBeNull()
    expect(within(body).queryByRole('button', { name: /Tạo yêu cầu thanh toán/ })).toBeNull()
  })

  it('chưa có khoản nào, chưa nhập gì: không có thẻ', async () => {
    openPage(43)
    await screen.findByRole('heading', { name: 'DHSX00043' })
    await screen.findByText('Danh sách sản phẩm (1 dòng)')
    expect(screen.queryByText('Công nợ nơi gia công')).toBeNull()
  })

  it('chỉ có quyền lập yêu cầu thanh toán, không có quyền xem tiền (plan 57): thẻ chỉ chỉ sang Tài chính, không gọi công nợ', async () => {
    const payableApi = await import('../api/production-payable-api')
    const spy = vi.spyOn(payableApi, 'getOrderPayables')
    state.perms = new Set(['production_order.read', 'payment_request.create', 'payment_request.read'])
    openPage(31)
    const body = await card()
    expect(within(body).getByText(/ở màn Yêu cầu thanh toán của phân hệ Tài chính/)).toBeInTheDocument()
    expect(screen.queryByText('Tạm tính')).toBeNull()
    expect(spy).not.toHaveBeenCalled()
    spy.mockRestore()
  })

  it('số phiếu nhập: xem được phiếu kho thì là link mở phiếu, không thì là chữ', async () => {
    const detail = async () => {
      openPage(31)
      const body = await card()
      fireEvent.click(within(body).getAllByRole('button', { name: /^Chi tiết khoản/ })[0])
      return within(body)
    }
    const plain = await detail()
    expect(plain.getByText('PN00120')).toBeInTheDocument()
    expect(plain.queryByRole('link', { name: 'PN00120' })).toBeNull()
    cleanup()
    state.perms.add('stock_doc.read')
    const linked = await detail()
    expect(linked.getByRole('link', { name: 'PN00120' })).toHaveAttribute('href', expect.stringMatching(/^\/inventory\/docs\/\d+$/))
  })

  it('không có quyền đơn giá: không có thẻ, không có cột đơn giá', async () => {
    state.perms = new Set(['production_order.read'])
    openPage(31)
    await screen.findByRole('heading', { name: 'DHSX00031' })
    expect(screen.queryByText('Công nợ nơi gia công')).toBeNull()
    expect(screen.queryByText('Đơn giá gia công')).toBeNull()
  })

  it('có khóa xem đơn giá nhưng đơn ngoài phạm vi công ty của khóa: máy chủ trả false thì không cột, không thẻ', async () => {
    const api = await import('../api/production-order-mock')
    const real = api.mockGetOrder
    const spy = vi.spyOn(api, 'mockGetOrder').mockImplementation(async (id) => {
      const order = await real(id)
      return { ...order, actions: { ...order.actions, can_view_price: false, can_edit_price: false } }
    })
    openPage(31)
    await screen.findByRole('heading', { name: 'DHSX00031' })
    expect(screen.queryByText('Đơn giá gia công')).toBeNull()
    expect(screen.queryByText('Còn nợ nơi gia công')).toBeNull()
    expect(screen.queryByText('Thuế suất gia công (%)')).toBeNull()
    spy.mockRestore()
  })

  it('chỉ có quyền xem đơn giá: cột đơn giá là chữ', async () => {
    state.perms = new Set(['production_order.read', 'production_price.read'])
    const { MOCK_VIEWER } = await import('../mock/mock-catalog')
    MOCK_VIEWER.canPrice = false
    openPage(31)
    await card()
    expect(screen.getByText('Tạm tính')).toBeInTheDocument()
    expect(screen.queryByLabelText(PRICE)).toBeNull()
    MOCK_VIEWER.canPrice = true
  })

  it('máy chủ trả can_create_payment_request false: không có nút Tạo yêu cầu thanh toán', async () => {
    const { MOCK_PAYABLE_EXTRA } = await import('../api/production-payable-mock')
    MOCK_PAYABLE_EXTRA.canCreate = false
    openPage(31)
    expect(within(await card()).queryByRole('button', { name: /Tạo yêu cầu thanh toán/ })).toBeNull()
    MOCK_PAYABLE_EXTRA.canCreate = true
  })

  it('khoản giữ số (plan điều 50): dòng ghi giữ số, đầu thẻ có câu nhắc', async () => {
    const { MOCK_PAYABLE_EXTRA } = await import('../api/production-payable-mock')
    MOCK_PAYABLE_EXTRA.keptFirst = true
    openPage(31)
    const body = await card()
    expect(within(body).getByText('(giữ số)')).toBeInTheDocument()
    expect(within(body).getByRole('status')).toHaveTextContent('xử lý với Tài chính')
    MOCK_PAYABLE_EXTRA.keptFirst = false
  })
})
