/** Thứ tự trong mảng là mã số máy chủ giữ (0, 1). */
export const LABEL_APPROVAL_OPTIONS = ['Chưa duyệt', 'Đã duyệt'] as const
export const PACKAGING_SURVEY_OPTIONS = ['Chưa khảo sát', 'Đã khảo sát'] as const

type RequestTextField =
  | 'request_kind'
  | 'bdm_btp_code'
  | 'label_plan_ref'
  | 'semi_plan_ref'
  | 'other_material_note'
  | 'customer_material_note'

/** Các ô chữ Kinh doanh gõ trong popup dòng, đúng chữ trên bản mẫu. */
export const REQUEST_TEXT_FIELDS: { key: RequestTextField; label: string; maxLength: number }[] = [
  { key: 'request_kind', label: 'Loại yêu cầu (Mới hoặc Xử lý)', maxLength: 50 },
  { key: 'bdm_btp_code', label: 'Mã BDM BTP (Kinh doanh chọn)', maxLength: 50 },
  { key: 'label_plan_ref', label: 'Đã dự trù nhãn, mã yêu cầu', maxLength: 100 },
  { key: 'semi_plan_ref', label: 'Đã dự trù BTP, mã yêu cầu', maxLength: 100 },
  { key: 'other_material_note', label: 'Vật tư khác (ngoài chai, túi, nhãn, thùng, NDT)', maxLength: 500 },
  { key: 'customer_material_note', label: 'NVL khách mang qua (ghi rõ chi tiết)', maxLength: 500 },
]
