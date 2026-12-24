/** Số tóm tắt trên các thẻ của trang mã (`GET /api/products/{id}/section-summary`); khóa `null` = người xem thiếu quyền. */
export interface ProductSectionSummary {
  boms: { total: number; active: number } | null
  where_used: number | null
  purchases: number
  supplier_codes: { total: number; pending: number } | null
  files: number
}
