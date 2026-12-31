import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAccess: () => true }) }))

import { DATA_SOURCE } from '../api/data-source'
import { getProductionOrder } from '../api/production-order-api'
import { orderHeadStatus } from '../config/order-status'
import { resetMockDb } from '../mock/mock-db'
import type { ProductionOrderDetail } from '../types/production-order'
import { OrderAttention, OrderHeadBadge } from './order-head'
import { OrderInfoCard } from './order-info-card'

DATA_SOURCE.order = 'mock'

async function sample(patch: Partial<ProductionOrderDetail> = {}, linePatch: object = {}): Promise<ProductionOrderDetail> {
  const order = await getProductionOrder(40)
  return { ...order, ...patch, lines: order.lines.map((line) => ({ ...line, ...linePatch })) }
}
const show = (node: React.ReactNode) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>{node}</MemoryRouter>
    </QueryClientProvider>,
  )
const card = (order: ProductionOrderDetail) => show(<OrderInfoCard order={order} onPatch={vi.fn()} onPatchDates={vi.fn()} />)
/** Cả ô chỉ xem (nhãn và giá trị) theo nhãn. */
const fact = (label: string) => screen.getByText(label).parentElement
const attention = (order: ProductionOrderDetail, isDraft = false) =>
  show(<OrderAttention order={order} processorName={order.processor_name} isDraft={isDraft} />)

beforeEach(() => resetMockDb())

describe('Thông tin chung của đơn đã gửi (plan điều 63, 72)', () => {
  it('dự kiến muộn so với ngày yêu cầu sớm nhất: ghi ngay dưới ô ngày', async () => {
    card(await sample({ expected_date: '2027-01-24' }, { need_date: '2027-01-20' }))
    expect(screen.getByText('Muộn 4 ngày').closest('p')).toHaveTextContent('Muộn 4 ngày so với yêu cầu')
    expect(screen.getByText('20/01/2027')).toBeInTheDocument()
  })

  it('đúng hẹn thì chỉ ghi Đúng hẹn, không kèm so với yêu cầu', async () => {
    card(await sample({ expected_date: '2027-01-20' }, { need_date: '2027-01-20' }))
    expect(screen.getByText('Đúng hẹn').closest('p')).toHaveTextContent(/^Đúng hẹn$/)
  })

  it('đơn không từ yêu cầu: không có mốc yêu cầu, không so sớm muộn', async () => {
    card(await sample({ expected_date: '2027-01-24' }, { need_date: null }))
    expect(fact('Yêu cầu sẵn kho')).toHaveTextContent('Chưa có')
    expect(screen.queryByText(/so với yêu cầu/)).toBeNull()
  })

  it('trường chưa có giá trị vẫn hiện nhãn và nói rõ chưa có gì', async () => {
    const empty = { approved_at: null, material_ready_all_date: null, last_receipt_date: null, last_return_date: null }
    const { unmount } = card(await sample({ ...empty, split_from: null }))
    expect(fact('Ngày đủ duyệt 7 bộ phận')).toHaveTextContent('Chưa đủ duyệt')
    expect(fact('Ngày đủ NVL theo bộ phận')).toHaveTextContent('Bộ phận chưa ghi đủ')
    expect(fact('NCC nhập kho gần nhất')).toHaveTextContent('Chưa nhập')
    expect(fact('Nhận hàng về gần nhất')).toHaveTextContent('Chưa nhận')
    expect(fact('Tách từ đơn')).toHaveTextContent(/Không$/)
    unmount()
    card(await sample({ split_from: { id: 9, code: 'DHSX00009' } }))
    expect(screen.getByRole('link', { name: 'DHSX00009' })).toBeInTheDocument()
  })

  it('kiểm tra NCC: đúng, khác nơi đề xuất kèm mã hàng, không có nơi đề xuất', async () => {
    const line = { request_line_id: 1, request_code: 'YCSX00001', product_code: 'HH-A' }
    const first = card(await sample({ processor_name: 'Nơi A' }, { ...line, wish_processor_name: 'Nơi A' }))
    expect(fact('Kiểm tra NCC')).toHaveTextContent('Đúng nơi đề xuất')
    first.unmount()
    const second = card(await sample({ processor_name: 'Nơi A' }, { ...line, wish_processor_name: 'Nơi B' }))
    expect(fact('Kiểm tra NCC')).toHaveTextContent('Khác nơi đề xuất: HH-A')
    second.unmount()
    card(await sample({}, { request_line_id: null, request_code: '', wish_processor_name: '' }))
    expect(fact('Kiểm tra NCC')).toHaveTextContent('Không có nơi đề xuất')
    expect(fact('Từ yêu cầu')).toHaveTextContent('Lập trực tiếp')
  })

  it('giờ lập tới giây, máy chủ trả giờ UTC thì đổi sang giờ Việt Nam', async () => {
    card(await sample({ created_at: '2026-12-26T08:56:03' }))
    expect(fact('Ngày giờ lập đơn')).toHaveTextContent('26/12/2026 15:56:03')
  })

  it('thuế suất chỉ hiện khi máy chủ trả, đơn đã gửi thì chỉ xem', async () => {
    const first = card(await sample({ processor_vat_rate: '0.08' }))
    expect(fact('Thuế suất gia công (%)')).toHaveTextContent('8')
    expect(screen.queryByRole('textbox', { name: 'Thuế suất gia công (%)' })).toBeNull()
    first.unmount()
    const second = card(await sample({ processor_vat_rate: '0' }))
    expect(fact('Thuế suất gia công (%)')).toHaveTextContent('0')
    second.unmount()
    card(await sample())
    expect(screen.queryByText('Thuế suất gia công (%)')).toBeNull()
  })

  it('số ngày gửi đơn NCC kèm nhãn Trễ đơn', async () => {
    card(await sample({ sent_date: '2026-12-27', delay_days: 8, warning: 'late' }))
    expect(fact('Số ngày gửi đơn NCC')).toHaveTextContent('8 ngàyTrễ đơn')
  })

  it('chỉ xem: không ô nào có khung nhập, không chữ Tự lưu', async () => {
    const { container } = card(await sample({ actions: {} }))
    expect(container.querySelectorAll('input, textarea, .bg-locked')).toHaveLength(0)
    expect(screen.queryByText('Tự lưu')).toBeNull()
  })
})

describe('Đầu trang đơn', () => {
  const base = { status: 10, status_label: 'Chưa gửi đơn', status_mode: 1, closed: false, approval_state: 1, approval_done: 0, approval_total: 7 }
  it('một nhãn gộp trạng thái và tình trạng duyệt', () => {
    expect(orderHeadStatus(base).label).toBe('Nháp')
    //  Nháp mà đã có ngày dự kiến (máy tính ra Đã có lịch SX) vẫn là Nháp.
    expect(orderHeadStatus({ ...base, status: 40, status_label: 'Đã có lịch SX' }).label).toBe('Nháp')
    expect(orderHeadStatus({ ...base, approval_state: 2, approval_done: 2 }).label).toBe('Đang duyệt 2/7')
    expect(orderHeadStatus({ ...base, approval_state: 3 }).label).toBe('Đủ duyệt, chờ gửi đơn')
    expect(orderHeadStatus({ ...base, approval_state: 4 }).label).toBe('Bị trả lại')
    expect(orderHeadStatus({ ...base, approval_state: 3, status: 80, status_label: 'Đang nhận hàng' }).label).toBe('Đang nhận hàng')
    expect(orderHeadStatus({ ...base, status: 180, status_label: 'Hủy đơn' }).label).toBe('Hủy đơn')
    expect(orderHeadStatus({ ...base, status_mode: 2, status: 130, status_label: 'Kiểm tra nhãn' }).label).toBe('Kiểm tra nhãn')
  })

  it('đặt tay: rê chuột vào nhãn thấy ai đặt và lý do', async () => {
    show(<OrderHeadBadge order={await sample({ status_mode: 2, manual_by_name: 'Người A', manual_reason: 'chờ nhãn' })} />)
    expect(screen.getByTitle(/Trạng thái do Người A đặt.*chờ nhãn/)).toBeInTheDocument()
  })
})

describe('Dải Cần chú ý', () => {
  const quiet = { warning: null, qty_invoiced_not_received_total: '0', closed: false, status_mode: 1 as const, status: 60 }
  it('không có việc gì thì không có dòng nào', async () => {
    const { container } = attention(await sample(quiet, { wish_processor_name: '' }))
    expect(container.textContent).toBe('')
  })

  it('mỗi việc một câu; mã hàng trùng chỉ kể một lần', async () => {
    attention(await sample({ ...quiet, warning: 'late', sent_date: null, delay_days: 8, qty_invoiced_not_received_total: '1100' }, { wish_processor_name: 'Nơi khác', product_code: 'HH-A' }))
    expect(screen.getByText('Đã 8 ngày chưa gửi nơi gia công')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công khác nơi Kinh doanh đề xuất: HH-A')).toBeInTheDocument()
    expect(screen.getByText('Đã nhận hóa đơn nhưng hàng chưa về: 1.100')).toBeInTheDocument()
  })

  it('đơn nháp không nhắc trễ gửi; đơn đã hủy không nhắc gì', async () => {
    const { container, unmount } = attention(await sample({ ...quiet, warning: 'late' }, { wish_processor_name: '' }), true)
    expect(container.textContent).toBe('')
    unmount()
    expect(attention(await sample({ ...quiet, warning: 'late', status: 180 })).container.textContent).toBe('')
  })
})
