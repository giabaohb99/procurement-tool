import { usePermission } from '@/core/authorization/use-permission'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { PlainField } from '../components/detail-fields'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import type { ProductionOrderDetail } from '../types/production-order'
import { vatPercent } from './order-vat'
import { useAdditions } from './store'

const LABEL = 'Thuế suất gia công (%)'

/** Đơn đã gửi duyệt: thuế suất đã chốt, chỉ xem. Người không xem được đơn giá thì không thấy ô này. */
export function OrderVatView({ order }: { order: ProductionOrderDetail }) {
  const own = useAdditions().vat[order.id]
  if (order.processor_vat_rate === undefined) return null
  return <PlainField label={LABEL}>{own ?? vatPercent(order.processor_vat_rate)}</PlainField>
}

/** Trang tạo, đơn nháp, đơn bị trả lại: điền sẵn theo hồ sơ nơi gia công, sửa được tới khi gửi duyệt. */
export function OrderVatInput({ order, rate, value, onChange }: {
  order?: ProductionOrderDetail
  /** Thuế suất của nơi đang chọn, dạng tỉ lệ; `undefined` là chưa chọn nơi hoặc máy chủ chưa trả. */
  rate: string | null | undefined
  /** Số riêng của đơn; `null` là đang theo hồ sơ nơi gia công. */
  value: number | null
  onChange: (value: number) => void
}) {
  const { can } = usePermission()
  if (order ? order.processor_vat_rate === undefined : !can(PRODUCTION_ENTITY.price, 'read')) return null
  const profile = vatPercent(rate)
  const hint = rate === undefined
    ? 'Chọn nơi gia công thì máy điền sẵn'
    : value !== null && value !== profile
      ? `Khác hồ sơ nơi gia công (${profile}%)`
      : 'Theo hồ sơ nơi gia công, sửa được tới khi gửi duyệt'
  return (
    <div className="min-w-0">
      <Label className="mb-1.5" htmlFor="order-vat">{LABEL}</Label>
      <NumberInput id="order-vat" max={20} value={value ?? profile} onChange={onChange} />
      <p className="mt-1 text-xs text-muted-foreground">{hint}</p>
    </div>
  )
}
