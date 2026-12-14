/**
 * Chữ thương hiệu của sổ kho theo luật nhập mới (bao-CR-810, `70c8dca1c`): mọi lối nhập ghi thương hiệu của mã, mã chưa có thì
 * DEGO. Dòng tồn cũ không thương hiệu (`brand_id` null, vd hàng Giữ hộ) vẫn còn, ghi *Chưa có thương hiệu*; bỏ hẳn chữ cũ
 * *Dùng chung*. Màn ưu tiên nhãn máy chủ gửi, chỉ dùng các chữ ở đây khi máy chủ để trống.
 */

/** Dòng tồn / ô lọc thương hiệu `brand_id` null (ô lọc gửi `brand_id=0`). */
export const NO_BRAND_LABEL = 'Chưa có thương hiệu'

/** Mã chưa gán thương hiệu ở màn nhận hàng: cùng chữ ô lọc của máy chủ. */
export const RECEIPT_NO_BRAND_LABEL = 'Chưa có thương hiệu (nhập kho là DEGO)'

/** Ô thương hiệu để trống ở phiếu nhập lập tay: máy chủ điền khi lưu (`resolve_receipt_brand`). */
export const RECEIPT_BRAND_HINT = 'Theo mã (chưa có thì DEGO)'

/** Mục trống của ô *Thương hiệu nhận* (phiếu chuyển): để trống là giữ thương hiệu của bên giao. */
export const KEEP_SOURCE_BRAND_LABEL = 'Giữ thương hiệu nguồn'

/** Tên thương hiệu máy chủ gửi; trống thì *Chưa có thương hiệu*. */
export function formatBrandName(name: string | null | undefined): string {
  return name || NO_BRAND_LABEL
}
