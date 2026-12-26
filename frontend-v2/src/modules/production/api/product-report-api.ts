import { apiGet } from '@/core/api'
import type { ProductIssueReport, ProductIssueResult, ProductReportParams, SameCoreResult } from '../types/product-report'
import type { ProductReportTrend } from '../types/product-report-trend'

/** Ba báo cáo sản phẩm (duoc-CR-915), chỉ đọc. B07 gác `bom.read`; hai báo cáo kia gác `product.read`. */
export const productReportApi = {
  listIssues: (report: ProductIssueReport, params: ProductReportParams) => apiGet<ProductIssueResult>(`/api/product-reports/${report}`, { params }),
  getTrend: (report: ProductIssueReport, itemRole?: number) => apiGet<ProductReportTrend>('/api/product-reports/trend', { params: { report, item_role: itemRole } }),
  listSameCore: (params: ProductReportParams) => apiGet<SameCoreResult>('/api/product-reports/same-core', { params }),
}
