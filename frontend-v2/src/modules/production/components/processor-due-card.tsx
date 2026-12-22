import { LEGAL_EXPIRY_STATE_CODE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { DueItem } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { describeDueDocument } from '../utils/processor-documents'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import { CardShell } from './legal-list-cards'

/** Một giấy tờ của nơi gia công ở khổ điện thoại (duoc-CR-871): nơi gia công và tình trạng, tên giấy, rồi ngày hết hạn kèm số ngày còn lại. */
export function ProcessorDueCard({ row }: { row: DueItem }) {
  const detail = describeDueDocument(row)
  //  Nhãn *Hết hạn, đang gia hạn* dài, ép tên xuống hai hàng; dòng dưới đã ghi quá bao nhiêu ngày nên ở thẻ chỉ cần *Đang gia hạn*.
  const stateLabel = row.state === LEGAL_EXPIRY_STATE_CODE.EXPIRED_RENEWING ? 'Đang gia hạn' : row.state_label
  return (
    <CardShell
      title={row.supplier_name || row.supplier_code}
      badge={<ToneBadge badge={{ label: stateLabel, tone: PROCESSOR_STATE_TONE[row.state] ?? 'neutral' }} />}
    >
      <p className="text-[13px] leading-snug break-words text-foreground">{row.doc_label}</p>
      {detail && <p className="text-xs break-words text-muted-foreground">{detail}</p>}
      <div className="flex flex-wrap items-center gap-x-2 text-xs text-muted-foreground">
        <span className="tabular-nums">{row.end_date ? `Hết hạn ${formatDate(row.end_date)}` : 'Chưa ghi ngày hết hạn'}</span>
        <DaysLeftCell days={row.days_left} state={row.state} />
      </div>
      {row.renewal_note && <p className="line-clamp-2 text-xs text-muted-foreground">Gia hạn: {row.renewal_note}</p>}
    </CardShell>
  )
}
