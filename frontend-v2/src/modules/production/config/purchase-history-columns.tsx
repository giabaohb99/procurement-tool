import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import type { DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { formatReceivedQty } from '../utils/purchase-history-received'
import { PurchaseHistoryPoCell } from '../components/purchase-history-po-cell'

/**
 * Cột bảng lịch sử mua hàng dùng chung cho tab của mã (tra theo mã) và tab của nhà cung cấp (tra theo nhà cung cấp).
 * `showPartnerColumn`: cột đối tác (nhà cung cấp hoặc sản phẩm) có hiện không; `byProduct`: tra theo mã thì đối tác là nhà cung cấp.
 * Mọi cột xếp tại máy chủ theo đúng `key` (trừ ID); cột đối tác bị ẩn khi thiếu quyền nên không xếp được.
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
      sortable: true,
      header: 'Ngày đặt',
      width: 120,
      defaultPinned: true,
      cell: (r) => formatDate(r.order_date) || '—',
    },
    {
      key: 'po_code',
      sortable: true,
      header: 'Mã PO',
      width: 150,
      defaultPinned: true,
      cell: (r) => <PurchaseHistoryPoCell row={r} />,
    },
    {
      key: 'misa_code',
      sortable: true,
      header: 'Mã MISA',
      width: 130,
      wrap: true,
      //  Bọc thẻ vì bảng dùng chung bỏ trống ô chỉ có chuỗi '—'.
      cell: (r) => <span>{r.misa_code || '—'}</span>,
    },
  ]

  if (showPartnerColumn) {
    cols.push({
      key: 'partner',
      sortable: true,
      header: byProduct ? 'Nhà cung cấp' : 'Sản phẩm',
      width: 260,
      wrap: true,
      cell: (r) => (byProduct ? r.supplier_name || r.supplier_code : r.product_name || r.product_code) || '—',
    })
  }

  cols.push(
    {
      key: 'unit',
      sortable: true,
      header: 'ĐVT',
      width: 90,
      cell: (r) => r.unit || '—',
    },
    {
      key: 'qty_order',
      sortable: true,
      header: 'SL đặt',
      width: 110,
      align: 'right',
      cell: (r) => <span className="font-medium tabular-nums">{Number(r.qty_order || 0).toLocaleString('vi-VN')}</span>,
    },
    {
      //  Thành tiền của đơn mua tính theo SL đã NHẬN (duoc-CR-914), nên phải có cột này mới nhân ra khớp. Nằm trong `extra` nên không xếp được.
      key: 'qty_received',
      header: 'SL nhận',
      width: 110,
      align: 'right',
      cell: (r) => <span className="tabular-nums">{formatReceivedQty(r) ?? '—'}</span>,
    },
    {
      key: 'price',
      sortable: true,
      header: 'Đơn giá',
      width: 130,
      align: 'right',
      cell: (r) => <span className="tabular-nums">{formatMoney(r.price)}</span>,
    },
    {
      key: 'vat',
      sortable: true,
      header: 'VAT %',
      width: 90,
      align: 'right',
      cell: (r) => <span className="tabular-nums">{r.vat ?? 0}%</span>,
    },
    {
      key: 'amount',
      sortable: true,
      header: 'Thành tiền',
      width: 150,
      align: 'right',
      cell: (r) => <span className="font-semibold tabular-nums text-navy">{formatMoney(r.amount)}</span>,
    },
    {
      key: 'company_name',
      sortable: true,
      header: 'Công ty',
      width: 220,
      wrap: true,
      cell: (r) => r.company_name || '—',
    },
  )

  return cols
}

