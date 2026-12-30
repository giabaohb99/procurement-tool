import { Pencil } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ProductionRequestLine } from '../types/production-request'
import { ReceivedProgress } from './received-progress'
import { RequestProductName } from './request-product-name'

const COLUMNS: LinesTableColumn[] = [
  { key: 'line_no', header: 'No.', width: 48, align: 'center', sortable: false },
  { key: 'product_code', header: 'Mã hàng', width: 110, hideable: false },
  { key: 'product_name', header: 'Tên sản phẩm', width: 190, wrap: true },
  { key: 'category_name', header: 'Phân loại', width: 110, compactHidden: true },
  { key: 'unit_name', header: 'ĐVT', width: 65, compactHidden: true },
  { key: 'qty_carton', header: 'SL (thùng)', width: 110, align: 'right' },
  { key: 'qty', header: 'SL (chai, gói)', width: 125, align: 'right' },
  { key: 'need_date', header: 'Ngày yêu cầu sẵn kho', width: 180 },
  { key: 'wish_processor_name', header: 'NCC đề xuất', width: 140, compactHidden: true },
  { key: 'qty_ordered', header: 'Đã lên đơn', width: 110, align: 'right' },
  { key: 'qty_produced', header: 'NCC đã làm', width: 110, align: 'right' },
  { key: 'qty_received', header: 'Đã nhận về', width: 130 },
  { key: 'actions', header: 'Thao tác', width: 80, align: 'center', hideable: false, sortable: false },
]

const NUMBER_KEYS = new Set(['qty_carton', 'qty', 'qty_ordered', 'qty_produced', 'qty_received'])

interface RequestLinesTableProps {
  lines: ProductionRequestLine[]
  onOpenLine: (index: number) => void
}

/** Bảng *Danh sách sản phẩm* ở trang chi tiết: chỉ xem, nút cây viết mở popup đủ ô. */
export function RequestLinesTable({ lines, onOpenLine }: RequestLinesTableProps) {
  const renderCell = (key: string, line: ProductionRequestLine, index: number) => {
    switch (key) {
      case 'line_no':
        return index + 1
      case 'product_code':
        return <span className="font-semibold">{line.product_code}</span>
      case 'product_name':
        return <RequestProductName name={line.product_name} legalName={line.legal_name} />
      case 'need_date':
        //  Yêu cầu nhân bản để trống ngày này (plan điều 58): phải hiện rõ là còn thiếu, không để ô trắng.
        return line.need_date ? formatDate(line.need_date) : <span className="font-medium text-destructive">Chưa nhập</span>
      case 'qty_ordered':
        return (
          <div className="tabular-nums">
            {formatQuantity(line.qty_ordered)}
            {Number(line.qty_skipped) > 0 && (
              <p className="text-xs whitespace-nowrap text-muted-foreground">đã bỏ {formatQuantity(line.qty_skipped)}</p>
            )}
          </div>
        )
      case 'qty_received':
        return <ReceivedProgress received={line.qty_received} total={line.qty} />
      case 'actions':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="size-8"
            title="Chi tiết dòng"
            aria-label={`Chi tiết dòng ${index + 1}`}
            onClick={() => onOpenLine(index)}
          >
            <Pencil className="size-4" />
          </Button>
        )
      default: {
        const value = line[key as keyof ProductionRequestLine] as string
        return NUMBER_KEYS.has(key) ? <span className="tabular-nums">{formatQuantity(value)}</span> : value
      }
    }
  }

  return (
    <div className="space-y-2">
      <LinesTable
        columns={COLUMNS}
        rows={lines}
        storageKey="production-request-lines"
        rowKey={(line) => line.id}
        renderCell={renderCell}
        getSortValue={(key, line) => {
          if (key === 'actions' || key === 'line_no') return undefined
          const value = line[key as keyof ProductionRequestLine] as string | null
          //  Số lượng về dạng chuỗi: xếp theo SỐ, kẻo "900" đứng sau "3000".
          return NUMBER_KEYS.has(key) ? Number(value) : value
        }}
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        emptyMessage="Yêu cầu chưa có sản phẩm nào."
      />
      <p className="text-xs text-muted-foreground">
        Ba cột số cuối là tổng trên mọi đơn hàng sản xuất của dòng; đơn đã hủy chỉ tính số đã nhận về. Đơn nào đang làm
        dòng nào xem ở thẻ Đơn hàng sản xuất liên kết bên dưới.
      </p>
    </div>
  )
}
