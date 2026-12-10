import { ChevronRight } from 'lucide-react'

import { ApprovalStageNote } from '@/modules/approval/components/approval-stage-note'
import { formatDateTime } from '@/shared/utils/format-date'
import type { SealRequest } from '../types/seal-request'
import { shortCompanyName } from '@/shared/utils/short-company-name'
import { SealStatusBadge } from './status-pill'

/**
 * Một PHIẾU ĐÓNG DẤU ở chế độ MÀN HẸP — xem `DataTableProps.mobileCard` (duoc-CR-806).
 *
 * Bảng khai 8 cột, bề rộng tự nhiên ~1200px: trên máy 390px chỉ thấy *Mã phiếu* và một mẩu
 * *Văn bản / Mục đích*, còn *Trạng thái* — thứ người ta mở danh sách ra để xem — nằm sau một
 * lượt cuộn ngang.
 *
 * Thứ bậc: **mục đích** (người ta nhận ra phiếu bằng nó) + **trạng thái** ở dòng đầu; mã và
 * ngày tạo xuống dòng phụ; công ty · số bản; người tạo. Câu "Đang ở chặng 1/2 · …" của luồng
 * nhiều bước giữ lại, vì chỉ nhìn huy hiệu *Chờ duyệt* thì không biết đang chờ ai.
 *
 * Cùng luật thẻ với Văn thư (`document-card.tsx`): mỗi dòng đúng MỘT hàng, dài thì "…"; không
 * có nút nào trong thẻ (`DataTableMobileCards` đã bọc cả thẻ trong một `<button>`).
 */
export function SealRequestCard({ request }: { request: SealRequest }) {
  const heading = request.title || request.purpose || request.code
  const companies = request.companies ?? []
  const firstCompany = companies[0] ? shortCompanyName(companies[0].name) : ''
  const companyText = companies.length > 1 ? `${firstCompany} +${companies.length - 1}` : firstCompany
  const copies = request.copies ?? 0

  return (
    <div className="flex items-start gap-3">
      <div className="min-w-0 flex-1 space-y-1.5">
        <div className="flex min-w-0 items-start justify-between gap-2">
          <span className="block min-w-0 truncate font-medium text-foreground">{heading}</span>
          <span className="shrink-0">
            <SealStatusBadge status={request.status} label={request.status_label} />
          </span>
        </div>

        <span className="flex min-w-0 items-center gap-1 text-xs text-muted-foreground">
          <span className="shrink-0 font-mono font-semibold text-primary">{request.code}</span>
          {request.created_at && (
            <span className="truncate tabular-nums">· {formatDateTime(request.created_at)}</span>
          )}
        </span>

        {(companyText || copies > 0) && (
          <span className="flex min-w-0 items-center gap-1 text-xs text-muted-foreground">
            {companyText && <span className="truncate">{companyText}</span>}
            {copies > 0 && (
              <span className="shrink-0 tabular-nums">
                {companyText ? '· ' : ''}
                {copies} bản
              </span>
            )}
          </span>
        )}

        {request.requester && (
          <span className="block truncate text-xs text-muted-foreground">Người tạo: {request.requester}</span>
        )}

        <ApprovalStageNote summary={request.approval_summary} className="max-w-full" />
      </div>
      <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
