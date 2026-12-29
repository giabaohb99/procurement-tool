/** Kết quả `GET /api/products/{id}/bom-label-check` (duoc-CR-928): các định mức của mã thiếu nhãn hoặc có nhãn khác tên. */
export interface BomLabelProblem {
  id: number
  code: string
  status: number
  status_label: string
  /** `missing`: bản không có dòng Nhãn; `different`: tên nhãn khác với `expected_names`. */
  problem: 'missing' | 'different'
  labels: { line_no: number; code: string; name: string }[]
}

export interface BomLabelCheck {
  /** Tên nhãn nhiều bản đang dùng nhất và bản mang tên đó; trống khi chưa bản nào có nhãn. */
  expected_names: string[]
  expected_bom_code: string
  /** Chỉ các bản cần sửa; rỗng là mọi bản đã khớp. */
  items: BomLabelProblem[]
}
