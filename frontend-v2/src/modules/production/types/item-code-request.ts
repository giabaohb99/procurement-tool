import type { AttributeValueInput } from './item-master'

/**
 * Phiếu khai mã mới có duyệt (kế hoạch 261128 P2, CN-SX-03). Số của `status`, `reason_kind` khớp bộ mã sinh ở
 * `shared/constants/statuses.ts` (ITEM_CODE_REQUEST_STATUS, ITEM_CODE_REQUEST_REASON).
 */
export type ItemCodeRequest = {
  id: number
  /** Số phiếu (KMM...). */
  code: string
  code_type_id: number
  code_type_code?: string
  code_type_name?: string
  /** Mã hệ gợi ý theo quy tắc của loại — chỉ tham khảo (tạm chốt A2: MISA tạo mã trước). */
  proposed_code: string
  name: string
  invoice_name: string
  unit: string
  hh_code: string
  attributes: AttributeValueInput[] | null
  reason_kind: number
  note: string
  status: number
  requester_name?: string
  department_id: number
  company_id: number
  approval_instance_id: number
  /** Lý do lần trả lại / hủy gần nhất. */
  decision_note: string
  misa_code: string
  misa_at: string | null
  product_id: number
  created_by: number
  created_at: string | null
  updated_at: string | null
}

export type ItemCodeRequestInput = {
  code_type_id: number
  name: string
  invoice_name: string
  unit: string
  hh_code: string
  attributes: AttributeValueInput[]
  reason_kind: number
  note: string
}
