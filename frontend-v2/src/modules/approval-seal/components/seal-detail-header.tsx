import { ArrowLeft, Calendar, Files, User } from 'lucide-react'
import { type ReactNode } from 'react'

import { ApprovalStageNote } from '@/modules/approval/components/approval-stage-note'
import { Button } from '@/shared/ui/button'
import { formatDateTime } from '@/shared/utils/format-date'
import { CompanyAvatarGroup } from './company-avatar-group'
import { SealStatusBadge } from './status-pill'
import type { SealRequest } from '../types/seal-request'

interface SealDetailHeaderProps {
  request: SealRequest
  onBack: () => void
  actions?: ReactNode
}

/**
 * Tiêu đề trang CHI TIẾT yêu cầu đóng dấu.
 *
 * Tích hợp STICKY SCROLL ở đỉnh trang:
 * - Ghim cố định khi cuộn xuống dưới, kèm hiệu ứng nền canvas mờ (`backdrop-blur-md`).
 * - Hàng 1: Nút Back + Tiêu đề văn bản + Dải nút thao tác nghiệp vụ.
 * - Hàng 2: Dải thông tin tóm tắt (Mã phiếu, Trạng thái, Số bản, Người tạo, Công ty đóng dấu, Ngày tạo).
 *
 * ⚠️ Ghim ở MỌI khổ màn (duoc-CR-806, 10/12/2026). Bản cũ chỉ ghim từ `lg` nên laptop / màn Retina
 * ~1000px CSS và điện thoại đều thấy header trôi mất khi cuộn — người dùng báo "cố định phần này", kèm
 * ảnh chụp khổ điện thoại. Trên điện thoại khối này cao ~160px (tên phiếu, mã, trạng thái, người tạo,
 * công ty, ngày); đổi lại là luôn thấy đang đọc phiếu nào và nút thao tác luôn trong tầm.
 *
 * Phép đo chiều cao (`ResizeObserver` ghi biến CSS `--seal-header-h`) đã GỠ ngày
 * 22/09/2026: nó chỉ có đúng một người dùng là cột phải lúc còn ghim, mà cột phải
 * nay cuộn theo trang. Đo mãi mà không ai đọc thì chỉ tổ chạy mỗi lần đổi khổ màn.
 */
export function SealDetailHeader({ request, onBack, actions }: SealDetailHeaderProps) {
  const displayTitle = request.title?.trim() || request.purpose?.trim() || `Yêu cầu đóng dấu ${request.code}`

  return (
    <header
      className="sticky top-0 z-20 -mx-4 -mt-4 mb-5 flex flex-col gap-3.5 border-b border-border/50 bg-canvas/95 px-4 pt-4 pb-3.5 backdrop-blur-md lg:-mx-6 lg:-mt-6 lg:px-6 lg:pt-6"
    >
      {/* Hàng 1: Nút Quay lại + Tiêu đề + Cụm nút thao tác */}
      <div className="flex min-w-0 flex-wrap items-center justify-between gap-x-4 gap-y-2">
        <div className="flex min-w-0 flex-1 items-center gap-3">
          <Button
            variant="outline"
            size="icon"
            className="size-9 shrink-0 shadow-2xs"
            aria-label="Về danh sách yêu cầu đóng dấu"
            onClick={onBack}
          >
            <ArrowLeft className="size-4" />
          </Button>

          <div className="min-w-0 flex-1">
            <h1
              className="line-clamp-1 text-lg font-bold tracking-tight text-navy sm:text-xl dark:text-foreground"
              title={displayTitle}
            >
              {displayTitle}
            </h1>
            {request.title && request.purpose && (
              <p
                className="line-clamp-1 text-xs text-muted-foreground"
                title={request.purpose}
              >
                Mục đích: {request.purpose}
              </p>
            )}
          </div>
        </div>

        {actions && (
          <div className="flex flex-wrap items-center justify-end gap-2">
            {actions}
          </div>
        )}
      </div>

      {/* Hàng 2: Dải thông tin tóm tắt (Metadata Ribbon) */}
      <div className="flex min-w-0 flex-wrap items-center gap-x-4 gap-y-2 text-xs text-muted-foreground">
        <div className="flex min-w-0 shrink-0 items-center gap-2">
          <span className="font-mono font-bold text-primary tabular-nums">
            {request.code || '— (Nháp)'}
          </span>
          <SealStatusBadge status={request.status} label={request.status_label} />
          {/* Badge chỉ nói Chờ duyệt; dòng này nói đang chờ Ở CHẶNG NÀO. */}
          <ApprovalStageNote summary={request.approval_summary} className="max-w-[260px]" />
        </div>

        <span className="hidden text-border sm:inline" aria-hidden="true">|</span>

        <div className="flex shrink-0 items-center gap-1.5 text-foreground/85">
          <Files className="size-3.5 text-muted-foreground" />
          <span>{request.copies ? `${request.copies} bản` : '—'}</span>
        </div>

        <span className="hidden text-border sm:inline" aria-hidden="true">|</span>

        {request.requester && (
          <div className="flex min-w-0 shrink-0 items-center gap-1.5">
            <User className="size-3.5 text-muted-foreground" />
            <span className="font-medium text-foreground/85">{request.requester}</span>
            {request.requester_role && (
              <span className="text-[11px] text-muted-foreground">
                ({request.requester_role})
              </span>
            )}
          </div>
        )}

        <span className="hidden text-border sm:inline" aria-hidden="true">|</span>

        <div className="flex shrink-0 items-center gap-1.5">
          <CompanyAvatarGroup
            companies={request.companies}
            maxVisible={3}
            showNameWhenSingle={true}
          />
        </div>

        {request.created_at && (
          <>
            <span className="hidden text-border sm:inline" aria-hidden="true">|</span>
            <div className="flex shrink-0 items-center gap-1.5 tabular-nums">
              <Calendar className="size-3.5 text-muted-foreground" />
              <span>{formatDateTime(request.created_at)}</span>
            </div>
          </>
        )}
      </div>
    </header>
  )
}
