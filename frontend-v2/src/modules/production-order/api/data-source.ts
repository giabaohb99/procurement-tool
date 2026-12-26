/**
 * MỘT CHỖ ĐỔI giữa dữ liệu mẫu và API thật của Yêu cầu / Đơn hàng sản xuất.
 *
 * Chủ dự án cho dựng màn ngay bằng dữ liệu mẫu (26/12/2026), nối API sau. Mỗi hàm ở `api/` hỏi
 * `isMock(khu)`: `'mock'` thì đọc kho dữ liệu mẫu trong bộ nhớ (`mock/`), `'api'` thì gọi máy chủ
 * qua `@/core/api` đúng đường của `hop-dong-api.md`. Máy chủ xong khu nào thì đổi khu đó sang
 * `'api'` ở đây, rồi xóa hàm mẫu tương ứng.
 *
 * Bài kiểm chạy trên kho mẫu thì tự đặt lại khu cần dùng về `'mock'` ở đầu tệp (xem `pages/*.test.tsx`), vì các
 * khu đã sang `'api'` mà bài kiểm không có máy chủ.
 */
export type DataSourceArea = 'request' | 'order' | 'receipt' | 'progress' | 'approval' | 'payable'

export const DATA_SOURCE: Record<DataSourceArea, 'mock' | 'api'> = {
  request: 'api',
  order: 'api',
  receipt: 'api',
  progress: 'api',
  approval: 'api',
  //  Công nợ nơi gia công (plan điều 25, 49): máy chủ Agent 5 dcc088a98.
  payable: 'api',
}

export function isMock(area: DataSourceArea): boolean {
  return DATA_SOURCE[area] === 'mock'
}
