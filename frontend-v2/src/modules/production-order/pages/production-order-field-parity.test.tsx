import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`), canAccess: () => true }),
}))
vi.mock('@/core/auth/use-auth', () => ({ useAuth: () => ({ user: { id: 2, employee_id: 2, full_name: 'Người lập' } }) }))

import { appRoutes } from '@/shared/constants/app-routes'
import { DATA_SOURCE } from '../api/data-source'
import * as orderMock from '../api/production-order-mock'
import { resetMockDb } from '../mock/mock-db'
import type { ProductionOrderDetail } from '../types/production-order'
import { ProductionOrderDetailPage } from './production-order-detail-page'
import { ProductionOrderFormPage } from './production-order-form-page'

DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'
DATA_SOURCE.payable = 'mock'

const routes = appRoutes.production
const BASE_ID = 40

/** Sáu trạng thái chủ dự án so với nhau (plan điều 72); dựng từ cùng một đơn để chỉ khác nhau ở trạng thái. */
const OPEN = { can_edit: false, can_edit_dates: true, can_edit_sent_date: true, can_edit_texts: true, can_edit_owner: true }
const STATES: Record<string, Partial<ProductionOrderDetail>> = {
  nháp: { status: 10, approval_state: 1, approved_at: null, sent_date: null, actions: { ...OPEN, can_edit: true, can_edit_sent_date: false } },
  'đang duyệt': { status: 10, approval_state: 2, approved_at: null, sent_date: null, actions: { ...OPEN, can_edit_sent_date: false } },
  'đang làm': { status: 40, approval_state: 3, actions: OPEN },
  'hoàn thành': { status: 90, approval_state: 3, closed: true, actions: { can_edit_texts: true } },
  'đã hủy': { status: 180, approval_state: 3, actions: { can_edit_texts: true } },
}

const DIRECT = { request_line_id: null, request_code: '', request_info: null, wish_processor_name: '', need_date: null }

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.orderNew, element: <ProductionOrderFormPage /> },
      { path: `${routes.orders}/:id`, element: <ProductionOrderDetailPage /> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
}

/** Mọi nhãn trường và tên nhóm trong thẻ *Thông tin chung*, đúng thứ tự trên màn. */
async function fieldLabels(): Promise<string[]> {
  await screen.findByText('Kiểm tra NCC')
  const card = screen.getByText('Thông tin chung').closest('[data-slot="card"]')!
  const labels = [...card.querySelectorAll('[data-slot="label"], h3')].map((node) => node.textContent!.replace('*', '').trim())
  return labels.filter((label) => label !== 'Thông tin chung')
}

/** Mọi trường của chi tiết dòng 1. Sắp theo chữ vì các mốc ngày xếp theo ngày nên thứ tự được khác nhau. */
async function lineLabels(): Promise<string[]> {
  fireEvent.click(await screen.findByRole('button', { name: /^(Chi tiết|Thông tin sản phẩm).*dòng 1$/ }))
  const dialog = await screen.findByRole('dialog')
  await within(dialog).findByText('Phân loại')
  const texts = [
    ...[...dialog.querySelectorAll('[data-slot="label"], h3')].map((node) => node.textContent!),
    ...[...dialog.querySelectorAll('ol li')].map((node) => node.querySelector('p')!.textContent!),
    ...[...dialog.querySelectorAll('[role="progressbar"]')].map((node) => node.getAttribute('aria-label')!),
  ]
  //  Bỏ phần đổi theo dòng: đơn vị tính, số lần nhập.
  return [...new Set(texts.map((text) => text.replace(/ \((?!mã yêu cầu).*\)/, '').trim()))].sort()
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  vi.restoreAllMocks()
  state.perms = new Set(['production_order.read', 'production_order.create', 'production_order.write', 'production_price.read'])
})

/** Nhãn cột đọc theo bảng, bỏ dấu bắt buộc; hai cột không phải số liệu thì bỏ. */
const columnNames = (table: HTMLElement) =>
  [...table.querySelectorAll('thead th')].map((node) => node.textContent!.replace('*', '').trim()).filter((name) => name && !['No.', 'Sản phẩm', 'Chi tiết', 'Thao tác'].includes(name))

describe('Popup dòng là bản chi tiết đầy đủ của bảng Sản phẩm (chủ dự án 31/12)', () => {
  it.each(['nháp', 'đang duyệt', 'đang làm', 'hoàn thành'])('%s: mọi cột ngoài bảng đều có trong popup', async (name) => {
    const base = await orderMock.mockGetOrder(BASE_ID)
    const lines = base.lines.map((line) => ({ ...line, unit_price: '1000' }))
    vi.spyOn(orderMock, 'mockGetOrder').mockImplementation(async () => ({ ...base, processor_vat_rate: '0.08', lines, ...STATES[name] }))
    openPage(routes.orderDetail(BASE_ID))
    const open = await screen.findByRole('button', { name: /^(Chi tiết|Thông tin sản phẩm).*dòng 1$/ })
    const columns = columnNames(open.closest('table')!)
    expect(columns).toContain('Đơn giá gia công')
    const labels = await lineLabels()
    //  Đơn nháp gọi cột số đặt là *Chai, gói*.
    const missing = columns.map((column) => (column === 'Chai, gói' ? 'Số đặt' : column)).filter((column) => !labels.some((label) => label.startsWith(column)))
    expect(missing).toEqual([])
  })
})

describe.each([
  ['đơn từ yêu cầu', false],
  ['đơn lập trực tiếp', true],
])('Thông tin chung cùng một bộ trường ở mọi trạng thái: %s', (_name, direct) => {
  it('trang tạo, nháp, đang duyệt, đang làm, hoàn thành, đã hủy: cùng nhãn, cùng thứ tự', async () => {
    const base = await orderMock.mockGetOrder(BASE_ID)
    const lines = direct
      ? base.lines.map((line) => ({ ...line, ...DIRECT }))
      : base.lines
    let current: Partial<ProductionOrderDetail> = {}
    vi.spyOn(orderMock, 'mockGetOrder').mockImplementation(async () => ({
      ...base,
      processor_vat_rate: '0.08',
      requests: direct ? [] : base.requests,
      lines,
      ...current,
    }))

    openPage(routes.orderNew)
    const seen: Record<string, string[]> = { 'trang tạo': await fieldLabels() }
    for (const [name, patch] of Object.entries(STATES)) {
      cleanup()
      current = patch
      openPage(routes.orderDetail(BASE_ID))
      seen[name] = await fieldLabels()
    }

    expect(seen['nháp'].length).toBeGreaterThan(20)
    for (const [name, labels] of Object.entries(seen)) expect(labels, name).toEqual(seen['nháp'])
    expect(seen['nháp']).toContain('Thuế suất gia công (%)')
  })

  it('chi tiết dòng ở nháp, đang duyệt, đang làm, hoàn thành, đã hủy: cùng một bộ trường (plan điều 74)', async () => {
    const seen: Record<string, string[]> = {}
    const base = await orderMock.mockGetOrder(BASE_ID)
    const lines = base.lines.map((line) => ({ ...line, unit_price: '1000', ...(direct && DIRECT) }))
    let current: Partial<ProductionOrderDetail> = {}
    vi.spyOn(orderMock, 'mockGetOrder').mockImplementation(async () => ({ ...base, processor_vat_rate: '0.08', lines, ...current }))
    const realLine = orderMock.mockGetOrderLine
    vi.spyOn(orderMock, 'mockGetOrderLine').mockImplementation(async (...args) => ({ ...(await realLine(...args)), ...(direct && DIRECT) }))
    for (const [name, patch] of Object.entries(STATES)) {
      cleanup()
      current = patch
      openPage(routes.orderDetail(BASE_ID))
      seen[name] = await lineLabels()
    }
    for (const [name, labels] of Object.entries(seen)) expect(labels, name).toEqual(seen['nháp'])
    for (const label of ['Còn lại chưa SX', 'Đã trả hàng', 'Hóa đơn chưa nhận hàng về', 'Đã SX', 'Dự kiến có hàng', 'Đơn giá gia công', 'Thương hiệu']) {
      expect(seen['nháp']).toContain(label)
    }
    //  Mở lần lượt nhiều trang nên cần lâu hơn giờ mặc định khi máy đang nặng.
  }, 30_000)
})
