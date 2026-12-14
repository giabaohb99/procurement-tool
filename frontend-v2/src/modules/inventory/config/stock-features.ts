/**
 * Công tắc tính năng của phân hệ Kho đang chờ máy chủ. Một chỗ duy nhất: máy chủ có đường thì đổi sang `true`, không phải
 * dò từng màn.
 *
 * - `qcDone`: nút *Kiểm xong* ở kho con Chờ kiểm gọi `POST /api/stock/subs/{id}/qc-done`, đường này thuộc cụm (c) của
 *   bao-CR-810 phần A, máy chủ CHƯA có (rà phần B, N2). Bật khi cụm (c) lên; trong lúc chờ, hàng ra khỏi Chờ kiểm đi bằng
 *   *Chuyển giữa kho con*.
 */
export const STOCK_FEATURES = {
  qcDone: false,
}
