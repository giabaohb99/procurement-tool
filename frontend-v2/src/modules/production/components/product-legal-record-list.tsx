import { ChevronDown, Plus } from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_BIZ_STATUS, LEGAL_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/shared/ui/collapsible'
import type { LegalCheckRecord, LegalScope } from '../types/legal'
import { todayInVietnam } from '../utils/legal-validity'
import { describeExclusion, describeLegalRecord, needsReview } from '../utils/product-legal-summary'
import { ExpiryStateBadge } from './legal-state-badge'
import { ProductLegalDocumentList } from './product-legal-document-list'

interface ProductLegalRecordListProps {
  legalNameId: number
  /** Hồ sơ máy lấy để kết luận: luôn mở, đứng đầu. */
  decided: LegalCheckRecord | undefined
  others: LegalCheckRecord[]
  /** Công ty được dùng tên theo id hồ sơ; chưa tải xong hoặc chưa ghi thì vắng mặt. */
  companyByRecord: Map<number, string>
  /** Phạm vi đã khai theo id hồ sơ, để nói hồ sơ không áp dụng thì dành cho ai. */
  scopesByRecord: Map<number, LegalScope[]>
  /** Có khi người xem được tạo hồ sơ; không có thì không vẽ nút *Thêm hồ sơ*. */
  onAdd?: () => void
}

/** Tình trạng kinh doanh chỉ đáng nói khi KHÁC *Đang kinh doanh*. */
function getStoppedLabel(record: LegalCheckRecord): string {
  if (record.biz_status === LEGAL_BIZ_STATUS_CODE.IN_BUSINESS) return ''
  return LEGAL_BIZ_STATUS.find((o) => o.value === String(record.biz_status))?.label ?? ''
}

function RecordLink({ legalNameId, record }: { legalNameId: number; record: LegalCheckRecord }) {
  return (
    <Link to={`${appRoutes.production.legalNameDetail(legalNameId)}#record-${record.id}`} className="shrink-0 text-sm text-primary hover:underline">
      Mở hồ sơ số {record.record_no}
    </Link>
  )
}

function RecordName({ record, company, children }: { record: LegalCheckRecord; company: string | undefined; children?: ReactNode }) {
  const stopped = getStoppedLabel(record)
  return (
    <span className="block [overflow-wrap:anywhere]">
      <span className="font-medium">{company || `Hồ sơ số ${record.record_no}`}</span>
      {company && <span className="text-muted-foreground"> · hồ sơ số {record.record_no}</span>}
      {stopped && <span className="text-warning"> · {stopped}</span>}
      {children}
    </span>
  )
}

/**
 * Hồ sơ của tên pháp lý đang gắn trên mã (duoc-CR-896). Hồ sơ dùng để kết luận mở sẵn thành bảng giấy tờ; hồ sơ khác gập lại còn một câu
 * nêu đích danh giấy có vấn đề. Hồ sơ KHÔNG áp dụng chỉ còn một dòng nói nó dành cho ai, không bày giấy: nhãn xanh *Còn hạn* của giấy không
 * dùng được từng làm người đọc tưởng mã đã có giấy. Tên công ty đứng trước số hồ sơ: một tên có nhiều hồ sơ phần lớn vì cấp cho nhiều công ty.
 */
export function ProductLegalRecordList({ legalNameId, decided, others, companyByRecord, scopesByRecord, onAdd }: ProductLegalRecordListProps) {
  const today = todayInVietnam()
  const usable = others.filter((r) => r.applies)
  const excluded = others.filter((r) => !r.applies)
  const total = others.length + (decided ? 1 : 0)
  const reviewCount = usable.filter(needsReview).length
  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2 border-t pt-4">
        <div className="min-w-0 flex-1 basis-64 space-y-0.5">
          <h4 className="text-sm font-semibold">Hồ sơ giấy tờ ({total})</h4>
          <p className="text-xs text-muted-foreground">
            {total > 1 ? 'Máy lấy hồ sơ tốt nhất trong các hồ sơ áp dụng cho mã này để báo ở trên.' : 'Một tên có thể có nhiều hồ sơ, ví dụ mỗi công ty được dùng tên có một bộ giấy riêng.'}
          </p>
        </div>
        {onAdd && (
          <Button type="button" size="sm" variant="outline" onClick={onAdd}>
            <Plus className="size-4" />
            Thêm hồ sơ
          </Button>
        )}
      </div>
      {decided && (
        <section className="space-y-2">
          <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 text-sm">
            <h4 className="min-w-0">
              <RecordName record={decided} company={companyByRecord.get(decided.id)}>
                {total > 1 && <span className="ml-2 rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">Máy đang dựa vào</span>}
              </RecordName>
            </h4>
            <RecordLink legalNameId={legalNameId} record={decided} />
          </div>
          <ProductLegalDocumentList documents={decided.documents} />
        </section>
      )}
      {usable.length > 0 && (
        <section className="space-y-1 border-t pt-4">
          <h4 className="text-sm font-semibold">
            {decided ? `${usable.length} hồ sơ khác cũng áp dụng cho mã này` : 'Hồ sơ áp dụng cho mã này'}
            {reviewCount > 0 && <span className="font-normal text-warning"> · {reviewCount} cần xem lại</span>}
          </h4>
          <ul className="divide-y text-sm">
            {usable.map((r) => (
              <li key={r.id}>
                <Collapsible defaultOpen={!decided && usable.length === 1}>
                  <CollapsibleTrigger className="group -mx-2 flex w-[calc(100%+1rem)] items-center gap-3 rounded-md px-2 py-2.5 text-left hover:bg-muted/50">
                    <span className="min-w-0 flex-1 space-y-0.5">
                      <RecordName record={r} company={companyByRecord.get(r.id)} />
                      <span className="block text-xs text-muted-foreground [overflow-wrap:anywhere]">{describeLegalRecord(r, today)}</span>
                    </span>
                    <ExpiryStateBadge state={r.state} label={r.state_label} />
                    <ChevronDown className="size-4 shrink-0 text-muted-foreground transition-transform group-data-[state=open]:rotate-180" aria-hidden="true" />
                  </CollapsibleTrigger>
                  <CollapsibleContent className="space-y-2 pb-3 pt-1">
                    <ProductLegalDocumentList documents={r.documents} />
                    <RecordLink legalNameId={legalNameId} record={r} />
                  </CollapsibleContent>
                </Collapsible>
              </li>
            ))}
          </ul>
        </section>
      )}
      {excluded.length > 0 && (
        <section className="space-y-1 border-t pt-4">
          <h4 className="text-sm font-semibold">Hồ sơ không dùng cho mã này</h4>
          <ul className="divide-y text-sm">
            {excluded.map((r) => (
              <li key={r.id} className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 py-2.5">
                <span className="min-w-0 space-y-0.5">
                  <RecordName record={r} company={companyByRecord.get(r.id)} />
                  <span className="block text-muted-foreground [overflow-wrap:anywhere]">{describeExclusion(r, scopesByRecord.get(r.id))}</span>
                </span>
                <RecordLink legalNameId={legalNameId} record={r} />
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  )
}
