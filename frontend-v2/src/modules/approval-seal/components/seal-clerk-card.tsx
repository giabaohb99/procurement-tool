import { ChevronRight } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import type { SealClerkGroup } from '../types/seal-clerk'
import { shortCompanyName } from '@/shared/utils/short-company-name'
import { ClerkStatusBadge } from './status-pill'

/** Số công ty bày tên trên thẻ; còn lại gộp "+N". */
const VISIBLE_COMPANIES = 2

/**
 * Một VĂN THƯ ở chế độ MÀN HẸP (màn Phân công văn thư) — xem `DataTableProps.mobileCard`
 * (duoc-CR-806). Dòng đầu: tên + trạng thái phân công; dòng phụ: mã + huy hiệu Văn thư tổng;
 * dòng cuối: công ty phụ trách (tên rút gọn, quá hai công ty thì "+N").
 *
 * Công tắc "Đa pháp nhân" của bảng KHÔNG đưa lên thẻ: thẻ là một `<button>` lớn, đặt công tắc
 * bên trong là lồng nút vào nút. Đổi văn thư tổng làm ở trang chi tiết.
 */
export function SealClerkCard({ clerk }: { clerk: SealClerkGroup }) {
  const names = clerk.companies.slice(0, VISIBLE_COMPANIES).map((c) => shortCompanyName(c.name))
  const hidden = Math.max(0, (clerk.company_count || clerk.companies.length) - names.length)
  const companyText = names.join(', ') + (hidden > 0 ? ` +${hidden}` : '')

  return (
    <div className="flex items-start gap-3">
      <div className="min-w-0 flex-1 space-y-1.5">
        <div className="flex min-w-0 items-start justify-between gap-2">
          <span className="block min-w-0 truncate font-medium text-foreground">
            {clerk.employee_name || `#${clerk.employee_id}`}
          </span>
          <span className="shrink-0">
            <ClerkStatusBadge status={clerk.status} label={clerk.status_label ?? undefined} />
          </span>
        </div>

        {(clerk.employee_code || clerk.is_head) && (
          <span className="flex min-w-0 items-center gap-2 text-xs text-muted-foreground">
            {clerk.employee_code && <span className="truncate">Mã: {clerk.employee_code}</span>}
            {clerk.is_head && (
              <Badge
                variant="outline"
                className="shrink-0 border-indigo-200 bg-indigo-50 text-[10px] text-indigo-700 dark:border-indigo-900 dark:bg-indigo-950/60 dark:text-indigo-300"
              >
                Văn thư tổng
              </Badge>
            )}
          </span>
        )}

        <span className="block truncate text-xs text-muted-foreground">
          {companyText ? `Phụ trách: ${companyText}` : 'Chưa phụ trách công ty nào'}
        </span>
      </div>
      <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
