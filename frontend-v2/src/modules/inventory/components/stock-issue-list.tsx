import { CircleAlert, TriangleAlert } from 'lucide-react'

import { cn } from '@/shared/utils/cn'
import type { StockRuleIssue } from '../types/stock-doc'

/** Nhiều câu của máy chủ đã tự mở đầu bằng "Dòng N": chỉ thêm số dòng cho câu chưa có, kẻo đọc thành "Dòng 1: Dòng 1 …". */
function needsLinePrefix({ line_no, message }: StockRuleIssue): boolean {
  return !!line_no && !new RegExp(`^Dòng ${line_no}(?!\\d)`).test(message)
}

/**
 * Danh sách lỗi hoặc cảnh báo của phiếu kho, mỗi loại một khung: lỗi chặn khung đỏ, cảnh báo khung cam. Không trộn hai loại vào
 * một khung, kẻo cảnh báo đọc như cũng chặn (A1 thử dev 22/12/2026).
 */
export function StockIssueList({ issues, tone }: { issues: StockRuleIssue[]; tone: 'error' | 'warning' }) {
  if (!issues.length) return null
  const Icon = tone === 'error' ? CircleAlert : TriangleAlert
  return (
    <ul
      className={cn(
        'space-y-1.5 rounded-md border p-3 text-sm',
        tone === 'error'
          ? 'border-destructive/40 bg-red-50 text-destructive dark:bg-red-950'
          : 'border-amber-300 bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-200',
      )}
    >
      {issues.map((issue, index) => (
        <li key={`${issue.rule}-${index}`} className="flex gap-2">
          <Icon className="mt-0.5 size-4 shrink-0" />
          <span>
            {needsLinePrefix(issue) ? <span className="font-semibold">Dòng {issue.line_no}: </span> : null}
            {issue.message}
          </span>
        </li>
      ))}
    </ul>
  )
}
