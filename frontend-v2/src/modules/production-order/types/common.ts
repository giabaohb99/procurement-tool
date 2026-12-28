/** Kiểu dùng chung cho Yêu cầu và Đơn hàng sản xuất (hop-dong-api.md mục 2). */

export interface PageResult<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** Lỗi theo ô: `field` như `lines[1].need_date`. */
export interface ApiFieldError {
  field: string
  message: string
}

/** Cảnh báo không chặn, ví dụ ngày cần sớm hơn ngày yêu cầu. */
export interface ApiWarning {
  code: string
  message: string
}

export interface IdCode {
  id: number
  code: string
}

/** Kết quả nút Nhân bản (hợp đồng 8.5): chứng từ nháp mới và câu báo kèm mã của nó. */
export interface CopyResult extends IdCode {
  message: string
}

/** Số lượng là chuỗi thập phân (`"3000.000"`); đổi sang số bằng hàm này trước khi tính. */
export function toNumber(value: string | number | null | undefined): number {
  if (value == null || value === '') return 0
  const n = typeof value === 'number' ? value : Number(value)
  return Number.isFinite(n) ? n : 0
}
