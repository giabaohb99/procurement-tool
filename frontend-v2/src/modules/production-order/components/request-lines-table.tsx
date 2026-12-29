import { Eye } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ProductionRequestLine } from '../types/production-request'
import { dueNote } from '../utils/due-note'
import { boxText, expectedCountText } from '../utils/request-line-draft'
import { ValueOrEmpty } from './detail-fields'
import { progressPercent, ProgressTiles } from './progress-bars'
import { ReceivedProgress } from './received-progress'

const BASE_COLUMNS: LinesTableColumn[] = [
  { key: 'product', header: 'Sản phẩm', width: 220, hideable: false },
  { key: 'qty', header: 'SL yêu cầu', width: 140, align: 'right' },
  { key: 'need_date', header: 'Yêu cầu sẵn kho', width: 130 },
]
/** Đã duyệt (plan điều 62, 68): Dự kiến có hàng và ba cột số riêng, chỉ cột cuối có thanh. */
const APPROVED_COLUMNS: LinesTableColumn[] = [
  { key: 'expected_date', header: 'Dự kiến có hàng', width: 150 },
  { key: 'qty_ordered', header: 'Đã lên đơn', width: 110, align: 'right' },
  { key: 'qty_produced', header: 'NCC đã làm', width: 110, align: 'right' },
  { key: 'qty_received', header: 'Đã nhận về', width: 150 },
]
const DRAFT_COLUMNS: LinesTableColumn[] = [
  { key: 'wish_processor_name', header: 'NCC đề xuất', width: 170 },
]
const ACTION_COLUMN: LinesTableColumn = {
  key: 'actions',
  header: '',
  width: 56,
  align: 'center',
  hideable: false,
  sortable: false,
}

const NUMBER_KEYS = new Set(['qty', 'qty_ordered', 'qty_produced', 'qty_received'])

interface RequestLinesTableProps {
  lines: ProductionRequestLine[]
  /** Yêu cầu đã duyệt: bảng có cột tiến độ và ba ô số lớn ở trên. */
  approved: boolean
  onOpenLine: (index: number) => void
}

/**
 * Phần trăm của cả yêu cầu cho một số (plan điều 62): trung bình theo dòng, mỗi dòng chặn 100, như cách tính phần trăm
 * đã nhận về đang dùng.
 */
function averagePercent(
  lines: ProductionRequestLine[],
  pick: (line: ProductionRequestLine) => string,
): number {
  const counted = lines.filter((line) => Number(line.qty) > 0)
  if (counted.length === 0) return 0
  return Math.round(
    counted.reduce((sum, line) => sum + Math.min(100, progressPercent(pick(line), line.qty)), 0) /
      counted.length,
  )
}

/** Bảng *Danh sách sản phẩm* ở trang chi tiết khi chỉ xem (plan điều 62, 68; mẫu bản 2.6). Nút con mắt mở popup dòng. */
export function RequestLinesTable({ lines, approved, onOpenLine }: RequestLinesTableProps) {
  const columns = [...BASE_COLUMNS, ...(approved ? APPROVED_COLUMNS : DRAFT_COLUMNS), ACTION_COLUMN]

  const renderCell = (key: string, line: ProductionRequestLine, index: number) => {
    const unit = line.unit_name.toLowerCase()
    switch (key) {
      case 'product':
        return (
          <div>
            <span className="font-semibold">{line.product_code}</span>
            <p className="text-xs text-muted-foreground">{line.product_name}</p>
          </div>
        )
      case 'qty':
        return (
          <div className="tabular-nums">
            <span className="font-semibold">
              {formatQuantity(line.qty)} {unit}
            </span>
            <p className="text-xs text-muted-foreground">
              {boxText(Number(line.qty), line.pack_size)}
            </p>
          </div>
        )
      case 'wish_processor_name':
        //  Điều 60: ô trống khi chỉ xem ghi Chưa ghi, không để trắng.
        return <ValueOrEmpty>{line.wish_processor_name}</ValueOrEmpty>
      case 'need_date':
        //  Yêu cầu nhân bản để trống ngày này (plan điều 58): phải hiện rõ là còn thiếu, không để ô trắng.
        return line.need_date ? (
          formatDate(line.need_date)
        ) : (
          <span className="font-medium text-destructive">Chưa nhập</span>
        )
      case 'expected_date':
        return <ExpectedCell line={line} />
      case 'qty_ordered':
        return (
          <div className="tabular-nums">
            {formatQuantity(line.qty_ordered)}
            {Number(line.qty_skipped) > 0 && (
              <p className="text-xs whitespace-nowrap text-muted-foreground">
                đã bỏ {formatQuantity(line.qty_skipped)}
              </p>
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
            title="Xem chi tiết dòng"
            aria-label={`Chi tiết dòng ${index + 1}`}
            onClick={() => onOpenLine(index)}
          >
            <Eye className="size-4" />
          </Button>
        )
      default: {
        const value = line[key as keyof ProductionRequestLine] as string
        return NUMBER_KEYS.has(key) ? (
          <span className="tabular-nums">{formatQuantity(value)}</span>
        ) : (
          value
        )
      }
    }
  }

  return (
    <div className="space-y-2">
      {approved && (
        <ProgressTiles
          items={[
            { label: 'Đã lên đơn', percent: averagePercent(lines, (line) => line.qty_ordered) },
            { label: 'NCC đã làm', percent: averagePercent(lines, (line) => line.qty_produced) },
            { label: 'Đã nhận về', percent: averagePercent(lines, (line) => line.qty_received) },
          ]}
        />
      )}
      <LinesTable
        columns={columns}
        rows={lines}
        storageKey={approved ? 'production-request-lines-approved' : 'production-request-lines'}
        rowKey={(line) => line.id}
        renderCell={renderCell}
        getSortValue={(key, line) => {
          if (key === 'actions') return undefined
          if (key === 'product') return line.product_code
          const value = line[key as keyof ProductionRequestLine] as string | null
          //  Số lượng về dạng chuỗi: xếp theo SỐ, kẻo "900" đứng sau "3000".
          return NUMBER_KEYS.has(key) ? Number(value) : value
        }}
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        emptyMessage="Yêu cầu chưa có sản phẩm nào."
      />
    </div>
  )
}

/**
 * Ô *Dự kiến có hàng* (plan điều 62): ngày đậm, dòng phụ sớm / đúng hẹn / muộn so với ngày yêu cầu, muộn thì đỏ. Dòng lên
 * nhiều đơn mà chưa đơn nào cũng có ngày thì ghi thêm *1/2 đơn có ngày*. Máy chủ cũ chưa trả số đơn thì để trống.
 */
function ExpectedCell({ line }: { line: ProductionRequestLine }) {
  if (line.order_count === undefined) return null
  if (!line.expected_date) {
    return (
      <span className="text-muted-foreground">
        {line.order_count > 0 ? 'Chưa có ngày' : 'Chưa lên đơn'}
      </span>
    )
  }
  const due = dueNote(line.expected_date, line.need_date)
  const count = expectedCountText(line)
  return (
    <div>
      <span className={cn('font-semibold', due?.late && 'text-destructive')}>
        {formatDate(line.expected_date)}
      </span>
      {due && (
        <p
          className={cn(
            'text-xs',
            due.late ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400',
          )}
        >
          {due.text.toLowerCase()}
        </p>
      )}
      {count && <p className="text-xs text-muted-foreground">{count}</p>}
    </div>
  )
}
