/** Mã số máy chủ giữ là vị trí cộng 1: 1 Mới, 2 Xử lý. */
export const REQUEST_KIND_OPTIONS = ['Mới', 'Xử lý'] as const

type RequestTextField =
  | 'bdm_btp_code'
  | 'other_material_note'
  | 'customer_material_note'

/** Các ô chữ Kinh doanh gõ trong popup dòng, đúng chữ trên bản mẫu. */
export const REQUEST_TEXT_FIELDS: { key: RequestTextField; label: string; maxLength: number }[] = [
  { key: 'bdm_btp_code', label: 'Mã BDM BTP (Kinh doanh chọn)', maxLength: 50 },
  { key: 'other_material_note', label: 'Vật tư khác (ngoài chai, túi, nhãn, thùng, NDT)', maxLength: 500 },
  { key: 'customer_material_note', label: 'NVL khách mang qua (ghi rõ chi tiết)', maxLength: 500 },
]
