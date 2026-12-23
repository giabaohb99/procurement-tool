import { extractErrorMessage } from '@/core/api'
import { Button } from '@/shared/ui/button'
import { HelpHint } from '@/shared/ui/help-hint'
import { formatMoney } from '@/shared/utils/format-money'
import type { BomCost } from '../types/bom-cost'
import { describeSubtotal, listCostGaps } from '../utils/bom-cost-text'
import { BomFeeEditor } from './bom-fee-editor'

interface BomCostPanelProps {
  cost: BomCost | undefined
  error: unknown
  onRetry: () => void
  canEditFees: boolean
}

function Subtotal({ label, value, detail, hint }: { label: string; value: string; detail?: string; hint?: string }) {
  return (
    <div className="flex items-start justify-between gap-3 text-sm">
      <dt className="text-foreground/80">
        <span className="inline-flex items-center gap-1">
          {label}
          {hint && <HelpHint label={`Giải thích ${label}`}>{hint}</HelpHint>}
        </span>
        {detail && <span className="block text-xs text-muted-foreground">{detail}</span>}
      </dt>
      <dd className="shrink-0 tabular-nums">{value}</dd>
    </div>
  )
}

/**
 * Phần cộng tiền nằm ngay dưới bảng dòng thành phần (duoc-CR-876, làm lại ở duoc-CR-877): trái là phí gia công nhập tại chỗ, phải là tổng.
 * Tiền từng dòng nằm ở cột của bảng, không liệt kê lại ở đây. Khoản thiếu giá KHÔNG tính là 0; tổng còn thiếu thì ghi *Tạm tính*.
 */
export function BomCostPanel({ cost, error, onRetry, canEditFees }: BomCostPanelProps) {
  if (error) {
    return (
      <p className="py-2 text-sm text-destructive">
        {extractErrorMessage(error)}{' '}
        <Button type="button" variant="link" size="sm" onClick={onRetry}>Thử lại</Button>
      </p>
    )
  }
  if (!cost) return <p className="py-2 text-sm text-muted-foreground">Đang tính giá thành…</p>
  const gaps = listCostGaps(cost)
  return (
    <div className="flex flex-col gap-x-12 gap-y-4 md:flex-row md:justify-end">
      <div className="md:w-72">
        <BomFeeEditor cost={cost} canEdit={canEditFees} />
      </div>
      <div className="space-y-2 max-md:border-t max-md:pt-3 md:w-80">
        <dl className="space-y-1.5">
          <Subtotal label="Bao bì, vật tư" value={`${formatMoney(cost.materials)} đ`} detail={describeSubtotal(cost, 'materials')} hint={`Cộng cột Tiền / ${cost.unit_name} của các dòng chai, nắp, nhãn, thùng, hộp và vật tư khác ở bảng trên. Dòng thiếu giá chưa được cộng.`} />
          <Subtotal label="Ruột, nguyên liệu" value={cost.has_core ? `${formatMoney(cost.core)} đ` : 'Chưa khai'} detail={describeSubtotal(cost, 'core')} hint={`Cộng cột Tiền / ${cost.unit_name} của các dòng ruột, nguyên liệu và phụ gia ở bảng trên. Dòng thiếu giá chưa được cộng.`} />
          <Subtotal label="Phí gia công" value={cost.has_fee ? `${formatMoney(cost.fees_total)} đ` : 'Chưa nhập'} />
        </dl>
        <div className="flex items-baseline justify-between gap-3 border-t pt-2">
          <span className="text-sm font-semibold">{gaps.length > 0 ? 'Tạm tính' : 'Giá thành'} 1 {cost.unit_name}</span>
          <span className="text-xl font-semibold tabular-nums">{formatMoney(cost.unit_cost)} đ</span>
        </div>
        {cost.carton_qty > 1 && (
          <Subtotal label={`1 thùng ${cost.carton_qty} ${cost.unit_name}`} value={`${formatMoney(Number(cost.unit_cost) * cost.carton_qty)} đ`} />
        )}
        <p className="text-xs text-muted-foreground">
          Chưa VAT.{gaps.length > 0 && <span className="text-warning"> Chưa gồm: {gaps.join(', ')}.</span>}
        </p>
      </div>
    </div>
  )
}
