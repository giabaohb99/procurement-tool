import type { MaterialPlanRow } from '../types/production-order'

/** Dòng vật tư lập YCMH được: còn thiếu sau khi trừ tồn khả dụng, đang về và phần đã lập YCMH. */
export function isPurchasable(row: Pick<MaterialPlanRow, 'shortage' | 'suggest_buy'>): boolean {
  return row.shortage > 0 || row.suggest_buy > 0
}

/**
 * SL đề xuất điền sẵn cho một vật tư trên hộp *Lập yêu cầu mua NVL*: lấy `suggest_buy` của máy chủ (đã trừ phần đã lập YCMH,
 * làm tròn lên số nguyên); máy chủ chưa đề xuất (0) mà vẫn thiếu thì lấy đúng số thiếu, làm tròn lên. Không bao giờ âm.
 */
export function defaultPurchaseQty(row: Pick<MaterialPlanRow, 'shortage' | 'suggest_buy'>): number {
  if (row.suggest_buy > 0) return row.suggest_buy
  return row.shortage > 0 ? Math.ceil(row.shortage) : 0
}

/**
 * Gom các dòng đã chọn thành phần thân gửi `POST /{id}/purchase-requests`: bỏ dòng SL ≤ 0 hoặc không phải số (người dùng
 * xóa trắng ô), mã chọn trùng chỉ tính một lần (không nhân đôi số mua). Trả mảng rỗng khi không còn gì để mua — nơi gọi
 * chặn nút Lập.
 */
export function buildPurchaseItems(
  selected: readonly string[],
  qtyByCode: Readonly<Record<string, number>>,
): { material_code: string; qty: number }[] {
  return [...new Set(selected)]
    .map((material_code) => ({ material_code, qty: Number(qtyByCode[material_code]) || 0 }))
    .filter((item) => Number.isFinite(item.qty) && item.qty > 0)
}
