import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { AllowedProcessorSortKey } from '../types/allowed-processor'
import type { AllowedRow } from '../utils/allowed-processor-rows'
import { ExpiryStateBadge, LegalStoppedBadge } from './legal-state-badge'

interface AllowedProcessorCardProps {
  row: AllowedRow
  by: AllowedProcessorSortKey
  /** Có quyền xem tên pháp lý thì cả dòng là đường dẫn tới hồ sơ; không thì chỉ là chữ. */
  canOpen: boolean
}

/**
 * Một dòng của màn *Nơi gia công được phép* ở khổ điện thoại (duoc-CR-866). Dòng đầu nhóm có dải tên nhóm nền xám (nơi gia công, hoặc tên pháp lý khi
 * xem theo tên); các dòng sau cùng nhóm không lặp lại tên đó. Chạm cả dòng là mở đúng hồ sơ, khỏi phải nhắm vào con số nhỏ.
 */
export function AllowedProcessorCard({ row, by, canOpen }: AllowedProcessorCardProps) {
  const byLegal = by === 'legal_name'
  const body = (
    <>
      <span className="min-w-0 flex-1 space-y-1">
        <span className="flex items-start gap-2">
          <span className="min-w-0 flex-1 text-sm leading-snug font-medium break-words text-foreground">{byLegal ? row.processor_name : row.legal_name}</span>
          <span className="flex shrink-0 flex-col items-end gap-1"><ExpiryStateBadge state={row.expiry_state} label={row.expiry_label} /><LegalStoppedBadge status={row.biz_status} label={row.biz_status_label} /></span>
        </span>
        <span className="block text-xs text-muted-foreground">{[`Hồ sơ số ${row.record_no}`, row.relation_label].filter(Boolean).join(' · ')}</span>
        {row.note && <span className="line-clamp-2 text-xs break-words text-muted-foreground">{row.note}</span>}
      </span>
      {canOpen && <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />}
    </>
  )
  //  Lề âm bù phần đệm 12px của thẻ do bảng vẽ, để dải tên nhóm và vùng chạm chạy hết bề ngang.
  return (
    <div className="-m-3">
      {row.showGroup && (
        <p className="border-b bg-muted/60 px-3 py-2 text-[13px] leading-snug font-semibold break-words text-navy">{byLegal ? row.legal_name : row.processor_name}</p>
      )}
      {canOpen ? (
        <Link to={`${appRoutes.production.legalNameDetail(row.legal_name_id)}#record-${row.record_id}`} className="flex items-center gap-2 px-3 py-2.5 transition-colors active:bg-row-hover">{body}</Link>
      ) : (
        <div className="flex items-center gap-2 px-3 py-2.5">{body}</div>
      )}
    </div>
  )
}
