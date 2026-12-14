import { useMemo } from 'react'
import { Plus, Trash2 } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import type { StockDocLine } from '../types/stock-doc'
import { EMPTY_LINE } from '../utils/stock-doc-rules'
import { InventoryProductPicker } from './inventory-product-picker'

interface StockDocLinesProps {
  lines: StockDocLine[]
  /** Không có = bảng chỉ xem (phiếu đã ghi sổ / đã hủy, hoặc người xem không sửa được). */
  onChange?: (lines: StockDocLine[]) => void
  /** Chỉ phiếu nhập (không phải chuyển kho) mới nhập đơn giá; xuất lấy bình quân của kho đi. */
  showPrice: boolean
}

/** Bảng dòng hàng của phiếu kho — `LinesTable` (bảng dòng chứng từ, xếp ở trình duyệt vì nạp đủ mọi dòng). */
export function StockDocLines({ lines, onChange, showPrice }: StockDocLinesProps) {
  const editable = !!onChange
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'no', header: '#', width: 48 },
      { key: 'product', header: editable ? 'Mã hàng *' : 'Mã hàng', width: 300 },
      { key: 'unit', header: 'ĐVT', width: 80 },
      { key: 'qty', header: editable ? 'Số lượng *' : 'Số lượng', width: 120, align: 'right' },
      ...(showPrice ? [{ key: 'unit_price', header: 'Đơn giá nhập', width: 140, align: 'right' as const }] : []),
      { key: 'note', header: 'Ghi chú', width: 220 },
      ...(editable ? [{ key: 'remove', header: '', width: 56 }] : []),
    ],
    [editable, showPrice],
  )
  const patch = (index: number, value: Partial<StockDocLine>) =>
    onChange?.(lines.map((ln, i) => (i === index ? { ...ln, ...value } : ln)))

  const renderCell = (key: string, row: StockDocLine, index: number) => {
    switch (key) {
      case 'no':
        return index + 1
      case 'product':
        return editable ? (
          <InventoryProductPicker
            code={row.product_code}
            name={row.product_name}
            onPick={(p) => patch(index, { product_code: p.code, product_name: p.name, unit: p.unit })}
          />
        ) : (
          <span>
            <span className="font-medium">{row.product_code}</span>
            <span className="ml-1 text-muted-foreground">{row.product_name}</span>
          </span>
        )
      case 'unit':
        return row.unit || '—'
      case 'qty':
        return editable ? (
          <Input
            inputMode="decimal"
            className="text-right"
            aria-label={`Số lượng dòng ${index + 1}`}
            value={String(row.qty ?? '')}
            onChange={(e) => patch(index, { qty: e.target.value })}
          />
        ) : (
          Number(row.qty).toLocaleString('vi-VN')
        )
      case 'unit_price':
        return editable ? (
          <Input
            inputMode="decimal"
            className="text-right"
            aria-label={`Đơn giá dòng ${index + 1}`}
            value={String(row.unit_price ?? '')}
            onChange={(e) => patch(index, { unit_price: e.target.value })}
          />
        ) : (
          Number(row.unit_price || 0).toLocaleString('vi-VN')
        )
      case 'note':
        return editable ? (
          <Input maxLength={255} value={row.note} onChange={(e) => patch(index, { note: e.target.value })} />
        ) : (
          row.note || '—'
        )
      case 'remove':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Xóa dòng ${index + 1}`}
            onClick={() => onChange?.(lines.filter((_, i) => i !== index))}
          >
            <Trash2 />
          </Button>
        )
      default:
        return null
    }
  }

  return (
    <LinesTable
      columns={columns}
      rows={lines}
      storageKey={`inventory.stock-doc-lines.${editable ? 'edit' : 'view'}.${showPrice ? 'price' : 'noprice'}`}
      rowKey={(row, index) => row.id ?? `new-${index}`}
      renderCell={renderCell}
      title={`Dòng hàng (${lines.length})`}
      emptyMessage="Chưa có dòng nào."
      actions={
        editable ? (
          <Button type="button" size="sm" variant="outline" onClick={() => onChange?.([...lines, { ...EMPTY_LINE }])}>
            <Plus />
            Thêm dòng
          </Button>
        ) : undefined
      }
    />
  )
}
