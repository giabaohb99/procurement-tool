import { useMemo, useState } from 'react'
import { Warehouse } from 'lucide-react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { formatQuantity } from '@/shared/utils/format-money'
import { useSalesOrderStock } from '../hooks/use-sales-orders'
import type { SalesOrderStockRow } from '../types/sales-order'

type StockLine = {
  key: string
  product_code: string
  company_name: string
  warehouse_code: string
  qty: number | null
  qty_temp: number | null
  in_production: number
  first: boolean
}

/** Trải tồn theo mã thành từng dòng công ty × kho; mã không có tồn ở đâu vẫn ra một dòng để thấy số đang sản xuất. */
function flattenStock(rows: SalesOrderStockRow[]): StockLine[] {
  return rows.flatMap((r): StockLine[] =>
    r.stock.length
      ? r.stock.map((s, i) => ({
          key: `${r.product_code}-${s.company_id}-${s.warehouse_code}`,
          product_code: r.product_code,
          company_name: s.company_name,
          warehouse_code: s.warehouse_code,
          qty: s.qty,
          qty_temp: s.qty_temp,
          in_production: r.in_production,
          first: i === 0,
        }))
      : [
          {
            key: `${r.product_code}-none`,
            product_code: r.product_code,
            company_name: '',
            warehouse_code: '',
            qty: null,
            qty_temp: null,
            in_production: r.in_production,
            first: true,
          },
        ],
  )
}

/**
 * Nút + hộp "Tra cứu số lượng tồn" của bảng hàng hóa (ảnh MISA B3): tồn thành phẩm từng mã trên đơn theo công ty × kho và
 * số đang sản xuất. Chỉ cho đơn đã lưu (máy chủ đọc mã từ dòng đã lưu); chỉ gọi khi hộp mở.
 */
export function SalesOrderStockDialog({ orderId }: { orderId: number }) {
  const [open, setOpen] = useState(false)
  const { data, isLoading, isError } = useSalesOrderStock(orderId, open)
  const rows = useMemo(() => (data ? flattenStock(data) : undefined), [data])

  const columns = useMemo<DataTableColumn<StockLine>[]>(
    () => [
      {
        key: 'product_code',
        header: 'Mã hàng hóa',
        width: 150,
        hideable: false,
        cell: (r) => (r.first ? <span className="font-medium">{r.product_code}</span> : null),
      },
      { key: 'company_name', header: 'Công ty', width: 200, cell: (r) => r.company_name || 'Không có tồn' },
      { key: 'warehouse_code', header: 'Kho', width: 130, cell: (r) => r.warehouse_code },
      { key: 'qty', header: 'Tồn thực tế', width: 120, align: 'right', cell: (r) => (r.qty === null ? '' : formatQuantity(r.qty) || '0') },
      {
        key: 'qty_temp',
        header: 'Tồn tạm',
        width: 110,
        align: 'right',
        cell: (r) => (r.qty_temp === null ? '' : formatQuantity(r.qty_temp) || '0'),
      },
      {
        key: 'in_production',
        header: 'Đang sản xuất',
        width: 130,
        align: 'right',
        cell: (r) => (r.first ? formatQuantity(r.in_production) || '0' : ''),
      },
    ],
    [],
  )

  return (
    <>
      <Button type="button" size="sm" variant="outline" onClick={() => setOpen(true)}>
        <Warehouse />
        Tra cứu số lượng tồn
      </Button>
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="sm:max-w-3xl">
          <DialogHeader>
            <DialogTitle>Tra cứu số lượng tồn</DialogTitle>
            <DialogDescription>Tồn thành phẩm của các mã trên đơn (theo dòng đã lưu), theo công ty và kho.</DialogDescription>
          </DialogHeader>
          <DataTable
            columns={columns}
            rows={rows}
            getRowId={(r) => r.key}
            isLoading={isLoading}
            isError={isError}
            idColumn={false}
            emptyMessage="Đơn chưa có dòng hàng hóa đã lưu."
          />
        </DialogContent>
      </Dialog>
    </>
  )
}
