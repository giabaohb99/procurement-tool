import { appRoutes } from '@/shared/constants/app-routes'

/** Khổ tem in. `perPage` là số tem trên một trang giấy: cuộn tem thì mỗi tem một trang. */
export const LABEL_SIZES = [
  { value: 'roll', label: 'Cuộn tem 50 x 30 mm', width: 50, height: 30, page: '50mm 30mm', columns: 1, perPage: 1 },
  { value: 'a4', label: 'Giấy A4, 24 tem 70 x 37 mm', width: 70, height: 37, page: 'A4', columns: 3, perPage: 24 },
] as const

export type LabelSize = (typeof LABEL_SIZES)[number]
export type LabelKind = 'qr' | 'barcode'

export const MAX_LABEL_PRODUCTS = 30
export const MAX_COPIES = 200

/** Mã vạch Code 128 chỉ chứa chữ không dấu; dài hơn mức này thì vạch mảnh quá, máy in tem in ra không quét được. */
const MAX_LINEAR_LENGTH = 16

export const canUseLinearBarcode = (code: string) => /^[\x20-\x7e]+$/.test(code) && code.length <= MAX_LINEAR_LENGTH

/** Đường mở trang in tem cho một hay nhiều mã. */
export const buildLabelUrl = (ids: readonly number[]) => `${appRoutes.production.productLabelPrint}?ids=${ids.join(',')}`

/** `?ids=1,2,3` thành danh sách id, bỏ chữ lạ và id lặp. */
export function parseLabelIds(text: string | null): number[] {
  const ids = (text ?? '').split(',').filter((part) => /^[1-9]\d*$/.test(part)).map(Number)
  return [...new Set(ids)].slice(0, MAX_LABEL_PRODUCTS)
}

/** Số tem người dùng gõ, kẹp trong khoảng cho phép; ô trống là 0. */
export const clampCopies = (text: string) => Math.min(MAX_COPIES, Math.max(0, Math.trunc(Number(text)) || 0))

/** Trải số tem của từng mã rồi chia theo trang giấy. */
export function paginateLabels<T>(items: readonly { item: T; copies: number }[], perPage: number): T[][] {
  const flat = items.flatMap(({ item, copies }) => Array.from({ length: copies }, () => item))
  return Array.from({ length: Math.ceil(flat.length / perPage) }, (_, page) => flat.slice(page * perPage, (page + 1) * perPage))
}
