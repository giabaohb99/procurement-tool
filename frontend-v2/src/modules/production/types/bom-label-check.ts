/** Kết quả `GET /api/products/{id}/bom-label-check` (duoc-CR-928): các định mức của mã thiếu nhãn hoặc có nhãn khác tên. */
export interface BomLabelLine {
  line_id: number
  line_no: number
  component_id: number | null
  code: string
  name: string
}

export interface BomLabelProblem {
  id: number
  code: string
  status: number
  status_label: string
  /** `missing`: bản không có dòng Nhãn; `different`: tên nhãn khác với `expected_names`. */
  problem: 'missing' | 'different'
  labels: BomLabelLine[]
  /** Đang hiệu lực mà chưa có đơn sản xuất nào dùng: đổi thẳng mã nhãn được, không cần lập bản sửa (duoc-CR-937). */
  can_fix_label: boolean
}

export interface BomLabelCheck {
  /** Tên nhãn nhiều bản đang dùng nhất và bản mang tên đó; trống khi chưa bản nào có nhãn. */
  expected_names: string[]
  expected_labels: BomLabelLine[]
  expected_bom_code: string
  /** Mọi bản đang mang đúng tên chuẩn (gồm cả `expected_bom_code`). */
  matching_bom_codes: string[]
  /** Chỉ các bản cần sửa; rỗng là mọi bản đã khớp. */
  items: BomLabelProblem[]
}
