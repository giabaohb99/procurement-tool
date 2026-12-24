import { Link } from 'react-router-dom'

import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

function legacyOrigin(extra?: Record<string, unknown>): string {
  if (!extra) return 'Lần mua trước khi dùng hệ thống — không có đơn mua hàng để mở.'
  const parts = [extra.nguon, extra.sheet, extra.dong_excel ? `dòng ${extra.dong_excel}` : ''].filter(Boolean)
  return parts.length
    ? `Lần mua trước khi dùng hệ thống, không có đơn mua hàng để mở.\nNguồn: ${parts.join(' · ')}`
    : 'Lần mua trước khi dùng hệ thống — không có đơn mua hàng để mở.'
}

/** Mã PO của một lần mua: có đơn thì là liên kết mở đơn, lần mua cũ nạp từ Excel (không có đơn) thì là nhãn kèm nguồn khi rê chuột. */
export function PurchaseHistoryPoCell({ row, className }: { row: Pick<PurchaseHistoryRow, 'po_id' | 'po_code' | 'extra'>; className?: string }) {
  if (!row.po_id) {
    return (
      <Badge variant="outline" className={cn('border-transparent font-normal', TONE_CLASS.neutral)} title={legacyOrigin(row.extra)}>
        Nhập từ Excel
      </Badge>
    )
  }
  return (
    <Link
      to={appRoutes.procurement.purchaseOrderDetail(row.po_id)}
      className={cn('font-semibold text-primary hover:underline', className)}
      onClick={(e) => e.stopPropagation()}
    >
      {row.po_code}
    </Link>
  )
}
