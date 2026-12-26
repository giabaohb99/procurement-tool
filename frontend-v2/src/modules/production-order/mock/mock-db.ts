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
    seq: { yc: 28, dh: 52, PN: 140, PC: 60, PX: 20 },
  })
}

let state: MockState | null = null

export function getMockDb(): MockState {
  state ??= freshState()
  return state
}

export function resetMockDb(): void {
  state = freshState()
}
