import { Pencil, Plus, X } from 'lucide-react'
import { useState } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { STOCK_CONDITION, labelOf } from '@/shared/constants/statuses'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { HelpHint } from '@/shared/ui/help-hint'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ProductBrandOption, UnitOption } from '../api/stock-catalog-api'
import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { LOT_SOURCE } from '../types/stock-lot'
import { effectiveQty, formatStockQty, HIDDEN_STOCK_HINT, hidesStock, type LineStockView } from '../utils/stock-doc-form'
import { itemRoleLabel } from '../utils/item-role'
import { AUTO_LOT_NOTE } from './stock-lot-picker'
import {
  buildStockDocLineColumns,
  getStockDocLineLayout,
  formatLineBrand,
  getEmptyBrandLabel,
  isLineEntryOpen,
  LINE_FIELD_HINTS,
  renderStockDocLineField,
  type StockDocLineLayout,
} from './stock-doc-line-fields'

interface StockDocLinesTableProps {
  docType: number
  lines: StockDocLineDraft[]
  onChange: (lines: StockDocLineDraft[]) => void
  onAddLine: () => void
  /** Mở hộp chi tiết của dòng thứ `index` (nút bút chì ở cột thao tác như bảng ĐMH, bấm thẻ trên điện thoại). */
  onOpenLine: (index: number) => void
  /** Sửa được dòng (phiếu mới hoặc nháp, có quyền). */
  editable: boolean
  /** Loại nhập xuất có giá bán (xuất bán nội bộ, bán cho nơi gia công): hiện cột đơn giá bán, thành tiền bán. */
  saleLine: boolean
  brands: ProductBrandOption[]
  /** Danh mục đơn vị cho ô *đơn vị giao dịch*. */
  units: UnitOption[]
  /** Tồn trước / tồn sau theo id dòng, từ lần xem trước gần nhất. Trống = chưa kiểm tồn. */
  stockByLine: Map<number, LineStockView>
  /** Đếm mù của kiểm kê bản nhẹ: giấu tồn sổ, số chênh của dòng đếm, tồn trước, tồn sau. */
  hideBook?: boolean
  /** D18: người xem không được xem giá của phiếu, bỏ mọi cột tiền kể cả khi đang sửa. */
  hideMoney?: boolean
  /** Phiếu nhập nháp ở kho vật lý (plan 261216): ô tình trạng ba mục, cột chỉ xem *Vào kho con*. */
  routeBySite?: boolean
  /** Chuyển hai bước (T1 bản rà seri): không có cột *Số seri*; hộp chi tiết dòng ghi câu `TWO_STEP_SERIAL_NOTE`. */
  serialsOff?: boolean
  /** Kho con máy xếp theo khóa dòng (`receipt-route`), dùng khi `routeBySite`. Vắng: màn không hỏi máy (thiếu quyền), ô hiện gạch ngang. */
  routes?: ReadonlyMap<string, ReceiptRouteLine>
  /** Kho bên giao của phiếu, cho hộp chọn lô (thiết kế lô 08 mục 3.3). */
  lotWarehouseId?: number | null
  /** Công ty của phiếu, cho hộp chọn seri. */
  stockCompanyId?: number | null
  /** Người xem có `stock.read`: hộp chọn lô hiện số còn. */
  canSeeStock?: boolean
  /** Đối tác (nhà cung cấp) của phiếu: nơi làm ra của lô tạo ở dòng nhập. */
  lotSupplierId?: number | null
}

/**
 * Cột của bảng: số thứ tự, các ô của dòng theo bố cục, Hành động. Nhận NGUYÊN bố cục: trước đây bảng chép tay từng cờ (để nhớ
 * bằng `useMemo`) nên làm rơi `serials`, `postedCost`, `editable`; cột Số seri và Đơn giá không bao giờ hiện (A1 soát dev
 * 22/12/2026).
 */
function buildTableColumns(layout: StockDocLineLayout, editable: boolean): LinesTableColumn[] {
  return [
    { key: 'no', header: '#', width: 52, minWidth: 44, hideable: false, defaultPinned: true, align: 'center' },
    ...buildStockDocLineColumns(layout).map(withHeaderHint),
    { key: 'actions', header: 'Hành động', width: editable ? 96 : 64, align: 'center', hideable: false },
  ]
}

/**
 * Bảng dòng của phiếu kho (M2) trên `LinesTable` chung. Cột theo mục 5 tệp 05: mã, tên, đơn vị, thương hiệu, tình trạng,
 * (phiếu chuyển) thương hiệu nhận, tình trạng nhận, số lượng, giá, tồn trước, tồn sau, ghi chú. Ô và luật ẩn cột khai một
 * chỗ ở `stock-doc-line-fields.tsx`, dùng chung với hộp chi tiết dòng.
 *
 * Nút bút chì ở cột thao tác (như bảng dòng ĐMH) mở hộp chi tiết của dòng: xem đủ mọi ô không phải cuộn ngang. Trên điện
 * thoại bảng đổi thành thẻ, bấm thẻ mở cùng hộp đó.
 *
 * Tồn trước / tồn sau lấy từ đường xem trước của máy chủ, chỉ có ở dòng ĐÃ LƯU; dòng mới hoặc vừa sửa hiện trống tới lần
 * *Kiểm tồn* kế. Tồn sau âm thì tô đỏ và ghi rõ thiếu bao nhiêu.
 */
export function StockDocLinesTable({
  docType,
  lines,
  onChange,
  onAddLine,
  onOpenLine,
  editable,
  saleLine,
  brands,
  units,
  stockByLine,
  hideBook = false,
  hideMoney = false,
  routeBySite = false,
  serialsOff = false,
  routes,
  lotWarehouseId = null,
  stockCompanyId = null,
  canSeeStock = false,
  lotSupplierId = null,
}: StockDocLinesTableProps) {
  const asCards = useIsMobile()
  const layout = getStockDocLineLayout(docType, lines, editable, saleLine, hideBook, hideMoney, routeBySite, serialsOff)
  const stockOf = (line: StockDocLineDraft) => (line.id && !layout.hideBook ? stockByLine.get(line.id) : undefined)
  //  Dòng đang mở phần *nhập theo đơn vị khác* (chưa gõ gì). Dòng đã có đơn vị giao dịch thì luôn mở.
  const [entryOpen, setEntryOpen] = useState<ReadonlySet<string>>(() => new Set())

  const { receipt } = layout
  const routed = Boolean(layout.routeBySite)
  const columns = buildTableColumns(layout, editable)

  const update = (index: number, patch: Partial<StockDocLineDraft>) =>
    onChange(lines.map((line, i) => (i === index ? { ...line, ...patch } : line)))
  const remove = (index: number) => onChange(lines.filter((_, i) => i !== index))

  const renderCell = (key: string, line: StockDocLineDraft, index: number) => {
    const rowLabel = `dòng ${index + 1}`
    //  Cột # ghim bên trái nên luôn thấy: bấm số thứ tự cũng mở hộp chi tiết, khỏi cuộn ngang tới cột Hành động.
    if (key === 'no') {
      return (
        <button
          type="button"
          className="text-primary tabular-nums underline-offset-2 hover:underline"
          aria-label={`Mở chi tiết ${rowLabel}`}
          title="Chi tiết dòng"
          onClick={() => onOpenLine(index)}
        >
          {index + 1}
        </button>
      )
    }
    if (key === 'actions') {
      return (
        <div className="flex items-center justify-center gap-1">
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            aria-label={`Xem chi tiết ${rowLabel}`}
            title="Chi tiết dòng"
            onClick={() => onOpenLine(index)}
          >
            <Pencil />
          </Button>
          {editable && (
            <Button type="button" variant="ghost" size="icon-sm" aria-label={`Xóa ${rowLabel}`} title="Xóa dòng" onClick={() => remove(index)}>
              <X className="text-destructive" />
            </Button>
          )}
        </div>
      )
    }
    return renderStockDocLineField(key, line, {
      layout,
      editable,
      brands,
      units,
      stock: stockOf(line),
      rowLabel,
      route: routes?.get(line.key),
      routing: routes !== undefined,
      lotWarehouseId,
      stockCompanyId,
      canSeeStock,
      lotSupplierId,
      entryOpen: isLineEntryOpen(line, entryOpen.has(line.key)),
      onOpenEntry: () => setEntryOpen((current) => new Set(current).add(line.key)),
      onCloseEntry: () =>
        setEntryOpen((current) => {
          const next = new Set(current)
          next.delete(line.key)
          return next
        }),
      update: (patch) => update(index, patch),
    })
  }

  const addButton = editable ? (
    <Button type="button" size="sm" variant="outline" onClick={onAddLine}>
      <Plus className="size-4" />
      Thêm dòng
    </Button>
  ) : undefined
  const emptyMessage = editable ? 'Chưa có dòng nào. Bấm Thêm dòng để chọn mã hàng.' : 'Phiếu không có dòng nào.'

  if (asCards) {
    return (
      <section aria-label="Dòng hàng" className="space-y-2">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-semibold">Dòng hàng</h2>
          {addButton}
        </div>
        {lines.length === 0 && <p className="text-sm text-muted-foreground">{emptyMessage}</p>}
        <ul className="divide-y rounded-md border">
          {lines.map((line, index) => (
            <li key={line.key}>
              <StockDocLineCard
                line={line}
                index={index}
                brands={brands}
                emptyBrandLabel={getEmptyBrandLabel(receipt, editable)}
                stock={stockOf(line)}
                target={routed && routes && line.product_id ? routeText(routes.get(line.key)) : undefined}
                onOpen={() => onOpenLine(index)}
              />
            </li>
          ))}
        </ul>
      </section>
    )
  }

  //  Thiết kế lô 08 mục 3.3: dòng có lô máy chọn thì dưới bảng nói rõ máy lấy theo hạn và cách đổi.
  //  P1 hợp đồng seri: dòng có seri máy không chọn lô theo hạn, nên không tính vào câu này.
  const autoLotNote = lines.some((line) => line.lot_source === LOT_SOURCE.AUTO && !line.serial_nos.length) ? (
    <p className="px-1 pt-1 text-xs text-muted-foreground">{AUTO_LOT_NOTE}</p>
  ) : null

  const table = (
    <LinesTable
      columns={columns}
      rows={lines}
      storageKey={`inventory.stock-doc-lines.${docType}`}
      rowKey={(line) => line.key}
      renderCell={renderCell}
      title="Dòng hàng"
      actions={addButton}
      emptyMessage={emptyMessage}
      cellClassName={(key, line) => {
        const stock = stockOf(line)
        return key === 'qty_after' && stock && stock.shortage > 0 ? 'bg-red-50 dark:bg-red-950' : undefined
      }}
    />
  )
  if (autoLotNote === null) return table
  return (
    <div className="min-w-0">
      {table}
      {autoLotNote}
    </div>
  )
}

/**
 * Cột khó hiểu (đơn vị giao dịch, quy cách thùng...) có dấu (?) cạnh tên, rê chuột ra lời giải thích kèm ví dụ số. Tiêu đề tự
 * vẽ nên cột đó thôi bấm để xếp; các cột này là cột phụ, xếp theo chúng không ai cần.
 */
function withHeaderHint(column: LinesTableColumn): LinesTableColumn {
  const hint = LINE_FIELD_HINTS[column.key]
  if (!hint) return column
  return {
    ...column,
    headerContent: (
      <span className="inline-flex min-w-0 items-center gap-1">
        <span className="truncate">{column.header}</span>
        <HelpHint label={`${column.header} nghĩa là gì`}>{hint}</HelpHint>
      </span>
    ),
  }
}

interface StockDocLineCardProps {
  line: StockDocLineDraft
  index: number
  brands: readonly ProductBrandOption[]
  /** Chữ khi dòng chưa có thương hiệu: gợi ý *Theo mã* chỉ ở phiếu nhập đang sửa, còn lại *Chưa có thương hiệu*. */
  emptyBrandLabel: string
  stock?: LineStockView
  /** Phiếu nhập ở kho vật lý: chữ *Vào kho con* của dòng. */
  target?: { text: string; error: boolean }
  onOpen: () => void
}

/**
 * Một dòng phiếu ở khổ điện thoại: mã, tên, số lượng, thương hiệu, tình trạng; bấm cả thẻ mở hộp chi tiết (sửa ở đó).
 * Ruột thẻ dựng bằng `<span>`: nội dung của `<button>` chỉ được là chữ / phần tử dòng.
 */
function StockDocLineCard({ line, index, brands, emptyBrandLabel, stock, target, onOpen }: StockDocLineCardProps) {
  const brand = formatLineBrand(brands, line.brand_id, emptyBrandLabel)
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-label={`Xem chi tiết dòng ${index + 1}`}
      className="flex w-full items-start gap-2 p-3 text-left hover:bg-accent/40"
    >
      <span className="shrink-0 text-xs leading-5 text-muted-foreground tabular-nums">{index + 1}.</span>
      <span className="min-w-0 flex-1 space-y-0.5">
        <span className="line-clamp-2 block text-sm font-medium">{line.product_name || line.product_code || 'Chưa chọn mã hàng'}</span>
        <span className="block text-xs text-muted-foreground">
          <span className="font-medium text-sky-600 dark:text-sky-400">{line.product_code}</span>
          {line.product_code && <span aria-hidden="true"> · </span>}
          {brand} · {labelOf(STOCK_CONDITION, String(line.condition))}
        </span>
        {target && (
          <span className={cn('block text-xs', target.error ? 'text-destructive' : 'text-muted-foreground')}>{target.text}</span>
        )}
        {stock && (
          <span
            className={cn('block text-xs tabular-nums', stock.shortage > 0 ? 'text-destructive' : 'text-muted-foreground')}
            title={hidesStock(stock.before, stock.after) ? HIDDEN_STOCK_HINT : undefined}
          >
            Tồn trước {formatStockQty(stock.before)}, tồn sau {formatStockQty(stock.after)}
          </span>
        )}
      </span>
      <span className="shrink-0 text-sm font-semibold tabular-nums">
        {/*  Dòng đếm: hiện số đếm (số chênh để lộ tồn sổ khi đếm mù). */}
        {line.is_count_line
          ? line.counted_qty === null
            ? 'Chưa đếm'
            : `Đếm ${formatQuantity(line.counted_qty)}`
          : formatQuantity(effectiveQty(line))}{' '}
        {line.unit_name}
      </span>
    </button>
  )
}

/** Chữ *Vào kho con* ở thẻ dòng trên điện thoại. */
function routeText(route: ReceiptRouteLine | undefined): { text: string; error: boolean } {
  if (!route) return { text: 'Vào ngăn: đang xếp', error: false }
  if (route.error || route.warehouse_id === null) return { text: route.error || 'Máy không xếp được ngăn', error: true }
  //  Loại mã kèm theo khi máy chủ trả: *Vào ngăn: Dùng được · Nguyên liệu* (ngăn Dùng được không ghi tên kho, N3 demo 21/12).
  const role = typeof route.item_role === 'number' ? ` · ${itemRoleLabel(route.item_role, route.item_role_label)}` : ''
  return { text: `Vào ngăn: ${route.warehouse_name}${role}`, error: false }
}
