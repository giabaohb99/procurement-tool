import { LEGAL_EXPIRY_STATE_CODE as STATE } from '@/shared/constants/statuses'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalCheckDocument } from '../types/legal'
import { stateDaysClass } from '../utils/expiry-display'
import { daysUntil, validityDaysText } from '../utils/legal-validity'
import { getDocTypeLabel, sortDocumentsByUrgency } from '../utils/product-legal-summary'

/** Một giấy trên hai dòng: trên là loại và số giấy, dưới là ngày hết hạn. */
function DocumentLines({ document: d, today }: { document: LegalCheckDocument; today: string }) {
  const days = daysUntil(d.valid_to, today)
  return (
    <div>
      <div>
        <span>{getDocTypeLabel(d.doc_type)}</span>
        {d.doc_no && <span className="text-muted-foreground"> · <span>{d.doc_no}</span></span>}
      </div>
      <div className="text-xs tabular-nums text-muted-foreground">
        {d.valid_to ? `Hết hạn ${formatDate(d.valid_to)}` : d.state === STATE.MISSING_DATE ? 'Chưa ghi ngày hết hạn' : 'Không thời hạn'}
        {days !== null && <span className={cn(stateDaysClass(days, d.state))}> · {validityDaysText(days)}</span>}
      </div>
    </div>
  )
}

/**
 * Giấy tờ của MỘT pháp lý trong ô của bảng: chỉ hiện giấy cần để ý nhất (chính giấy quyết định cột Tình trạng), các giấy còn lại
 * nằm sau nút *Xem cả N giấy* để dòng không cao lên theo số giấy.
 */
export function ProductLegalDocumentList({ documents, today }: { documents: LegalCheckDocument[]; today: string }) {
  if (documents.length === 0) return <span className="text-muted-foreground">Chưa nhập giấy tờ nào</span>
  const sorted = sortDocumentsByUrgency(documents)
  return (
    <div className="space-y-1">
      <DocumentLines document={sorted[0]} today={today} />
      {sorted.length > 1 && (
        //  Khung nổi vẽ ra ngoài bảng nhưng sự kiện React vẫn nổi lên dòng: chặn ở đây để bấm trong khung không mở trang pháp lý.
        <div onClick={(e) => e.stopPropagation()}>
          <Popover>
            <PopoverTrigger asChild>
              <button type="button" className="text-xs font-medium text-primary hover:underline">Xem cả {sorted.length} giấy</button>
            </PopoverTrigger>
            <PopoverContent align="start" aria-label="Giấy tờ của pháp lý" className="max-h-80 w-80 max-w-[calc(100vw-2rem)] overflow-y-auto p-3 text-sm">
              <ul className="space-y-2.5">
                {sorted.map((d) => <li key={d.id}><DocumentLines document={d} today={today} /></li>)}
              </ul>
            </PopoverContent>
          </Popover>
        </div>
      )}
    </div>
  )
}
