/**
 * Kiểu dữ liệu định mức sản phẩm (duoc-CR-814, `/api/boms*`), dựng theo `bom/serializer.py` và `bom/explode_types.py`.
 *
 * Trường số (lượng, hệ số, tỷ lệ) khai `Decimal`: backend trả Decimal qua `jsonable_encoder` nên có thể về dạng số hay chuỗi; chỗ hiện
 * luôn đi qua `formatDecimal` (utils/decimal-format.ts), không bao giờ `Number(...)` rồi làm tròn.
 */

/** Số thập phân backend trả về; có thể là số hoặc chuỗi, trống là `null`. */
export type Decimal = string | number | null

/** Cảnh báo của chi tiết một bản (tính lúc đọc, không lưu, không chặn). */
export interface BomWarning {
  code: string
  message: string
  line_no?: number | null
}

/** Dòng danh sách `GET /api/boms` và đầu phiếu của chi tiết. */
export interface BomSummary {
  id: number
  code: string
  product_id: number
  product_code: string
  product_name: string
  version_no: number
  replaces_bom_id: number | null
  /** 1 nháp, 2 chờ duyệt, 3 hiệu lực, 4 hết hiệu lực (`BOM_STATUS`). */
  status: number
  status_label: string
  is_default: boolean
  processor_id: number | null
  processor_name: string
  carton_qty: Decimal
  box_qty: Decimal
  base_qty: Decimal
  base_unit_id: number | null
  base_unit_name: string
  density: Decimal
  /** 1 nội bộ, 2 thuế (`BOM_PURPOSE`). */
  purpose: number
  purpose_label: string
  company_id: number | null
  company_name: string
  valid_from: string | null
  valid_to: string | null
  note: string
  line_count: number
  /** Số dòng chưa có mã thành phần (không tính dòng nơi gia công lo). */
  unnamed_line_count: number
  created_at: string
  updated_at: string
  /** Người sửa cuối (id, 0 = hệ thống); `updated_by_name` chỉ có ở chi tiết một bản (duoc-CR-824, BE-2). */
  updated_by?: number
  /** Bản còn phần người xem chưa được cấp quyền (duoc-CR-933): không nhân bản, lập bản sửa, đổi sang hiệu lực được. */
  content_hidden?: boolean
}

export interface BomLine {
  id: number
  bom_id: number
  line_no: number
  line_role: number
  line_role_label: string
  component_id: number | null
  component_code: string
  component_name: string
  component_text: string
  component_bom_id: number | null
  qty: Decimal
  qty_basis: number
  qty_basis_label: string
  unit_id: number | null
  unit_name: string
  density: Decimal
  loss_pct: Decimal
  supplied_by: number
  supplied_by_label: string
  same_as_product_id: number | null
  note: string
  /** Mã và tên mã cùng ruột, mã bản được ghim (duoc-CR-824, BE-10); máy chủ cũ chưa trả thì thiếu, hiện số id. */
  same_as_product_code?: string
  same_as_product_name?: string
  component_bom_code?: string
  /** Người xem có được sửa dòng này không (chỉ nói về quyền, không nói về trạng thái của bản). */
  can_edit?: boolean
}

/** Chi tiết một bản: đầu phiếu kèm dòng và cảnh báo. Chỉ người có `bom.read` gọi được. */
export interface BomDetail extends BomSummary {
  lines: BomLine[]
  warnings: BomWarning[]
  /** Tên người sửa cuối (họ tên nhân sự, không có thì email). */
  updated_by_name?: string
  /** Chữ ký các dòng (16 ký tự); gửi lại là `expected_signature` khi lưu dòng để chặn ghi đè dòng người khác vừa sửa. */
  lines_signature?: string
  /** Tên các phần đang bị giấu; `lines` đã bỏ các dòng của phần đó. */
  hidden_parts?: string[]
  /** Khóa của các loại nội dung người xem sửa được ở bản này. */
  editable_types?: string[]
}

/**
 * Một dòng gửi cho `PUT /api/boms/{id}/lines`: ĐÚNG 14 khóa của `BomLineItem` ở máy chủ (khóa lạ là 400, khóa vắng lấy mặc định
 * chứ không giữ giá trị cũ nên luôn gửi đủ 14). Số là CHUỖI chuẩn hoặc `null` (xem `utils/decimal-text.ts`); `id` null là dòng mới.
 */
export interface BomLinePayload {
  id: number | null
  line_no: number
  line_role: number
  component_id: number | null
  component_text: string
  component_bom_id: number | null
  qty: string | null
  qty_basis: number
  unit_id: number | null
  density: string | null
  loss_pct: string | null
  supplied_by: number
  same_as_product_id: number | null
  note: string
}

export interface BomListResult {
  total: number
  items: BomSummary[]
}

/** Một dòng kết quả bung: KHÔNG có `id`, không có tên thành phần, không có `*_label`; `warnings` của dòng là mã trần. */
export interface BomExplodeLine {
  level: number
  parent_product_code: string
  component_code: string
  component_text: string
  line_roles: number[]
  qty: Decimal
  unit_name: string
  supplied_by: number
  effective_supplied_by: number
  child_bom_id: number | null
  is_stock_item: boolean
  warnings: string[]
}

export interface BomExplodeWarning {
  code: string
  message: string
  product_code: string
}

export interface BomExplodeResult {
  lines: BomExplodeLine[]
  warnings: BomExplodeWarning[]
}

export interface BomExplodeRequest {
  qty: number | string
  levels?: number
}

/** Tham số lọc `GET /api/boms`. `status` lặp được. */
export interface BomListParams {
  product_id?: number
  status?: number[]
  processor_id?: number
  purpose?: number
  company_id?: number
  is_default?: boolean
  q?: string
  /** Bốn lọc nâng cao của danh sách định mức (duoc-CR-824, BE-5). `item_role`: loại mã của sản phẩm được làm ra (0 đến 5). */
  item_role?: number
  /** `true`: chỉ bản còn dòng chưa có mã thành phần; `false`: chỉ bản không còn. */
  has_unnamed_lines?: boolean
  /** `true`: chỉ bản thay của bản khác; `false`: chỉ bản gốc. */
  is_revision?: boolean
  /** Khoảng ngày sửa, `yyyy-mm-dd`, gồm cả hai đầu. */
  updated_from?: string
  updated_to?: string
  /** Chỉ bản đang dùng bộ hao hụt này (duoc-CR-924). */
  waste_set_id?: number
  /** Chỉ bản có dòng dùng mã này (duoc-CR-943). */
  component_id?: number
  /** Quy cách thùng đúng bằng số này. */
  carton_qty?: number
  /** Thời hạn theo hai cột ngày hiệu lực, không xét trạng thái. */
  validity?: string
  /** Bản dùng được ít nhất một ngày trong khoảng này, `yyyy-mm-dd`. */
  valid_from?: string
  valid_to?: string
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page?: number
  page_size?: number
}

/** Tải `POST /api/boms` (lập bản nháp mới). Trống `code` thì máy chủ tự sinh `BDM_<mã>_<NN>`. */
export interface BomCreatePayload {
  product_id: number
  code?: string
  processor_id?: number | null
  purpose: number
  company_id?: number | null
  carton_qty?: number
  box_qty?: number
  base_qty?: string
  base_unit_id?: number | null
  density?: string | null
  valid_from?: string | null
  valid_to?: string | null
  note?: string
}

/** Tải `PATCH /api/boms/{id}`: chỉ các ô đổi. */
export interface BomHeaderPatch {
  processor_id?: number | null
  purpose?: number
  company_id?: number | null
  carton_qty?: number
  box_qty?: number
  base_qty?: string | null
  base_unit_id?: number | null
  density?: string | null
  valid_from?: string | null
  valid_to?: string | null
  note?: string
}

/** Kết quả *Lập bản sửa*: `created` false là bản thay đã có sẵn (200). */
export interface BomReviseResult {
  bom: BomDetail
  created: boolean
  message: string
}
