import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import type { ProductIssueRow } from '../types/product-report'
import { getIssueFixUrl } from '../utils/product-report-links'

/** Các điều cần sửa của một mã, mỗi điều là đường dẫn tới đúng chỗ sửa kèm chi tiết (giấy nào hết hạn, mấy dòng chưa có mã). */
export function ProductReportIssueList({ row }: { row: ProductIssueRow }) {
  const { can } = usePermission()
  return (
    <ul className="space-y-1">
      {row.issues.map((issue) => (
        <li key={issue.key} className="text-sm leading-snug">
          <Link to={getIssueFixUrl(row, issue, can)} onClick={(e) => e.stopPropagation()} className="font-medium text-primary hover:underline">{issue.label}</Link>
          {issue.detail && <span className="text-xs break-words text-muted-foreground"> · {issue.detail}</span>}
        </li>
      ))}
    </ul>
  )
}
