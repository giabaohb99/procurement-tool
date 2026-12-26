import { ORDER_FIXTURES } from '../fixtures/production-orders'
import { REQUEST_FIXTURES } from '../fixtures/production-requests'
import { MOCK_COMPANIES, MOCK_PROCESSORS, MOCK_PRODUCTS, MOCK_USERS } from './mock-catalog'
import type { MockState } from './mock-types'

/**
 * Kho dữ liệu mẫu trong bộ nhớ. Hàm mock ở `api/` đọc và GHI thẳng vào đây (tạo, sửa, đổi trạng thái)
 * để màn chạy thử như thật trong một phiên; tải lại trang là về dữ liệu gốc. Bài kiểm gọi
 * `resetMockDb()` trong `beforeEach` để không dính dữ liệu của bài trước.
 */
function freshState(): MockState {
  return structuredClone({
    products: MOCK_PRODUCTS,
    processors: MOCK_PROCESSORS,
    companies: MOCK_COMPANIES,
    users: MOCK_USERS,
    requests: REQUEST_FIXTURES,
    orders: ORDER_FIXTURES,
    comments: [
      { id: 1, entity: 'production_request', entity_id: 12, by_name: 'Nhân viên kinh doanh 1', at: '2026-12-01T09:15:00', body: 'Ưu tiên HH-A giao trước ngày 20/12.' },
      { id: 2, entity: 'production_order', entity_id: 31, by_name: 'Chuyên viên Sản xuất 1', at: '2026-12-03T10:00:00', body: 'Đã gửi đơn cho nơi gia công qua thư.' },
    ],
    files: [
      { id: 1, entity: 'production_order', entity_id: 31, doc_type: 'processor_order', name: 'don-gui-noi-gia-cong-00031.xlsx', at: '2026-12-03', by_name: 'Chuyên viên Sản xuất 1' },
      { id: 2, entity: 'production_order', entity_id: 31, doc_type: 'invoice', name: 'hoa-don-0001234.pdf', at: '2026-12-18', by_name: 'Chuyên viên Sản xuất 1' },
      { id: 3, entity: 'production_order', entity_id: 31, doc_type: 'handover', name: 'bien-ban-giao-nhan-2012.pdf', at: '2026-12-20', by_name: 'Chuyên viên Sản xuất 1' },
      { id: 4, entity: 'production_order', entity_id: 31, doc_type: 'mockup', name: 'mockup-nhan-a.pdf', at: '2026-12-02', by_name: 'Chuyên viên Sản xuất 1' },
      { id: 5, entity: 'production_request', entity_id: 12, doc_type: 'mockup', name: 'mockup-hh-a.pdf', at: '2026-12-01', by_name: 'Nhân viên kinh doanh 1' },
    ],
    seq: { yc: 28, dh: 52, PN: 140, PC: 60, PX: 20 },
  })
}

/** Đơn 31 có đơn giá gia công và hai yêu cầu thanh toán, đúng thẻ Công nợ của bản mẫu 1.1. */
function withPayables(base: MockState): MockState {
  const order31 = base.orders.find((order) => order.id === 31)
  if (order31) {
    order31.lines[0].unit_price = 1000
    order31.payment_requests = [
      { id: 21, code: 'YCTT00021', date: '2026-12-21', amount: 2_000_000, status: 4, creator_name: 'Chuyên viên Sản xuất 1', note: 'Thanh toán gia công đợt 1' },
      { id: 24, code: 'YCTT00024', date: '2026-12-24', amount: 500_000, status: 2, creator_name: 'Chuyên viên Sản xuất 1', note: 'Thanh toán gia công đợt 2' },
    ]
  }
  return base
}

let state: MockState | null = null

export function getMockDb(): MockState {
  state ??= withPayables(freshState())
  return state
}

export function resetMockDb(): void {
  state = withPayables(freshState())
}
