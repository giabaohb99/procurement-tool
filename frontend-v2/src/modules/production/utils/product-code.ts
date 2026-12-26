import type { ProductCodeCheck } from '../api/product-code-api'

/**
 * bao-CR-810 (biên bản 21/12/2026, N2): luật ô Mã hàng khi TẠO MỚI — bỏ mọi khoảng trắng (đầu, cuối, giữa) và viết hoa, cùng luật
 * với `backend/app/modules/product/code_rules.py` (máy chủ là chốt thật). Gạch ngang giữ nguyên: mã từ phần mềm kế toán có gạch.
 */
export function normalizeProductCode(text: string | null | undefined): string {
  return (text ?? '').replace(/\s+/g, '').toUpperCase()
}

/** duoc-CR-917: chữ không dấu, số và `. - _ /`; cùng luật với `is_valid_product_code` ở máy chủ. */
const PRODUCT_CODE_PATTERN = /^[A-Z0-9][A-Z0-9._/-]*$/

/** Câu báo mã có ký tự không được dùng; ô trống hoặc mã đúng thì chuỗi rỗng. */
export function getProductCodeFormatError(code: string): string {
  return code && !PRODUCT_CODE_PATTERN.test(code)
    ? 'Mã hàng chỉ gồm chữ không dấu, số và các dấu . - _ / (bắt đầu bằng chữ hoặc số)'
    : ''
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
