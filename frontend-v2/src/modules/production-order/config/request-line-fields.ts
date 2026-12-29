/** Thứ tự trong mảng là mã số máy chủ giữ (0, 1). */
export const LABEL_APPROVAL_OPTIONS = ['Chưa duyệt', 'Đã duyệt'] as const
export const PACKAGING_SURVEY_OPTIONS = ['Chưa khảo sát', 'Đã khảo sát'] as const

/** Loại yêu cầu của dòng (plan điều 59): mã số theo luật trạng thái chung, bắt buộc, mặc định Mới. */
export const REQUEST_KIND = { NEW: 1, REWORK: 2 } as const
export const REQUEST_KIND_OPTIONS = [
  { value: REQUEST_KIND.NEW, label: 'Mới' },
  { value: REQUEST_KIND.REWORK, label: 'Xử lý' },
] as const

/** Máy chủ trả mã số; bản cũ còn trả chữ thì đổi như luật chuyển dữ liệu của điều 59: chữ *Xử lý* là 2, còn lại là 1. */
export function parseRequestKind(value: number | string | null | undefined): number {
  if (value === REQUEST_KIND.REWORK || value === String(REQUEST_KIND.REWORK)) return REQUEST_KIND.REWORK
  if (typeof value === 'string' && value.trim().toLowerCase() === 'xử lý') return REQUEST_KIND.REWORK
  return REQUEST_KIND.NEW
}

export function requestKindLabel(value: number | string | null | undefined): string {
  const kind = parseRequestKind(value)
  return REQUEST_KIND_OPTIONS.find((option) => option.value === kind)?.label ?? ''
}

type RequestTextField =
  | 'bdm_btp_code'
  | 'label_plan_ref'
  | 'semi_plan_ref'
  | 'other_material_note'
  | 'customer_material_note'

/** Các ô chữ Kinh doanh gõ trong popup dòng, đúng chữ trên bản mẫu. */
export const REQUEST_TEXT_FIELDS: { key: RequestTextField; label: string; maxLength: number }[] = [
  { key: 'bdm_btp_code', label: 'Mã BDM BTP (Kinh doanh chọn)', maxLength: 50 },
  { key: 'label_plan_ref', label: 'Đã dự trù nhãn, mã yêu cầu', maxLength: 100 },
  { key: 'semi_plan_ref', label: 'Đã dự trù BTP, mã yêu cầu', maxLength: 100 },
  { key: 'other_material_note', label: 'Vật tư khác (ngoài chai, túi, nhãn, thùng, NDT)', maxLength: 500 },
  { key: 'customer_material_note', label: 'NVL khách mang qua (ghi rõ chi tiết)', maxLength: 500 },
]
