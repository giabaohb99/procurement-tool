import { Link } from 'react-router-dom'

import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import type { DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'

function legacyOrigin(extra?: Record<string, unknown>): string {
  if (!extra) return 'Lần mua trước khi dùng hệ thống — không có đơn mua hàng để mở.'
  const parts = [extra.nguon, extra.sheet, extra.dong_excel ? `dòng ${extra.dong_excel}` : ''].filter(Boolean)
  return parts.length
    ? `Lần mua trước khi dùng hệ thống.\nNguồn: ${parts.join(' · ')}`
    : 'Lần mua trước khi dùng hệ thống — không có đơn mua hàng để mở.'
}

/**
 * Cột bảng lịch sử mua hàng dùng chung cho tab của mã (tra theo mã) và tab của nhà cung cấp (tra theo nhà cung cấp).
 * `showPartnerColumn`: cột đối tác (nhà cung cấp hoặc sản phẩm) có hiện không; `byProduct`: tra theo mã thì đối tác là nhà cung cấp.
 */
export function buildPurchaseHistoryColumns({ byProduct, showPartnerColumn }: { byProduct: boolean; showPartnerColumn: boolean }): DataTableColumn<PurchaseHistoryRow>[] {
  const cols: DataTableColumn<PurchaseHistoryRow>[] = [
    //  Tự khai cột ID và ghim đứng ĐẦU: cột ID tự thêm của bảng (bao-CR-578) xếp sau các cột ghim nên
    //  rơi xuống thứ 3; khai `id` thì bảng không thêm nữa và ID nằm đúng cột 1 như luật chung.
    {
      key: 'id',
      header: 'ID',
      width: 72,
      minWidth: 56,
      defaultPinned: true,
      cell: (r) => r.id ?? '',
    },
    {
      key: 'order_date',
      header: 'Ngày đặt',
      width: 120,
      defaultPinned: true,
      cell: (r) => formatDate(r.order_date) || '—',
    },
    {
      key: 'po_code',
      header: 'Mã PO',
      width: 150,
      defaultPinned: true,
      cell: (r) =>
        r.po_id ? (
          <Link
            to={appRoutes.procurement.purchaseOrderDetail(r.po_id)}
            className="font-semibold text-primary hover:underline"
            onClick={(e) => e.stopPropagation()}
          >
            {r.po_code}
          </Link>
        ) : (
          <Badge variant="outline" className={cn('border-transparent font-normal', TONE_CLASS.neutral)} title={legacyOrigin(r.extra)}>
            Dữ liệu cũ
          </Badge>
        ),
    },
  ]

  if (showPartnerColumn) {
    cols.push({
      key: 'partner',
      header: byProduct ? 'Nhà cung cấp' : 'Sản phẩm',
      width: 260,
      wrap: true,
      cell: (r) => (byProduct ? r.supplier_name || r.supplier_code : r.product_name || r.product_code) || '—',
    })
  }

  cols.push(
    {
      key: 'unit',
      header: 'ĐVT',
      width: 90,
      cell: (r) => r.unit || '—',
    },
    {
      key: 'qty_order',
      header: 'SL đặt',
      width: 110,
      align: 'right',
      cell: (r) => <span className="font-medium tabular-nums">{Number(r.qty_order || 0).toLocaleString('vi-VN')}</span>,
    },
    {
      key: 'price',
      header: 'Đơn giá',
      width: 130,
      align: 'right',
      cell: (r) => <span className="tabular-nums">{formatMoney(r.price)}</span>,
    },
    {
      key: 'vat',
      header: 'VAT %',
      width: 90,
      align: 'right',
      cell: (r) => <span className="tabular-nums">{r.vat ?? 0}%</span>,
    },
    {
      key: 'amount',
      header: 'Thành tiền',
      width: 150,
      align: 'right',
      cell: (r) => <span className="font-semibold tabular-nums text-navy">{formatMoney(r.amount)}</span>,
    },
    {
      key: 'company_name',
      header: 'Công ty',
      width: 220,
      wrap: true,
      cell: (r) => r.company_name || '—',
    },
  )

  return cols
}

