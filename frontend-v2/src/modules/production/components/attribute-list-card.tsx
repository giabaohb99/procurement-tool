import { ChevronRight } from 'lucide-react'

import { formatDateTime } from '@/shared/utils/format-date'
import type { AttributeRow } from '../config/attribute-columns'
import { getGroupSummary, getSampleText } from '../utils/attribute-display'
import { ActiveStateBadge } from './active-state-badge'

/** Một THUỘC TÍNH ở khổ điện thoại (duoc-CR-886): tên, giá trị hay gặp, phân loại đang gắn và số mã dùng. */
export function AttributeListCard({ attribute }: { attribute: AttributeRow }) {
  return (
    <div className="flex items-center gap-3">
      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex items-start justify-between gap-3">
          <span className="min-w-0 text-[15px] leading-snug font-semibold break-words">{attribute.name}</span>
          {attribute.is_active
            ? <span className="shrink-0 text-xs leading-5 text-muted-foreground tabular-nums">{attribute.product_count.toLocaleString('vi-VN')} mã</span>
            : <ActiveStateBadge active={false} />}
        </div>
        <p className="text-sm text-muted-foreground">
          {getSampleText(attribute)}
        </p>
        <p className="text-xs text-muted-foreground">
          {attribute.groups.length > 0 ? `Dùng cho ${getGroupSummary(attribute.groups)}` : 'Chưa gắn phân loại nào'}
        </p>
        {attribute.updated_at && <p className="text-xs text-muted-foreground">Cập nhật {formatDateTime(attribute.updated_at)}</p>}
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}
