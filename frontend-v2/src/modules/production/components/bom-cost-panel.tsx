import { Coins } from 'lucide-react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { formatMoney } from '@/shared/utils/format-money'
import { useBomCost } from '../hooks/use-bom-cost'
import type { BomLine } from '../types/bom'
import type { BomCost, BomCostLine } from '../types/bom-cost'
import { describePrice, listCostGaps } from '../utils/bom-cost-text'
import { BomFeeEditor } from './bom-fee-editor'

interface BomCostPanelProps {
  bomId: number
  /** Dòng của bản, để lấy tên thành phần (gói giá thành chỉ có mã). */
  lines: BomLine[]
  canEditFees: boolean
  className?: string
}

function CostLineRow({ line, name }: { line: BomCostLine; name: string }) {
  const code = line.component_code || line.component_text
  return (
    <li className="flex items-start justify-between gap-4 py-2">
      <div className="min-w-0 space-y-0.5">
        <p className="text-sm [overflow-wrap:anywhere]">
          <span className="font-medium">{code}</span>
          {name && name !== code && <span className="text-foreground/80"> {name}</span>}
        </p>
        <p className="text-xs text-muted-foreground">
          {line.line_role_label}
          {line.status === 'ok' && ` · ${describePrice(line)}`}
          {line.note && ` · ${line.note}`}
          {line.child_bom_id !== null && (
            <>
              {' · '}
              <Link to={`/production/boms/${line.child_bom_id}`} className="text-primary hover:underline">Mở định mức</Link>
            </>
          )}
        </p>
        {line.status === 'missing' && <p className="text-xs text-warning">{line.reason}</p>}
      </div>
      <span className={cn('shrink-0 text-right text-sm tabular-nums', line.status === 'missing' && 'text-warning', line.status === 'excluded' && 'max-w-32 text-xs text-muted-foreground')}>
        {line.status === 'ok' ? `${formatMoney(line.amount)} đ` : line.status === 'missing' ? 'Chưa có giá' : line.reason.split(',')[0]}
      </span>
    </li>
  )
}

function Subtotal({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-3 text-sm">
      <dt className="font-medium">{label}</dt>
      <dd className="font-medium tabular-nums">{value}</dd>
    </div>
  )
}

function CostBody({ cost, lines, canEditFees }: { cost: BomCost; lines: BomLine[]; canEditFees: boolean }) {
  const gaps = listCostGaps(cost)
  const names = new Map(lines.map((l) => [l.id, l.component_name ?? '']))
  return (
    <div className="grid gap-x-8 gap-y-3 lg:grid-cols-[minmax(0,1fr)_20rem]">
      <div className="space-y-3 lg:order-2 lg:border-l lg:pl-6">
        <div>
          <p className="text-xs text-muted-foreground">{gaps.length > 0 ? 'Tạm tính' : 'Giá thành'} cho 1 {cost.unit_name}, chưa VAT</p>
          <p className="text-2xl font-semibold tabular-nums">{formatMoney(cost.unit_cost)} đ</p>
          {cost.carton_qty > 1 && (
            <p className="text-xs text-muted-foreground">
              1 thùng {cost.carton_qty} {cost.unit_name}: {formatMoney(Number(cost.unit_cost) * cost.carton_qty)} đ
            </p>
          )}
          {gaps.length > 0 && <p className="mt-1 text-xs text-warning">Chưa gồm: {gaps.join(', ')}.</p>}
        </div>
        <dl className="space-y-1.5 border-t pt-3">
          <Subtotal label="Bao bì, vật tư" value={`${formatMoney(cost.materials)} đ`} />
          <Subtotal label="Ruột, nguyên liệu" value={cost.has_core ? `${formatMoney(cost.core)} đ` : 'Chưa khai'} />
        </dl>
        <div className="border-t pt-2">
          <BomFeeEditor cost={cost} canEdit={canEditFees} />
        </div>
      </div>
      <ul className="divide-y max-lg:border-t lg:order-1">
        {cost.lines.map((line) => (
          <CostLineRow key={line.line_id} line={line} name={names.get(line.line_id) ?? ''} />
        ))}
      </ul>
    </div>
  )
}

/**
 * Giá thành cho 1 đơn vị đầu ra của bản (duoc-CR-876): bao bì, vật tư + ruột, nguyên liệu + phí gia công. Dòng thiếu giá nói rõ vì sao và
 * KHÔNG tính là 0; tổng còn thiếu thì ghi *Tạm tính*. Nơi gọi tự gác `bom_cost.read` trước khi gắn khối.
 */
export function BomCostPanel({ bomId, lines, canEditFees, className }: BomCostPanelProps) {
  const { data, isLoading, error, refetch } = useBomCost(bomId)
  return (
    <section className={cn('space-y-3', className)}>
      <h3 className="flex items-center gap-2 text-sm font-semibold">
        <Coins className="size-4 text-foreground/60" aria-hidden />
        Giá thành
      </h3>
      {isLoading && <p className="py-4 text-center text-sm text-muted-foreground">Đang tính giá thành…</p>}
      {error && (
        <p className="py-4 text-center text-sm text-destructive">
          {extractErrorMessage(error)}{' '}
          <Button type="button" variant="link" size="sm" onClick={() => void refetch()}>Thử lại</Button>
        </p>
      )}
      {data && <CostBody cost={data} lines={lines} canEditFees={canEditFees} />}
    </section>
  )
}
