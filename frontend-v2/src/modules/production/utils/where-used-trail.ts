/**
 * Đường tra của tab *Dùng trong sản phẩm* (duoc-CR-824, B06): danh sách mã đã tra, mã đầu tiên là mã đang xem, mã cuối là mã đang được tra.
 * Giữ trên đường dẫn dạng `?wu=<id>,<id>` để gửi link hay tải lại vẫn giữ nguyên chỗ đang tra.
 */

/** Trần số tầng tra (bằng trần số tầng của định mức, `cycle_check`). */
export const MAX_TRAIL_LENGTH = 10

/**
 * Đọc đường tra từ chuỗi trên đường dẫn. Phần tử không phải số nguyên dương, trùng, hoặc quá trần thì bỏ; không có gì thì trả
 * đúng mã gốc. Mã gốc luôn đứng đầu (chuỗi gõ tay không thể đổi mã gốc của trang).
 */
export function parseTrail(raw: string | null, rootId: number): number[] {
  const trail = [rootId]
  for (const part of (raw ?? '').split(',')) {
    const id = Number(part.trim())
    if (!Number.isInteger(id) || id <= 0 || trail.includes(id)) continue
    if (trail.length >= MAX_TRAIL_LENGTH) break
    trail.push(id)
  }
  return trail
}

/** Chuỗi ghi lên đường dẫn; chỉ còn mã gốc thì `null` (xóa tham số cho link sạch). */
export function serializeTrail(trail: number[]): string | null {
  return trail.length > 1 ? trail.slice(1).join(',') : null
}

/** Thêm một tầng; không thêm khi mã đã có trong đường (tránh vòng lặp dữ liệu bẩn) hoặc đã chạm trần. */
export function pushTrail(trail: number[], id: number): number[] {
  if (trail.includes(id) || trail.length >= MAX_TRAIL_LENGTH) return trail
  return [...trail, id]
}

/** Quay lại tầng thứ `index`: cắt phần đuôi phía sau. */
export function cutTrail(trail: number[], index: number): number[] {
  return index >= 0 && index < trail.length ? trail.slice(0, index + 1) : trail
}

/** Còn thêm được tầng cho mã này không (nút *Tra tiếp* tắt khi hết chỗ hoặc mã đã nằm trong đường). */
export function canPush(trail: number[], id: number): boolean {
  return !trail.includes(id) && trail.length < MAX_TRAIL_LENGTH
}
