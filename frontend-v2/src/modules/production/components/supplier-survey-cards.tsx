import type { ReactNode } from 'react'

import { LineApproveBadge } from '@/modules/procurement/components/document-status-badge'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { SupplierSurveyLine, SupplierSurveyProductLine } from '../types/supplier-survey'

/**
 * Thẻ của tab *Khảo sát của NCC* ở khổ điện thoại (duoc-CR-858), thay hai bảng cuộn ngang. Chỉ là các dòng chữ, không khung con; mục
 * trống bỏ hẳn. Cả thẻ là một nút mở phiếu khảo sát nên không lồng liên kết hay nút.
 */
function SurveyCardHeader({ code, approve }: { code: string; approve: string }) {
  return (
    <div className="flex items-start justify-between gap-2">
      <span className="min-w-0 font-semibold text-primary [overflow-wrap:anywhere]">{code || '—'}</span>
      <span className="shrink-0">
        <LineApproveBadge status={approve} />
      </span>
    </div>
  )
}

function MutedLine({ children }: { children: ReactNode }) {
  return <p className="text-[13px] text-muted-foreground [overflow-wrap:anywhere]">{children}</p>
}

/** Dòng khảo sát nhà cung cấp: tên pháp lý ghi trên phiếu (có thể khác tên hiện nay), ngày liên hệ, MST, người liên hệ. */
export function SupplierSurveyCard({ line }: { line: SupplierSurveyLine }) {
  const date = formatDate(line.contact_date)
  const facts = [date && `Liên hệ ${date}`, line.tax_code && `MST ${line.tax_code}`].filter(Boolean)
  const contact = [line.contact_person, line.contact_phone].filter(Boolean)
  return (
    <div className="space-y-1 text-sm">
      <SurveyCardHeader code={line.survey_code} approve={line.line_approve} />
      <p className="font-medium [overflow-wrap:anywhere]">{line.supplier_name || line.supplier_code}</p>
      {facts.length > 0 && <MutedLine>{facts.join(' · ')}</MutedLine>}
      {contact.length > 0 && <MutedLine>{contact.join(' · ')}</MutedLine>}
      {line.note && <MutedLine>{line.note}</MutedLine>}
    </div>
  )
}

/** Dòng báo giá một mã hàng: tên hàng là chính, đơn giá giữ đủ số lẻ như phiếu gốc. */
export function SupplierSurveyProductCard({ line }: { line: SupplierSurveyProductLine }) {
  const facts = [line.internal_code, Number(line.moq) > 0 && `MOQ ${formatQuantity(line.moq)}`].filter(Boolean)
  const hasPrice = Number(line.price_by_volume) > 0
  return (
    <div className="space-y-1 text-sm">
      <SurveyCardHeader code={line.survey_code} approve={line.line_approve} />
      <p className="font-medium [overflow-wrap:anywhere]">{line.product_name || '—'}</p>
      <div className="flex flex-wrap items-baseline justify-between gap-x-3">
        <MutedLine>{facts.join(' · ')}</MutedLine>
        <span className="ml-auto tabular-nums">
          {hasPrice ? (
            <>
              <span className="font-semibold">{formatUnitPrice(line.price_by_volume)}</span>
              {line.quote_unit && <span className="text-xs text-muted-foreground"> / {line.quote_unit}</span>}
            </>
          ) : (
            <span className="text-xs text-muted-foreground">Chưa có giá</span>
          )}
        </span>
      </div>
      {line.note && <MutedLine>{line.note}</MutedLine>}
    </div>
  )
}
