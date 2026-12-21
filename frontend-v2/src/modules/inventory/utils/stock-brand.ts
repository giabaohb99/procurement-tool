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

/** Mã thương hiệu mặc định của sổ kho, như `receipt_brand.DEFAULT_BRAND_CODE` của máy chủ. */
export const DEFAULT_BRAND_CODE = 'DEGO'

/**
 * Id thương hiệu DEGO trong danh mục (so mã không phân biệt hoa thường, lấy id nhỏ nhất như máy chủ); danh mục chưa có hoặc
 * người xem không đọc được danh mục thì `null`. Không ghi cứng id: mỗi DB một id.
 */
export function findDefaultBrandId(brands: readonly { id: number; code: string }[]): number | null {
  const ids = brands.filter((brand) => brand.code.trim().toUpperCase() === DEFAULT_BRAND_CODE).map((brand) => brand.id)
  return ids.length ? Math.min(...ids) : null
}

/**
 * Chữ khi mã thương hiệu không còn trong danh mục và máy chủ cũng không trả tên (thương hiệu đã bị xóa). Không bao giờ hiện mã
 * trơn kiểu `#1` (soát dev 21/12, phiếu PX00009).
 */
export function deletedBrandLabel(id: number): string {
  return `Thương hiệu đã xóa (mã ${id})`
}

/**
 * Gộp tên thương hiệu máy chủ trả kèm từng dòng phiếu (`brand_name`, `to_brand_name`) vào danh mục đã nạp. Danh mục cần quyền
 * `product.read`: người xem thiếu quyền đó, hoặc danh mục chưa tải xong, thì ô thương hiệu vẫn ra TÊN thay vì mã. Mã đã có trong
 * danh mục giữ nguyên tên của danh mục.
 */
export function withLineBrands<T extends { id: number; code: string; name: string }>(
  brands: readonly T[],
  lines: readonly { brand_id: number | null; brand_name?: string; to_brand_id: number | null; to_brand_name?: string }[],
): (T | { id: number; code: string; name: string })[] {
  const known = new Set(brands.map((b) => b.id))
  const extra: { id: number; code: string; name: string }[] = []
  const add = (id: number | null, name: string | undefined) => {
    if (!id || !name || known.has(id)) return
    known.add(id)
    extra.push({ id, code: '', name })
  }
  for (const line of lines) {
    add(line.brand_id, line.brand_name)
    add(line.to_brand_id, line.to_brand_name)
  }
  return extra.length ? [...brands, ...extra] : [...brands]
}

/** Tên thương hiệu máy chủ gửi; trống thì *Chưa có thương hiệu*. */
export function formatBrandName(name: string | null | undefined): string {
  return name || NO_BRAND_LABEL
}
