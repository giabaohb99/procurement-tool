/**
 * Số thập phân dạng CHUỖI cho ô nhập định mức (duoc-CR-824, quyết 7). Máy chủ gửi `Decimal` thành SỐ JSON (`0.1`, `1e-07`), nên
 * mọi giá trị nhận về chuẩn hóa thành chuỗi MỘT lần lúc khởi state; từ đó đến lúc gửi đi chỉ là chuỗi, không qua `Number`.
 * Trống (`null`) khác `0`: dòng nơi gia công lo được để trống lượng, còn `0` bị máy chủ từ chối (phải lớn hơn 0).
 *
 * Giới hạn: giá trị trên 15 chữ số có nghĩa đã bị làm tròn ở đường đọc của máy chủ (số thật của phòng dưới 10 chữ số).
 */

/** Số lẻ tối đa theo cột: lượng 6, tỷ trọng và lượng gốc 4, hao hụt 2. */
export const DECIMAL_PLACES = { qty: 6, density: 4, baseQty: 4, lossPct: 2 } as const

const PLAIN_DECIMAL = /^\d+(\.\d+)?$/

/** Bỏ số 0 thừa cuối phần lẻ, dấu chấm lẻ loi và số 0 đầu phần nguyên (`007` là `7`, `0,5` giữ `0.5`); `-0` về `0`. */
function trimZeros(text: string): string {
  const noTail = text.includes('.') ? text.replace(/0+$/, '').replace(/\.$/, '') : text
  const trimmed = noTail.replace(/^(-?)0+(?=\d)/, '$1')
  return trimmed === '' || trimmed === '-0' ? '0' : trimmed
}

export interface NormalizedDecimal {
  value: string | null
  /** Giá trị gốc có nhiều số lẻ hơn cột nên bị làm tròn (vd `1e-07` ở cột 6 số lẻ ra `'0'`): nơi gọi hiện cảnh báo, không im lặng. */
  rounded: boolean
}

/** Số JSON hoặc chuỗi thành chuỗi chuẩn (dấu chấm, không dạng mũ, tối đa `places` số lẻ). `null` / chuỗi rỗng giữ `null`. */
export function normalizeDecimalDetailed(value: number | string | null | undefined, places: number): NormalizedDecimal {
  if (value === null || value === undefined) return { value: null, rounded: false }
  const raw = typeof value === 'string' ? value.trim() : value
  if (raw === '') return { value: null, rounded: false }
  if (typeof raw === 'string' && PLAIN_DECIMAL.test(raw)) {
    const [whole, frac = ''] = raw.split('.')
    if (frac.length <= places) return { value: trimZeros(raw), rounded: false }
    //  Nhiều số lẻ hơn cột: làm tròn qua `toFixed` (an toàn với số nhỏ dưới 15 chữ số), đánh dấu để báo.
    const fixed = Number(raw).toFixed(places)
    return { value: trimZeros(fixed), rounded: trimZeros(fixed) !== trimZeros(`${whole}.${frac}`) }
  }
  const num = typeof raw === 'number' ? raw : Number(raw)
  if (!Number.isFinite(num)) return { value: null, rounded: false }
  //  `toFixed` không bao giờ cho dạng mũ (tới 1e21), khác `String(1e-7) === '1e-7'`.
  const fixed = trimZeros(num.toFixed(places))
  return { value: fixed, rounded: Number(fixed) !== num }
}

export function normalizeDecimal(value: number | string | null | undefined, places: number): string | null {
  return normalizeDecimalDetailed(value, places).value
}

export type ParsedDecimal = { value: string | null; error?: undefined } | { value?: undefined; error: string }

/** Nhóm hàng nghìn kiểu Việt Nam: `1.000`, `1.234.567`, `1.234,5`. Bắt đầu bằng 0 (`0.125`) thì là số lẻ, không phải nhóm nghìn. */
const VI_GROUPED = /^[1-9]\d{0,2}(\.\d{3})+(,\d*)?$/

/**
 * Chuỗi người gõ thành chuỗi chuẩn: trống là `null`; `0` là `'0'`; sai thì trả lỗi để hiện dưới ô.
 * `groupThousands` (ô LƯỢNG, duoc-CR-914): `1.000` là một nghìn như ô số của Kho; còn `1,5` và `1.5` đều là một phẩy năm.
 * Không bật (tỷ trọng, hao hụt): dấu chấm luôn là thập phân, vì tỷ trọng hay gõ kiểu `1.085`.
 * ⚠️ Chuỗi CHUẨN từ máy chủ (`1.234` là một phẩy hai ba bốn) KHÔNG đưa vào đây với `groupThousands`.
 */
export function parseDecimalInput(text: string, places: number, groupThousands = false): ParsedDecimal {
  const trimmed = text.trim()
  const plain = groupThousands && VI_GROUPED.test(trimmed) ? trimmed.replaceAll('.', '') : trimmed
  const cleaned = plain.replace(',', '.')
  if (cleaned === '') return { value: null }
  if (!/^\d*\.?\d*$/.test(cleaned) || !/\d/.test(cleaned)) return { error: 'Chỉ nhập số, dùng dấu phẩy hoặc chấm cho phần lẻ' }
  const frac = cleaned.split('.')[1] ?? ''
  if (frac.length > places) return { error: `Tối đa ${places} số lẻ` }
  return { value: trimZeros(cleaned.startsWith('.') ? `0${cleaned}` : cleaned) }
}

/** Hai giá trị đã chuẩn hóa có bằng nhau không (dùng để biết *có đổi*, thay cho cờ đã sửa): trống chỉ bằng trống. */
export function decimalEquals(a: string | null | undefined, b: string | null | undefined): boolean {
  const left = normalizeDecimal(a ?? null, 6)
  const right = normalizeDecimal(b ?? null, 6)
  return left === right
}

/** Chuỗi chuẩn thành chuỗi hiện trên ô: dấu phẩy thập phân. */
export function formatDecimalInput(value: string | null): string {
  return value === null ? '' : value.replace('.', ',')
}

/**
 * Chuỗi gõ có ĐÚNG một nhóm nghìn (`1.000`): ô lượng hiểu là một nghìn, nhưng người gõ có thể muốn số lẻ 1,000 nên ô nhắc cách hiểu.
 * Hai nhóm trở lên hay đã có dấu phẩy thì rõ nghĩa, không nhắc.
 */
export function looksLikeThousandsSeparator(text: string): boolean {
  return /^[1-9]\d{0,2}\.\d{3}$/.test(text.trim())
}
