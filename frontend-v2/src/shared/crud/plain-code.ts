import type { CrudFormField } from './types'

/**
 * bao-CR-810 — luật MÃ của danh mục lập tay (Kho, Đơn vị tính, Phân loại VTBB...): chỉ chữ cái không dấu và chữ số
 * viết liền, vd `NLDEGO`. Cùng luật với `backend/app/core/code_format.py`; backend vẫn là chốt thật (422).
 *
 * Chỉ áp cho mã MỚI: ô mã khai `readonlyOnEdit` nên lúc sửa nó thành chữ thường, mã cũ có gạch không bị bắt lỗi.
 */
export const PLAIN_CODE_PATTERN = /^[A-Za-z0-9]+$/

export const PLAIN_CODE_MESSAGE = 'Mã chỉ gồm chữ không dấu và số viết liền, không dùng dấu gạch, khoảng trắng'

export const PLAIN_CODE_RULE: NonNullable<CrudFormField['pattern']> = {
  value: PLAIN_CODE_PATTERN,
  message: PLAIN_CODE_MESSAGE,
}

/** Mã hợp luật (chuỗi rỗng là KHÔNG hợp — ô bỏ trống do `required` lo). */
export function isPlainCode(value: string): boolean {
  return PLAIN_CODE_PATTERN.test(value)
}
