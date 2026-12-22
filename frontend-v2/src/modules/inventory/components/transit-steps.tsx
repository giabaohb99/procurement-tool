import { Check, Circle } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_STATUS_CODE, TRANSFER_KIND_CODE, TRANSIT_STATE_CODE } from '@/shared/constants/statuses'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { StockDoc } from '../types/stock-doc'
import { binLabel, docDestinationLabel, siteSubLabel } from '../utils/warehouse-label'
import { toNumber } from '../utils/stock-doc-form'

/** Phiếu gửi thật (phase-02 mục 4): mã 3 và không phải phiếu hủy. Phiếu hủy chép mã 3 nhưng không bao giờ là phiếu gửi. */
export function isSendDoc(doc: Pick<StockDoc, 'transfer_kind' | 'reverses_doc_id'> | null | undefined): boolean {
  return !!doc && doc.transfer_kind === TRANSFER_KIND_CODE.SEND && !doc.reverses_doc_id
}

/** Phiếu nhận máy lập bằng nút *Nhận hàng* (mã 4, không phải phiếu hủy). */
export function isReceiveDoc(doc: Pick<StockDoc, 'transfer_kind' | 'reverses_doc_id'> | null | undefined): boolean {
  return !!doc && doc.transfer_kind === TRANSFER_KIND_CODE.RECEIVE && !doc.reverses_doc_id
}

/**
 * Dải bốn bước của chuyến giữa hai kho vật lý (phase-02 mục 4): *Nháp · Đã xuất khỏi ... · Đang vận chuyển · ... đã nhận*.
 * Phiếu nhận chỉ có một dòng trỏ về phiếu gửi của nó.
 */
export function TransitSteps({ doc }: { doc: StockDoc }) {
  const transit = doc.transit
  if (isReceiveDoc(doc)) {
    if (!transit?.send_doc_id) return null
    return (
      <Card className="flex-row flex-wrap items-center gap-2 px-4 py-3 text-sm">
        <span className="text-muted-foreground">Nhận hàng của phiếu gửi</span>
        <Link to={appRoutes.inventory.stockDocDetail(transit.send_doc_id)} className="font-medium text-primary hover:underline">
          {transit.send_doc_no || `#${transit.send_doc_id}`}
        </Link>
      </Card>
    )
  }
  if (!isSendDoc(doc)) return null

  const posted = doc.status !== STOCK_DOC_STATUS_CODE.DRAFT
  const cancelled = doc.status === STOCK_DOC_STATUS_CODE.CANCELLED
  const destName = transit?.dest_site_name || docDestinationLabel(doc) || 'kho đến'
  const followups = (transit?.followups ?? []).filter((item) => item.status === STOCK_DOC_STATUS_CODE.POSTED)
  const received = transit?.state === TRANSIT_STATE_CODE.RECEIVED
  //  Một lần bấm *Nhận hàng* lập một hoặc hai phiếu (dùng được, lỗi) cùng lúc xác nhận: đếm lần nhận theo lúc xác nhận, không
  //  theo số phiếu (bấm thử 15/12: nhận 50 + 10 lỗi một lần hiện *đã nhận 2 lần*).
  const receiveCount = new Set(followups.map((item) => item.posted_at || `#${item.id}`)).size
  const remaining = (transit?.lines ?? []).reduce((sum, line) => sum + Math.max(toNumber(line.remaining_qty) ?? 0, 0), 0)

  const steps = [
    {
      key: 'draft',
      done: true,
      title: '1. Nháp',
      detail: [doc.created_by_name, doc.created_at ? formatDateTime(doc.created_at) : ''].filter(Boolean).join(' · '),
    },
    {
      key: 'issued',
      done: posted,
      title: `2. Đã xuất khỏi ${siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)}`,
      detail: posted ? [doc.posted_by_name, doc.posted_at ? formatDateTime(doc.posted_at) : ''].filter(Boolean).join(' · ') : '',
    },
    {
      key: 'transit',
      done: posted && !cancelled,
      title: '3. Đang vận chuyển',
      detail: posted && !cancelled && !received ? `${transit?.days ?? 0} ngày` : '',
    },
    {
      key: 'received',
      done: received,
      title: `4. ${destName} đã nhận`,
      detail:
        followups.length > 0 && !received
          ? `đã nhận ${receiveCount} lần, còn ${formatQuantity(remaining)}`
          : '',
    },
  ]

  return (
    <Card className="gap-2 px-4 py-3">
      <ol className="flex flex-wrap gap-x-6 gap-y-2 text-sm">
        {steps.map((step) => (
          <li key={step.key} className={cn('flex items-start gap-1.5', !step.done && 'text-muted-foreground')}>
            {step.done ? (
              <Check className="mt-0.5 size-4 shrink-0 text-emerald-600" />
            ) : (
              <Circle className="mt-0.5 size-4 shrink-0" />
            )}
            <span>
              <span className={cn(step.done && 'font-medium')}>{step.title}</span>
              {step.detail && <span className="text-muted-foreground"> · {step.detail}</span>}
            </span>
          </li>
        ))}
      </ol>
      {(transit?.followups ?? []).length > 0 && (
        <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs">
          <span className="text-muted-foreground">Phiếu của chuyến:</span>
          {(transit?.followups ?? []).map((item) => (
            <Link
              key={item.id}
              to={appRoutes.inventory.stockDocDetail(item.id)}
              className={cn('text-primary hover:underline', item.status === STOCK_DOC_STATUS_CODE.CANCELLED && 'line-through opacity-70')}
              title={[binLabel(item.to_warehouse_name, item.to_warehouse_kind), formatDate(item.doc_date), item.posted_by_name].filter(Boolean).join(' · ')}
            >
              {item.doc_no}
            </Link>
          ))}
        </div>
      )}
    </Card>
  )
}
