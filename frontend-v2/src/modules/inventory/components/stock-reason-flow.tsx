import { ArrowRight } from 'lucide-react'

import type { StockReason } from '../types/stock-doc'
import { fromBinLabel, toBinLabel } from '../utils/stock-reason-bins'
import { SubKindBadge } from './sub-kind-badge'

type FlowShape = Pick<StockReason, 'doc_type' | 'from_sub_kind' | 'to_sub_kind'>

function FlowEnd({ kind, text }: { kind: number | null | undefined; text: string }) {
  //  Ngăn có thật: nhãn màu như ở Danh mục kho. Ô trống: chữ xám (Người lập chọn, Ra khỏi kho...).
  return kind ? <SubKindBadge kind={kind} /> : <span className="text-muted-foreground">{text}</span>
}

/**
 * Cột *Hàng đi thế nào* của màn Loại nhập xuất (A1 giao 21/12 điểm 1): ngăn đi → ngăn đến trên một dòng, cùng màu nhãn ngăn ở
 * Danh mục kho. Vd [Chờ kiểm] → [Dùng được]; [Chờ hủy] → Ra khỏi kho; Vào từ ngoài → Theo tình trạng dòng.
 */
export function StockReasonFlow({ reason }: { reason: FlowShape }) {
  const from = fromBinLabel(reason)
  const to = toBinLabel(reason)
  return (
    <span className="inline-flex flex-wrap items-center gap-1.5" title={`${from} → ${to}`}>
      <FlowEnd kind={reason.from_sub_kind} text={from} />
      <ArrowRight className="size-3.5 shrink-0 text-muted-foreground" aria-hidden />
      <FlowEnd kind={reason.to_sub_kind} text={to} />
    </span>
  )
}
