import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_BIZ_STATUS, LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalCheckRecord } from '../types/legal'
import { ExpiryStateBadge } from './legal-state-badge'

const EXCLUDED_TEXT: Record<string, string> = {
  product: 'mã này',
  brand: 'thương hiệu của mã này',
  company: 'công ty đang xét',
  processor: 'nơi gia công đang xét',
}
const labelOf = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''

/** Dòng phụ của một hồ sơ: vì sao không áp dụng, hoặc các giấy tờ kèm ngày hết hạn. */
function describeRecord(record: LegalCheckRecord): string {
  if (!record.applies) return `Phạm vi của hồ sơ không có ${record.excluded_by.map((d) => EXCLUDED_TEXT[d] ?? d).join(', ')}`
  if (record.documents.length === 0) return 'Chưa có giấy tờ'
  return record.documents
    .map((d) => [labelOf(LEGAL_DOC_TYPE, d.doc_type), d.doc_no, d.valid_to && `hạn ${formatDate(d.valid_to)}`].filter(Boolean).join(' '))
    .join(' · ')
}

/** Các hồ sơ của tên pháp lý đang gắn trên mã (duoc-CR-883): cả dòng bấm được, mở đúng hồ sơ ở trang tên pháp lý. */
export function ProductLegalRecordList({ legalNameId, records }: { legalNameId: number; records: LegalCheckRecord[] }) {
  return (
    <section className="space-y-1 border-t pt-4">
      <h4 className="text-sm font-semibold">Hồ sơ của tên này</h4>
      {records.length === 0 ? (
        <p className="text-sm text-muted-foreground">Tên này chưa có hồ sơ đang dùng.</p>
      ) : (
        <ul className="divide-y text-sm">
          {records.map((r) => (
            <li key={r.id}>
              <Link
                to={`${appRoutes.production.legalNameDetail(legalNameId)}#record-${r.id}`}
                className="-mx-2 flex items-center gap-3 rounded-md px-2 py-2.5 hover:bg-muted/50"
              >
                <span className="min-w-0 flex-1 space-y-0.5">
                  <span className="block">
                    <span className="font-medium">Hồ sơ số {r.record_no}</span>
                    <span className="text-muted-foreground"> · {labelOf(LEGAL_BIZ_STATUS, r.biz_status)}</span>
                  </span>
                  <span className="block text-xs text-muted-foreground [overflow-wrap:anywhere]">{describeRecord(r)}</span>
                </span>
                {r.applies ? <ExpiryStateBadge state={r.state} label={r.state_label} /> : <span className="shrink-0 text-xs text-muted-foreground">Không áp dụng</span>}
                <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
