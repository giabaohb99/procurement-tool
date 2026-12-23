import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import type { BomLine } from '../types/bom'
import type { BomCost, BomCostLine } from '../types/bom-cost'
import { describePriceSource, findLineCost, getPriceSupplier } from '../utils/bom-cost-text'

/** Giá thuộc đơn mua nào, của ai: *PO00502 · Tân Đức*, số đơn bấm mở đơn. Máy chủ đã bỏ trống phần người xem không được thấy. */
function PriceOrigin({ line }: { line: BomCostLine }) {
  const supplier = getPriceSupplier(line)
  if (!line.price_doc_code && !supplier) return null
  return (
    <span className="line-clamp-2 text-xs text-muted-foreground" title={line.price_supplier_name || undefined}>
      {line.price_doc_code && (
        <Link to={appRoutes.procurement.purchaseOrderDetail(line.price_doc_id)} className="font-medium text-primary hover:underline" title="Mở đơn mua hàng" onClick={(e) => e.stopPropagation()}>
          {line.price_doc_code}
        </Link>
      )}
      {line.price_doc_code && supplier && ' · '}
      {supplier}
    </span>
  )
}

/** Đơn giá của một dòng (duoc-CR-877): giá + đơn vị, dưới là nguồn giá. Thiếu giá nói rõ vì sao, không hiện 0 đ. */
export function BomLinePrice({ line, cost }: { line: BomLine; cost: BomCost }) {
  const { priced, fee } = findLineCost(line, cost)
  if (fee) return <span className="text-xs text-muted-foreground">Nhập ở Phí gia công</span>
  if (!priced) return <span>—</span>
  if (priced.status === 'excluded') return <span className="text-xs text-muted-foreground">Không tính tiền</span>
  if (priced.status === 'missing') {
    return (
      <span>
        <span className="block text-warning">Chưa có giá</span>
        {priced.reason && priced.reason !== 'Chưa có giá' && <span className="block text-xs text-muted-foreground">{priced.reason}</span>}
      </span>
    )
  }
  return (
    <span>
      <span className="block tabular-nums">{formatUnitPrice(priced.price)} đ{priced.price_unit && `/${priced.price_unit}`}</span>
      <span className="block text-xs text-muted-foreground">{[describePriceSource(priced), priced.note].filter(Boolean).join(' · ')}</span>
      <PriceOrigin line={priced} />
    </span>
  )
}

/** Tiền của dòng tính cho 1 đơn vị thành phẩm; dòng không tính hoặc chưa có giá thì gạch ngang. */
export function BomLineAmount({ line, cost }: { line: BomLine; cost: BomCost }) {
  const { priced, fee } = findLineCost(line, cost)
  const amount = fee ? fee.amount : priced?.status === 'ok' ? priced.amount : null
  if (amount === null) return <span className="text-muted-foreground">—</span>
  return <span className="font-medium tabular-nums">{formatMoney(amount)} đ</span>
}
