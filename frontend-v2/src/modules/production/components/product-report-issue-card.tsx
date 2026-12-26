import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { ProductIssueRow } from '../types/product-report'
import { ProductReportIssueList } from './product-report-issue-list'

/** Một mã của báo cáo điều thiếu ở khổ điện thoại: chạm tên mở trang mã, chạm một điều mở đúng chỗ sửa. */
export function ProductReportIssueCard({ row }: { row: ProductIssueRow }) {
  return (
    <div className="space-y-2">
      <Link to={appRoutes.production.productDetail(row.id)} className="block space-y-0.5">
        <span className="block text-[15px] leading-snug font-semibold break-words text-foreground">{row.name}</span>
        <span className="block text-xs break-words text-muted-foreground">
          <span className="font-mono">{row.code}</span>
          {[row.item_role_label, row.brand_name].filter(Boolean).map((text) => ` · ${text}`)}
        </span>
      </Link>
      <ProductReportIssueList row={row} />
      <p className="text-xs text-muted-foreground">Bộ phận xử lý: {row.departments.join(', ')}</p>
    </div>
  )
}
