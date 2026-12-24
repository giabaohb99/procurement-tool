import { LEGAL_EXPIRY_STATE_CODE as STATE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalCheckDocument } from '../types/legal'
import { stateDaysClass } from '../utils/expiry-display'
import { daysUntil, todayInVietnam, validityDaysText } from '../utils/legal-validity'
import { getDocTypeLabel } from '../utils/product-legal-summary'
import { ExpiryStateBadge, LegalBlank } from './legal-state-badge'

const GRID = 'md:grid md:grid-cols-[minmax(0,1.3fr)_minmax(0,1.3fr)_minmax(0,1.2fr)_9.5rem] md:gap-x-4'

/** Giấy tờ của MỘT hồ sơ: mỗi giấy một hàng, thẳng cột tên giấy, số, ngày hết hạn, tình trạng (duoc-CR-896). Điện thoại xếp hai dòng. */
export function ProductLegalDocumentList({ documents }: { documents: LegalCheckDocument[] }) {
  const today = todayInVietnam()
  if (documents.length === 0) return <p className="py-2 text-sm text-muted-foreground">Hồ sơ này chưa nhập giấy tờ nào.</p>
  return (
    <div className="text-sm">
      <div className={cn('hidden border-b pb-2 text-xs text-muted-foreground', GRID)} aria-hidden="true">
        <span>Loại giấy</span>
        <span>Số giấy</span>
        <span>Hết hạn</span>
        <span>Tình trạng</span>
      </div>
      <ul className="divide-y">
        {documents.map((d) => {
          const days = daysUntil(d.valid_to, today)
          return (
            <li key={d.id} className={cn('py-2.5 md:items-center max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-x-2 max-md:gap-y-1', GRID)}>
              <span className="font-medium max-md:min-w-0 max-md:flex-1">{getDocTypeLabel(d.doc_type)}</span>
              <span className="text-muted-foreground [overflow-wrap:anywhere] max-md:order-3 max-md:basis-full max-md:text-xs">{d.doc_no || <LegalBlank />}</span>
              <span className="tabular-nums max-md:order-4 max-md:basis-full max-md:text-xs">
                {d.valid_to ? formatDate(d.valid_to) : <span className="text-muted-foreground">{d.state === STATE.MISSING_DATE ? 'Chưa ghi ngày' : 'Không thời hạn'}</span>}
                {days !== null && <span className={cn('text-xs text-muted-foreground', stateDaysClass(days, d.state))}> · {validityDaysText(days)}</span>}
              </span>
              <span><ExpiryStateBadge state={d.state} label={d.state_label} /></span>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
