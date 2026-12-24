import type { SerialRanges } from '../types/stock-matrix'

/** Dải gọn máy chủ trả (plan 261223 R6): *IT001 → IT003, IT007* và *5 seri khác*. Trống thì chuỗi rỗng. */
export function serialRangesText(value: SerialRanges | null | undefined): string {
  const ranges = (value?.ranges ?? []).filter(Boolean).join(', ')
  const more = value?.more ?? 0
  if (!more) return ranges
  return ranges ? `${ranges} và ${more} seri khác` : `${more} seri`
}
