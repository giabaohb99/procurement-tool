import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { serialStatusTone } from '../config/serial-status'
import type { StockSerialRow } from '../types/stock-serial'
import { serialLastMove, serialPlace } from '../utils/serial-display'

/** Ô trạng thái để trống: máy chủ trả Trong kho và Đã ra (không gồm Chưa nhập). */
export const SERIAL_STATUS_ALL = 'all'

interface SerialColumnOptions {
  /** Cột Mã hàng: màn Số seri có, khối seri ở chi tiết một mã thì bỏ. */
  showProduct?: boolean
  /** Phiếu gần nhất thành link (người xem có `stock_doc.read`); không thì chữ thường. */
  linkDoc?: boolean
}

/**
 * Cột bảng seri dùng chung cho màn Số seri và khối *Số seri của mã này* ở chi tiết mã (plan 261223 mục 4 S4, mục 5: dùng lại,
 * không làm mới). Bấm dòng mở `SerialHistoryDialog`, không cột Thao tác (luật D16).
 */
export function serialColumns({ showProduct = true, linkDoc = false }: SerialColumnOptions = {}): DataTableColumn<StockSerialRow>[] {
  return [
    {
      key: 'serial_no',
      header: 'Seri',
      width: 180,
      hideable: false,
      cell: (r) => <span className="font-mono font-medium">{r.serial_no}</span>,
    },
    ...(showProduct
      ? [
          {
            key: 'product',
            header: 'Mã hàng',
            width: 260,
            wrap: true,
            cell: (r: StockSerialRow) => (
              <span>
                <span className="font-medium">{r.product_code}</span>
                <span className="block text-xs text-muted-foreground">{r.product_name}</span>
              </span>
            ),
          },
        ]
      : []),
    { key: 'lot_no', header: 'Lô', width: 120, cell: (r) => r.lot_no ?? '' },
    {
      key: 'status',
      header: 'Đang ở',
      width: 260,
      wrap: true,
      cell: (r) => (
        <span className="inline-flex flex-wrap items-center gap-1.5">
          <Badge className={serialStatusTone(r.status)}>{r.status_label}</Badge>
          {serialPlace(r)}
        </span>
      ),
    },
    {
      key: 'last_move',
      header: 'Lần đi gần nhất',
      width: 300,
      wrap: true,
      cell: (r) => {
        const text = serialLastMove(r)
        if (!text || !linkDoc || !r.last_doc_id) return text
        //  Dừng nổi bọt: bấm link mở phiếu, không mở hộp lịch sử của dòng.
        return (
          <Link
            className="text-primary hover:underline"
            to={appRoutes.inventory.stockDocDetail(r.last_doc_id)}
            onClick={(e) => e.stopPropagation()}
          >
            {text}
          </Link>
        )
      },
    },
  ]
}
