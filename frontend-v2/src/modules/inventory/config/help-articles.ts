/**
 * Nút **Hướng dẫn** trên các màn Kho: màn nào mở bài HDSD nào ở Trung tâm trợ giúp.
 *
 * Help Center không có khóa riêng cho bài: đường dẫn là SLUG sinh từ TIÊU ĐỀ bài
 * (`help-center/src/lib/help-slug.tsx`, tra slug -> bài ngay trên client). Vì thế ở
 * đây ghi đúng tiêu đề bài trong `backend/scripts/seed_help_kho.py` (hằng NHAN, LAP…)
 * rồi sinh slug bằng cùng một luật. Đổi tiêu đề bài ở seed mà quên sửa ở đây thì bài
 * kiểm `help-articles.test.ts` báo đỏ, không để liên kết chết âm thầm.
 *
 * Màn không có bài thì không khai, nút không hiện.
 */
export const HELP_ARTICLES = {
  /** NHAN */
  receiving: 'Kho — Nhận hàng theo đơn mua hàng (ĐMH)',
  /** LAP */
  stockDoc: 'Kho — Lập phiếu nhập, xuất, chuyển, điều chỉnh',
  /** XEM_TON: Kho tổng và Tồn kho */
  stock: 'Kho — Xem tồn: Kho tổng, Tồn kho và màn một kho',
  /** MOT_MA */
  stockItem: 'Kho — Chi tiết một mã và biểu đồ Hàng vào ra',
  /** DON_VI */
  unitSuggestion: 'Kho — Điền đơn vị cho mã chưa có đơn vị',
  /** BAO_CAO */
  stockReport: 'Kho — Màn Báo cáo kho và ô chọn mẫu báo cáo',
  /** THIET_LAP */
  warehouse: 'Kho — Thêm kho, ngăn riêng, giao thủ kho, mức tối thiểu',
  /** LOAI */
  stockReason: 'Kho — Màn Loại nhập xuất',
} as const

export type HelpArticleKey = keyof typeof HELP_ARTICLES

/** Y hệt `slugify()` của help-center (và của seed): bỏ dấu, đổi đ/Đ, còn lại gom về [a-z0-9-]. */
export function slugify(text: string): string {
  return text
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

/**
 * Địa chỉ Trung tâm trợ giúp của môi trường này, hoặc `null` khi không khai `VITE_HELP_URL`.
 *
 * Không dùng `appConfig.helpCenterUrl`: chỗ đó rơi về `http://localhost:8082` khi trống, máy
 * không chạy Help Center sẽ thấy nút dẫn tới trang hỏng. Đọc lúc gọi (không lúc nạp tệp) để
 * bài kiểm đổi được biến môi trường.
 */
export function helpCenterBase(): string | null {
  const raw = (import.meta.env.VITE_HELP_URL ?? '').trim()
  return raw ? raw.replace(/\/+$/, '') : null
}

/** Đường dẫn bài HDSD của một màn, hoặc `null` khi môi trường không có Trung tâm trợ giúp. */
export function helpArticleUrl(article: HelpArticleKey): string | null {
  const base = helpCenterBase()
  return base ? `${base}/${slugify(HELP_ARTICLES[article])}` : null
}
