import { Copy, Pencil, Trash2 } from 'lucide-react'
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
import { formatUnitPrice } from '@/shared/utils/format-money'
import { specialSummary } from '../additions/special-items-card'
import { REQUEST_KIND, requestKindLabel } from '../config/request-line-fields'
import { LineBomField } from '../additions/line-bom'
import { DateCellInput } from './date-cell-input'
import { RequestProductSelect } from './request-product-select'

/** Bảy cột của bảng nhập lúc nháp, bị trả lại (plan điều 62; mẫu `vReqEdit` bản 2.6). */
const COLUMNS: LinesTableColumn[] = [
  { key: 'product', header: 'Sản phẩm *', width: 230, minWidth: 170, hideable: false },
  { key: 'qty_carton', header: 'Thùng *', width: 110, minWidth: 95, hideable: false },
  { key: 'pack_size', header: 'Quy cách *', width: 105, minWidth: 90, hideable: false },
  { key: 'qty', header: 'Chai, gói *', width: 125, minWidth: 105, hideable: false },
  {
    key: 'need_date',
    header: 'Ngày yêu cầu sẵn kho *',
    width: 185,
    control: 'date',
    hideable: false,
  },
  { key: 'bom', header: 'Định mức', width: 240, minWidth: 180 },
  { key: 'wish_processor', header: 'NCC đề xuất', width: 170 },
  { key: 'actions', header: '', width: 120, align: 'center', hideable: false },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

/**
 * Các ô đã ghi trong chi tiết dòng, bày thành dải ngắn dưới dòng (plan điều 71; mẫu `extra`). Loại yêu cầu chỉ ghi khi là
 * *Xử lý* vì *Mới* là mặc định.
 */
export function requestLineExtras(line: RequestLineDraft): { label: string; value: string }[] {
  return [
    {
      label: 'Loại',
      value: line.request_kind === REQUEST_KIND.NEW ? '' : requestKindLabel(line.request_kind),
    },
    { label: 'Mã BDM BTP', value: line.bdm_btp_code.trim() },
    {
      label: 'Giá bán thấp nhất',
      value: line.min_sale_price > 0 ? formatUnitPrice(line.min_sale_price) : '',
    },
    { label: 'Vật tư khác', value: specialSummary(line.other_material_note) },
    { label: 'NVL khách mang qua', value: specialSummary(line.customer_material_note) },
    { label: 'Yêu cầu khác', value: line.note.trim() },
  ].filter((item) => item.value)
}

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
  /** Ngày lập, để nhắc ngày yêu cầu sẵn kho đứng trước nó (L09, chỉ nhắc). */
  requestDate: string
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
  requestDate,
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
      case 'product':
        return withError(
          'product_id',
          <RequestProductSelect
            productId={line.product_id}
            productCode={line.product_code}
            ariaLabel={`Mã hàng dòng ${position}`}
            invalid={Boolean(lineErrors.product_id)}
            onPick={(product) => onChangeLine(index, applyProduct(line, product))}
          />,
          line.product_name && (
            <p className="text-xs whitespace-normal text-muted-foreground">
              {line.product_name}
              {line.unit_name && ` · ${line.unit_name}`}
            </p>
          ),
        )
      case 'qty_carton':
        return withError(
          'qty_carton',
          <NumberInput
            aria-label={`Số thùng dòng ${position}`}
            value={line.qty_carton}
            maxDecimals={3}
            className={cn('h-8', lineErrors.qty_carton && 'border-destructive')}
            onChange={(value) => onChangeLine(index, setCartonQty(line, value))}
          />,
        )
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
            <p className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">
              Chưa có quy cách
            </p>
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
          cartonRemainderText(line) && (
            <p className="text-xs whitespace-normal text-muted-foreground">
              {cartonRemainderText(line)}
            </p>
          ),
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
          line.id != null && !line.need_date && !lineErrors.need_date ? (
            <p className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">
              Chưa nhập ngày
            </p>
          ) : (
            //  L09: ngày yêu cầu sẵn kho trước ngày lập thì chỉ nhắc, không chặn.
            line.need_date && line.need_date < requestDate && !lineErrors.need_date && (
              <p className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">
                Trước ngày lập yêu cầu
              </p>
            )
          ),
        )
      case 'bom':
        return <LineBomField line={{ kind: 'request', id: line.id, key: line.key, productId: line.product_id }} label={`Định mức dòng ${position}`} />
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
                wish_processor_name:
                  processors.find((processor) => String(processor.id) === value)?.name ?? '',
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
                <Trash2 className="size-4" />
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
        storageKey="production-request-form-lines-v3"
        rowKey={(line) => line.key}
        renderCell={renderCell}
        renderSubRow={(line, index) => (
          <LineExtrasStrip line={line} position={index + 1} onOpen={() => onOpenLine(index)} />
        )}
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        emptyMessage="Chưa có sản phẩm nào."
      />
      <p className="text-xs text-muted-foreground">
        Gõ số thùng hoặc số chai, ô còn lại máy tự tính theo quy cách.
      </p>
    </div>
  )
}

/**
 * Dải dưới mỗi dòng ở phiếu nháp (plan điều 71; mẫu `kdr`): các ô đã ghi trong chi tiết dòng. Chưa ghi gì thì là đường
 * dẫn mời ghi; bấm là mở popup dòng.
 */
function LineExtrasStrip({
  line,
  position,
  onOpen,
}: {
  line: RequestLineDraft
  position: number
  onOpen: () => void
}) {
  const extras = requestLineExtras(line)
  return (
    <div
      className="flex flex-wrap items-baseline gap-x-4 gap-y-1 text-sm"
      data-testid={`line-extras-${position}`}
    >
      {extras.map((item) => (
        <span key={item.label}>
          <span className="text-muted-foreground">{item.label}:</span> {item.value}
        </span>
      ))}
      <button type="button" className="text-sm text-primary hover:underline" onClick={onOpen}>
        {extras.length > 0 ? 'Sửa' : 'Thêm loại yêu cầu, mã BDM BTP, ghi chú'}
      </button>
    </div>
  )
}
