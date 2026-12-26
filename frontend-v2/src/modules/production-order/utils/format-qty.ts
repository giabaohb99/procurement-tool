import { toNumber } from '../types/common'

const FORMATTER = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 3 })

/** `"3000.000"` thành `3.000`; số lẻ giữ tối đa ba chữ số. */
export function formatQty(value: string | number | null | undefined): string {
  return FORMATTER.format(toNumber(value))
}
