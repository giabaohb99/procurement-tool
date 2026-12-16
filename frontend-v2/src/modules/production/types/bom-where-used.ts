/**
 * Kiểu tra ngược định mức (`GET /api/boms/where-used`, báo cáo B06): một mã đang là thành phần của những bản định mức nào.
 * Dựng theo `bom/where_used_service.py`; `processor_name`, `unit_name` do duoc-CR-824 (BE-8) thêm.
 */
import type { Decimal } from './bom'

/** Một dòng kết quả: một dòng thành phần của một bản định mức. */
export interface BomWhereUsedItem {
  bom_id: number
  bom_code: string
  /** Mã được làm ra bởi bản này (chính là mã "cha" khi tra tiếp lên một tầng). */
  product_id: number
  product_code: string
  product_name: string
  version_no: number
  status: number
  status_label: string
  is_default: boolean
  processor_id: number | null
  /** Trống khi bản làm trong nhà (nơi làm dùng chung). */
  processor_name?: string
  purpose: number
  line_id: number
  line_no: number
  line_role: number
  line_role_label: string
  qty: Decimal
  qty_basis: number
  unit_id: number | null
  unit_name?: string
  supplied_by: number
}

export interface BomWhereUsedResult {
  total: number
  items: BomWhereUsedItem[]
}

/** Tham số tra ngược. Không gửi `status` thì máy chủ chỉ lấy bản đang hiệu lực. */
export interface BomWhereUsedParams {
  component_id: number
  status?: number[]
  default_only?: boolean
  /** 0 là nơi làm dùng chung (làm trong nhà). */
  processor_id?: number
  page?: number
  page_size?: number
}
