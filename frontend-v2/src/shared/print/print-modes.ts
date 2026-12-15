/**
 * Ba chế độ in dùng chung (bao-CR-546 đặt cho bản in YCMH; bao-CR-810 phase-02 mục 13.1 dời sang `shared/print` để bản in phiếu
 * kho dùng lại). Mỗi chế độ quy về đúng cặp cờ: `taxMode` (Mẫu thuế) và `showSignature` (in tên, ảnh chữ ký).
 *
 * Hai mẫu riêng của thu mua và hàm giải mã gộp cả năm mẫu ở lại `procurement/utils/purchase-request-print-template.ts`.
 */
export const PRINT_TEMPLATES = [
  { value: 'normal-signed', label: 'Mẫu thường – có chữ ký', taxMode: false, showSignature: true },
  { value: 'normal-unsigned', label: 'Mẫu thường – không chữ ký', taxMode: false, showSignature: false },
  //  Mẫu thuế để trống MỌI ô ký và thông tin người đề xuất — cờ chữ ký không còn nghĩa.
  { value: 'tax', label: 'Mẫu thuế', taxMode: true, showSignature: false },
] as const

export type CommonPrintTemplateValue = (typeof PRINT_TEMPLATES)[number]['value']

export const DEFAULT_PRINT_TEMPLATE: CommonPrintTemplateValue = 'normal-signed'

/** Tham số trên URL mang chế độ đang chọn (`?mau=`). */
export const PRINT_TEMPLATE_PARAM = 'mau'

export interface PrintMode {
  taxMode: boolean
  showSignature: boolean
}

/** Chuỗi có phải một trong ba chế độ chung không. */
export function isCommonPrintTemplate(value: string | null | undefined): value is CommonPrintTemplateValue {
  return PRINT_TEMPLATES.some((template) => template.value === value)
}

/** Chế độ đọc từ URL; thiếu hoặc lạ thì về *Mẫu thường – có chữ ký*. */
export function readCommonPrintTemplate(value: string | null | undefined): CommonPrintTemplateValue {
  return isCommonPrintTemplate(value) ? value : DEFAULT_PRINT_TEMPLATE
}

/** Chế độ → hai cờ của tờ in. */
export function resolveCommonPrintMode(value: string | null | undefined): PrintMode {
  const found = PRINT_TEMPLATES.find((template) => template.value === readCommonPrintTemplate(value))
  return { taxMode: Boolean(found?.taxMode), showSignature: Boolean(found?.showSignature) }
}
