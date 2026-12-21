import type { ProductCodeCheck } from '../api/product-code-api'

/**
 * bao-CR-810 (biên bản 21/12/2026, N2): luật ô Mã hàng khi TẠO MỚI — bỏ mọi khoảng trắng (đầu, cuối, giữa) và viết hoa, cùng luật
 * với `backend/app/modules/product/code_rules.py` (máy chủ là chốt thật). Gạch ngang giữ nguyên: mã từ phần mềm kế toán có gạch.
 */
export function normalizeProductCode(text: string | null | undefined): string {
  return (text ?? '').replace(/\s+/g, '').toUpperCase()
}

/** Trần độ dài của mã hàng, khớp `String(50)` của `tab_product.code`. */
export const PRODUCT_CODE_MAX_LENGTH = 50

/** Câu hỏi lại trước khi tạo: mã không sửa được sau khi tạo. */
export function buildCreateCodeQuestion(code: string): string {
  return `Mã hàng không sửa được sau khi tạo. Tạo mã ${code}?`
}

/** Câu báo trùng dưới ô Mã hàng: nói rõ mã có sẵn kèm tên (biên bản 21/12/2026, N3). */
export function duplicateCodeMessage(found: Pick<ProductCodeCheck, 'product_code' | 'product_name'>): string {
  return `Mã ${found.product_code} đã có: ${found.product_name}`
}
