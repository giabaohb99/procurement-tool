import { Building2, CalendarDays } from 'lucide-react'

import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { formatReceivedQty } from '../utils/purchase-history-received'
import { CardField, CardFields } from './product-card-fields'
import { PurchaseHistoryPoCell } from './purchase-history-po-cell'

interface PurchaseHistoryCardProps {
  row: PurchaseHistoryRow
  /** Tra theo mã thì đối tác là nhà cung cấp, tra theo nhà cung cấp thì đối tác là sản phẩm. */
  byProduct: boolean
  /** Người xem thiếu `supplier.read` thì không thấy nhà cung cấp (như cột ở bản bảng). */
  showPartner: boolean
}

/**
 * Một lần mua ở màn hẹp (duoc-CR-834, thay bảng 9 cột trong `DataTable.mobileCard`). Đầu thẻ: mã PO (liên kết) + ngày đặt; dưới đó
 * đối tác; thân là lưới mã MISA / số lượng / đơn giá / VAT / thành tiền (số tabular); chân là công ty. Mục trống bị bỏ, không ghi dấu gạch.
 */
export function PurchaseHistoryCard({ row, byProduct, showPartner }: PurchaseHistoryCardProps) {
  const partner = showPartner ? (byProduct ? row.supplier_name || row.supplier_code : row.product_name || row.product_code) : ''
  const date = formatDate(row.order_date)
  const received = formatReceivedQty(row)
  return (
    <div className="space-y-2.5 text-sm">
      <div className="flex items-center justify-between gap-3">
        <PurchaseHistoryPoCell row={row} className="min-w-0 truncate text-base" />
        {date && (
          <span className="inline-flex shrink-0 items-center gap-1 text-xs tabular-nums text-muted-foreground">
            <CalendarDays className="size-3.5" aria-hidden />
            {date}
          </span>
        )}
      </div>
      {partner && <p className="break-words font-medium [overflow-wrap:anywhere]">{partner}</p>}
      <CardFields className="rounded-md bg-muted/40 p-2.5">
        {row.misa_code && <CardField label="Mã MISA" wide>{row.misa_code}</CardField>}
        <CardField label="Số lượng đặt" numeric>{Number(row.qty_order || 0).toLocaleString('vi-VN')}{row.unit ? ` ${row.unit}` : ''}</CardField>
        {received !== null && <CardField label="Số lượng nhận" numeric>{received}{row.unit ? ` ${row.unit}` : ''}</CardField>}
        <CardField label="Đơn giá" numeric>{formatMoney(row.price)}</CardField>
        <CardField label="VAT" numeric>{row.vat ?? 0}%</CardField>
        <CardField label="Thành tiền" numeric className="text-navy [&_dd]:font-semibold">{formatMoney(row.amount)}</CardField>
      </CardFields>
      {row.company_name && (
        <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Building2 className="size-3.5 shrink-0" aria-hidden />
          <span className="min-w-0 break-words">{row.company_name}</span>
        </p>
      )}
    </div>
  )
}
