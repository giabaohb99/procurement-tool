/** Số của một ngày, máy ghi mỗi đêm. */
export interface ProductReportTrendPoint {
  day: string
  scanned: number
  affected: number
}

export interface ProductReportTrend {
  /** `false`: người xem thiếu quyền xem một phần các điều nên không được xem đường này. */
  available: boolean
  points: ProductReportTrendPoint[]
}
