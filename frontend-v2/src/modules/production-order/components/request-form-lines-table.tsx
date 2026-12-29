import { Copy, Pencil, X } from 'lucide-react'
import type { ReactNode } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import type { RequestOption } from '../types/production-request'
import {
  applyProduct,
  cartonRemainderText,
  setBottleQty,
  setCartonQty,
  setPackSize,
  type RequestLineDraft,
  type RequestLineErrors,
  type RequestLineField,
} from '../utils/request-line-draft'
import { DateCellInput } from './date-cell-input'
import { RequestProductName } from './request-product-name'
import { RequestProductSelect } from './request-product-select'

const COLUMNS: LinesTableColumn[] = [
  { key: 'line_no', header: 'No.', width: 48, align: 'center' },
  { key: 'product_code', header: 'Mã hàng *', width: 150, minWidth: 130, hideable: false },
  { key: 'product_name', header: 'Tên sản phẩm', width: 190, wrap: true },
  { key: 'category_name', header: 'Phân loại', width: 110, compactHidden: true },
  { key: 'unit_name', header: 'ĐVT', width: 60, compactHidden: true },
  { key: 'qty_carton', header: 'SL (thùng) *', width: 115, minWidth: 100, hideable: false },
  { key: 'pack_size', header: 'Quy cách (chai một thùng) *', width: 125, minWidth: 110, hideable: false, wrap: true },
  { key: 'qty', header: 'SL (chai, gói) *', width: 120, minWidth: 105, hideable: false },
  { key: 'need_date', header: 'Ngày yêu cầu sẵn kho *', width: 185, control: 'date', hideable: false },
  { key: 'wish_processor', header: 'NCC đề xuất', width: 170 },
  { key: 'actions', header: 'Thao tác', width: 120, align: 'center', hideable: false },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

interface RequestFormLinesTableProps {
  lines: RequestLineDraft[]
  processors: RequestOption[]
  /** Lỗi theo thứ tự dòng; chỉ có sau khi bấm Lưu hoặc Gửi duyệt. */
  errors: Record<number, RequestLineErrors>
  onChangeLine: (index: number, line: RequestLineDraft) => void
  onRemoveLine: (index: number) => void
  /** Nhân bản dòng: dòng mới nằm ngay dưới dòng gốc. */
  onDuplicateLine: (index: number) => void
  onOpenLine: (index: number) => void
  /** Ô ngày đang chứa chữ không đọc được thành ngày. */
  onDateInvalid: (lineKey: string, invalid: boolean) => void
}

/** Bảng dòng gõ được của trang tạo và sửa Yêu cầu sản xuất (M3). */
export function RequestFormLinesTable({
  lines,
  processors,
  errors,
  onChangeLine,
  onRemoveLine,
  onDuplicateLine,
  onOpenLine,
  onDateInvalid,
}: RequestFormLinesTableProps) {
  const processorOptions = processors.map((processor) => ({
    value: String(processor.id),
    label: processor.name,
    hint: processor.code,
  }))

  const renderCell = (key: string, line: RequestLineDraft, index: number): ReactNode => {
    const position = index + 1
    const lineErrors = errors[index] ?? {}
    const withError = (field: RequestLineField, control: ReactNode, below?: ReactNode) => (
      <div className="space-y-1">
        {control}
        {lineErrors[field] && (
          <p data-line-error className="text-xs whitespace-normal text-destructive">
            {lineErrors[field]}
          </p>
        )}
        {below}
      </div>
    )

    switch (key) {
      case 'line_no':
        return position
      case 'product_code':
        return withError(
          'product_id',
          <RequestProductSelect
            productId={line.product_id}
            productCode={line.product_code}
            ariaLabel={`Mã hàng dòng ${position}`}
            invalid={Boolean(lineErrors.product_id)}
            onPick={(product) => onChangeLine(index, applyProduct(line, product))}
          />,
        )
      case 'product_name':
        return <RequestProductName name={line.product_name} legalName={line.legal_name} />
      case 'category_name':
        return line.category_name
      case 'unit_name':
        return line.unit_name
      case 'qty_carton': {
        const remainder = cartonRemainderText(line)
        return withError(
          'qty_carton',
          <NumberInput
            aria-label={`Số thùng dòng ${position}`}
            value={line.qty_carton}
            maxDecimals={3}
            className={cn('h-8', lineErrors.qty_carton && 'border-destructive')}
            onChange={(value) => onChangeLine(index, setCartonQty(line, value))}
          />,
          remainder && <p className="text-xs whitespace-normal text-muted-foreground">{remainder}</p>,
        )
      }
      case 'pack_size':
        return withError(
          'pack_size',
          <NumberInput
            aria-label={`Quy cách thùng dòng ${position}`}
            value={line.pack_size}
            decimals={false}
            className={cn('h-8', lineErrors.pack_size && 'border-destructive')}
            onChange={(value) => onChangeLine(index, setPackSize(line, value))}
          />,
          //  Chưa có quy cách vẫn gõ được hai ô số lượng; chỉ nhắc, gửi duyệt mới đòi (plan điều 59).
          line.product_id != null && line.pack_size <= 0 && !lineErrors.pack_size && (
            <p className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">Chưa có quy cách</p>
          ),
        )
      case 'qty':
        return withError(
          'qty',
          <NumberInput
            aria-label={`Số chai, gói dòng ${position}`}
            value={line.qty}
            maxDecimals={3}
            className={cn('h-8', lineErrors.qty && 'border-destructive')}
            onChange={(value) => onChangeLine(index, setBottleQty(line, value))}
          />,
        )
      case 'need_date':
        return withError(
          'need_date',
          <DateCellInput
            size="sm"
            aria-label={`Ngày yêu cầu sẵn kho dòng ${position}`}
            value={line.need_date}
            onChange={(value) => onChangeLine(index, { ...line, need_date: value })}
            onInvalidChange={(invalid) => onDateInvalid(line.key, invalid)}
          />,
          //  Dòng đã lưu mà trống ngày (yêu cầu nhân bản, plan điều 58): nhắc ngay, không đợi bấm Gửi duyệt.
          line.id != null && !line.need_date && !lineErrors.need_date && (
            <p className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">Chưa nhập ngày</p>
          ),
        )
      case 'wish_processor':
        return (
          <SearchSelect
            size="sm"
            clearable
            value={line.wish_processor_id ? String(line.wish_processor_id) : ''}
            options={processorOptions}
            placeholder="Chọn nơi gia công"
            ariaLabel={`NCC đề xuất dòng ${position}`}
            className="w-full"
            onChange={(value) =>
              onChangeLine(index, {
                ...line,
                wish_processor_id: value ? Number(value) : null,
                wish_processor_name: processors.find((processor) => String(processor.id) === value)?.name ?? '',
              })
            }
          />
        )
      case 'actions':
        return (
          <div className="flex justify-center gap-1">
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-8"
              title="Chi tiết dòng"
              aria-label={`Chi tiết dòng ${position}`}
              onClick={() => onOpenLine(index)}
            >
              <Pencil className="size-4" />
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-8"
              title="Nhân bản dòng"
              aria-label={`Nhân bản dòng ${position}`}
              onClick={() => onDuplicateLine(index)}
            >
              <Copy className="size-4" />
            </Button>
            {lines.length > 1 && (
              <Button
                type="button"
                variant="ghost"
                size="icon"
                className="size-8 text-destructive"
                title="Xóa dòng"
                aria-label={`Xóa dòng ${position}`}
                onClick={() => onRemoveLine(index)}
              >
                <X className="size-4" />
              </Button>
            )}
          </div>
        )
      default:
        return null
    }
  }

  return (
    <div className="space-y-2">
      <LinesTable
        columns={COLUMNS}
        rows={lines}
        storageKey="production-request-form-lines"
        rowKey={(line) => line.key}
        renderCell={renderCell}
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        emptyMessage="Chưa có sản phẩm nào."
      />
      <p className="text-xs text-muted-foreground">
        Gõ số thùng thì ra số chai, gói; gõ số chai, gói thì ra số thùng; đổi quy cách thì ô gõ sau cùng giữ nguyên. Nút
        cây viết ở cột Thao tác mở đủ mọi ô của dòng: loại yêu cầu, mã BDM BTP, dự trù nhãn, dự trù BTP, vật tư khác, NVL
        khách mang qua, giá bán (chỉ ghi nhận, máy không kiểm), yêu cầu khác. NCC duyệt nhãn và khảo sát VTBB do bên Sản
        xuất ghi ở trang chi tiết sau khi gửi duyệt.
      </p>
    </div>
  )
}
