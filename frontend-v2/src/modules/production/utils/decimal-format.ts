import { appConfig } from '@/core/config/app-config'

type DecimalInput = string | number | null | undefined

const PLAIN_NUMBER = /^([+-]?)(\d+)(?:\.(\d+))?$/

/** Nhóm hàng nghìn bằng dấu phân cách của locale, xử lý trên CHUỖI nên số lớn không mất chữ số. */
function groupThousands(digits: string, separator: string): string {
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, separator)
}

/** Dấu nhóm và dấu thập phân của locale hiện hành (vi-VN: `.` và `,`). */
function localeSeparators(): { group: string; decimal: string } {
  const parts = new Intl.NumberFormat(appConfig.locale).formatToParts(1000.5)
  return {
    group: parts.find((p) => p.type === 'group')?.value ?? '.',
    decimal: parts.find((p) => p.type === 'decimal')?.value ?? ',',
  }
}

/**
 * Hiện một số thập phân backend trả (lượng, hệ số, tỷ lệ) mà KHÔNG làm mất chữ số.
 *
 * - `null`, `undefined`, chuỗi rỗng: trả `null`; ô gọi hàm tự hiện `<span>—</span>` (bảng nuốt chuỗi trần `'—'`, xem `docs/ui/table.md`).
 * - Chuỗi số (`"999999999999.999999"`, `"1.500000"`, `"-0.5"`): xử lý bằng chuỗi, không qua `Number`: bỏ số 0 đuôi phần lẻ, nhóm
 *   hàng nghìn, dấu thập phân theo locale. Không làm tròn, không cắt số lẻ.
 * - Số (`number`): đổi bằng `String(value)` rồi đi cùng đường chuỗi; dạng mũ (`1e-7`) rơi xuống `toLocaleString`.
 * - Chuỗi không phải số: trả NGUYÊN chuỗi (không bao giờ làm ô thành trống). Chỉ gọi cho ô biết chắc là số.
 */
export function formatDecimal(value: DecimalInput): string | null {
  if (value === null || value === undefined || value === '') return null
  const text = typeof value === 'number' ? String(value) : value.trim()
  const match = PLAIN_NUMBER.exec(text)
  if (!match) {
    if (typeof value === 'number' && Number.isFinite(value)) {
      return value.toLocaleString(appConfig.locale, { maximumFractionDigits: 20 })
    }
    return typeof value === 'string' ? value : String(value)
  }
  const [, sign, intPart, fracPart = ''] = match
  const { group, decimal } = localeSeparators()
  const frac = fracPart.replace(/0+$/, '')
  const intText = groupThousands(intPart.replace(/^0+(?=\d)/, ''), group)
  const isZero = /^0*$/.test(intPart) && frac === ''
  return `${isZero ? '' : sign === '-' ? '-' : ''}${intText}${frac ? decimal + frac : ''}`
}

/**
 * Câu quy đổi cặp mã nhà cung cấp: `1 thùng = 24 chai`. Thiếu đơn vị thì thay bằng cụm chung (không bỏ trống);
 * hệ số trống hay không phải số thì trả `null` để ô tự hiện gạch.
 */
export function factorSentence(
  theirUnit: string | null | undefined,
  factor: DecimalInput,
  stockUnit: string | null | undefined,
): string | null {
  const shown = formatDecimal(factor)
  if (shown === null) return null
  return `1 ${theirUnit?.trim() || 'đơn vị bên họ'} = ${shown} ${stockUnit?.trim() || 'đơn vị tồn'}`
}
