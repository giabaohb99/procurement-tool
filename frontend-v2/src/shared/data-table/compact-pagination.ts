/**
 * Kiểu gọn cho bảng nằm trong thẻ của trang chi tiết (plan 261229 mục 5): 10, 20, 50 dòng, ghi *1–10 trong 247*, từ 10 dòng trở
 * xuống thì không hiện thanh nào. Dùng: `pagination={{ ...COMPACT_PAGINATION, page, ... }}`, cỡ trang đầu là
 * `COMPACT_PAGE_SIZE`.
 */
export const COMPACT_PAGE_SIZE = 10
export const COMPACT_PAGINATION = { pageSizeOptions: [10, 20, 50], showRange: true, hideWhenShort: true } as const
