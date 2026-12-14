/**
 * Quy một số lượng theo đơn vị lẻ ra số thùng chẵn cộng phần lẻ, theo quy cách thùng ở định mức bao bì (vd 24 chai / thùng).
 * Trả `null` khi chưa khai quy cách thùng (0) — khi đó không quy ra thùng được. Số âm (tồn âm) quy theo trị tuyệt đối rồi giữ dấu.
 */
export function splitCartons(
  qty: number,
  cartonQty: number,
): { cartons: number; loose: number } | null {
  if (!Number.isFinite(qty) || !Number.isFinite(cartonQty) || cartonQty <= 0) return null
  const sign = qty < 0 ? -1 : 1
  const abs = Math.abs(qty)
  const cartons = Math.floor(abs / cartonQty)
  //  Làm tròn 3 số lẻ như số lượng của hệ (DECIMAL(18,3)) để không lòi 4.999999.
  const loose = Math.round((abs - cartons * cartonQty) * 1000) / 1000
  return { cartons: sign * cartons, loose: sign * loose }
}
