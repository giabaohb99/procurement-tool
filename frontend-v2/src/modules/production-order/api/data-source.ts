/**
 * MỘT CHỖ ĐỔI giữa dữ liệu mẫu và API thật của Yêu cầu / Đơn hàng sản xuất.
 *
 * Chủ dự án cho dựng màn ngay bằng dữ liệu mẫu (26/12/2026), nối API sau. Mỗi hàm ở `api/` hỏi
 * `isMock(khu)`: `'mock'` thì đọc kho dữ liệu mẫu trong bộ nhớ (`mock/`), `'api'` thì gọi máy chủ
 * qua `@/core/api` đúng đường của `hop-dong-api.md`. Máy chủ xong khu nào thì đổi khu đó sang
 * `'api'` ở đây, rồi xóa hàm mẫu tương ứng.
 *
 * Bài kiểm của màn KHÔNG dựa vào bảng này: chúng mock `@/core/api` hoặc gọi thẳng kho mẫu.
 */
export type DataSourceArea = 'request' | 'order' | 'receipt' | 'progress' | 'approval'

export const DATA_SOURCE: Record<DataSourceArea, 'mock' | 'api'> = {
  request: 'mock',
  order: 'mock',
  receipt: 'mock',
  progress: 'mock',
  approval: 'mock',
}

export function isMock(area: DataSourceArea): boolean {
  return DATA_SOURCE[area] === 'mock'
}
