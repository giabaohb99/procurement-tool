import { AlertTriangle } from 'lucide-react'
import type { ReactNode } from 'react'

import type { PayableSummaryFigures } from '@/modules/finance/types/payable'
import { Card } from '@/shared/ui/card'
import { Progress } from '@/shared/ui/progress'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatPercent } from '@/shared/utils/format-money'
import type { SupplierKpi } from '../hooks/use-supplier-kpi'

/** Một phần dữ liệu của khung: `undefined` là người xem thiếu quyền nên không vẽ phần đó. */
interface SummaryPart<T> {
  data: T | null | undefined
  isLoading: boolean
  isError: boolean
}

interface SupplierPayablesSummaryProps {
  debt?: SummaryPart<PayableSummaryFigures>
  kpi?: SummaryPart<SupplierKpi>
  /** Số hợp đồng; `undefined` khi chưa có số hoặc thiếu quyền. */
  contractCount?: number
}

const money = (value: number) => `${formatMoney(value)} đ`

/**
 * Khung tóm tắt của tab *Công nợ & Đánh giá* (duoc-CR-858): MỘT khung hai phần thay tám ô `StatCard` (trên điện thoại tám ô xếp dọc dài
 * hơn hai màn hình, mỗi ô chỉ một con số). Trái: số còn phải trả là số chính, quá hạn, thanh đã trả / tổng nợ. Phải: đánh giá giao
 * hàng. Hai phần có tiêu đề riêng vì KHÁC phạm vi: đánh giá tính trên toàn bộ lịch sử giao hàng, công nợ là sổ nợ.
 */
export function SupplierPayablesSummary({ debt, kpi, contractCount }: SupplierPayablesSummaryProps) {
  if (!debt && !kpi && contractCount === undefined) return null
  const hasRating = Boolean(kpi) || contractCount !== undefined
  return (
    <Card
      className={cn(
        'gap-0 divide-y p-0',
        debt && hasRating && 'md:grid md:grid-cols-2 md:divide-x md:divide-y-0',
      )}
    >
      {debt && <DebtPart {...debt} />}
      {hasRating && <RatingPart kpi={kpi} contractCount={contractCount} />}
    </Card>
  )
}

function DebtPart({ data, isLoading, isError }: SummaryPart<PayableSummaryFigures>) {
  if (isLoading) return <PartSkeleton title="Còn phải trả" />
  if (isError || !data) return <PartNote title="Còn phải trả">Không tải được số công nợ.</PartNote>
  if (data.total === 0) return <PartNote title="Còn phải trả">Chưa phát sinh công nợ.</PartNote>

  const paidPercent = Math.min(100, Math.max(0, (data.paid / data.total) * 100))
  return (
    <section className="space-y-2.5 p-4">
      <div>
        <h3 className="text-xs text-muted-foreground">Còn phải trả</h3>
        <p className="text-2xl leading-tight font-semibold tabular-nums text-navy dark:text-foreground">{money(data.remaining)}</p>
        {data.overdue > 0 && (
          <p className="mt-0.5 text-sm font-medium tabular-nums text-destructive">Quá hạn {money(data.overdue)}</p>
        )}
      </div>
      <Progress value={paidPercent} className="h-1.5" aria-label="Phần đã trả trên tổng nợ" />
      <div className="flex flex-wrap justify-between gap-x-3 text-xs text-muted-foreground">
        <span className="tabular-nums">Đã trả {money(data.paid)}</span>
        <span className="tabular-nums">Tổng nợ {money(data.total)}</span>
      </div>
    </section>
  )
}

function RatingPart({ kpi, contractCount }: Pick<SupplierPayablesSummaryProps, 'kpi' | 'contractCount'>) {
  if (kpi?.isLoading) return <PartSkeleton title="Đánh giá giao hàng" />
  const row = kpi?.data
  return (
    <section className="space-y-2 p-4">
      <h3 className="text-xs text-muted-foreground">
        {kpi ? 'Đánh giá giao hàng (toàn bộ lịch sử)' : 'Hợp đồng'}
      </h3>
      {kpi && !row && (
        <p className="text-sm text-muted-foreground">
          {kpi.isError ? 'Không tải được đánh giá giao hàng.' : 'Chưa ghi nhận lần giao hàng nào.'}
        </p>
      )}
      <dl className="space-y-1.5 text-sm">
        {row && (
          <>
            <SummaryLine label="Số lần giao dịch">{row.trans.toLocaleString('vi-VN')}</SummaryLine>
            <SummaryLine label="Giao trễ" className={cn(row.warn && 'text-destructive')}>
              {row.late.toLocaleString('vi-VN')} lần ({formatPercent(row.rate)})
            </SummaryLine>
          </>
        )}
        {contractCount !== undefined && (
          <SummaryLine label="Số hợp đồng">{contractCount.toLocaleString('vi-VN')}</SummaryLine>
        )}
      </dl>
      {row?.warn && (
        <p className="flex items-center gap-1.5 text-xs text-destructive">
          <AlertTriangle className="size-3.5 shrink-0" aria-hidden />
          Tỷ lệ giao trễ cao (trên 30%)
        </p>
      )}
    </section>
  )
}

function SummaryLine({ label, className, children }: { label: string; className?: string; children: ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-3">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={cn('text-right font-medium tabular-nums', className)}>{children}</dd>
    </div>
  )
}

function PartNote({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="space-y-1 p-4">
      <h3 className="text-xs text-muted-foreground">{title}</h3>
      <p className="text-sm">{children}</p>
    </section>
  )
}

function PartSkeleton({ title }: { title: string }) {
  return (
    <section className="space-y-2.5 p-4" aria-busy="true">
      <h3 className="text-xs text-muted-foreground">{title}</h3>
      <Skeleton className="h-7 w-2/3" />
      <Skeleton className="h-3 w-full" />
    </section>
  )
}
