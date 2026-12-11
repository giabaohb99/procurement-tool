import { Plus, Repeat, X } from 'lucide-react'
import { useMemo, useState } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { STOCK_CONDITION, labelOf } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { ProductBrandOption, UnitOption } from '../api/stock-catalog-api'
import { allowsNegativeQty, isTransferDoc, typesUnitCost } from '../config/stock-doc-fields'
import type { StockDocLineDraft } from '../types/stock-doc'
import { effectiveQty, usesEntryUnit, type LineStockView } from '../utils/stock-doc-form'
import { SignedNumberInput } from './signed-number-input'
import { StockProductPicker } from './stock-product-picker'

/** Giá trị ô thương hiệu cho *Dùng chung* (`brand_id = null`). Radix không nhận chuỗi rỗng làm giá trị mục. */
const SHARED_BRAND = 'shared'

interface StockDocLinesTableProps {
  docType: number
  lines: StockDocLineDraft[]
  onChange: (lines: StockDocLineDraft[]) => void
  onAddLine: () => void
  /** Sửa được dòng (phiếu mới hoặc nháp, có quyền). */
  editable: boolean
  /** Loại nhập xuất có giá bán (xuất bán nội bộ, bán cho nơi gia công): hiện cột đơn giá bán, thành tiền bán. */
  saleLine: boolean
  brands: ProductBrandOption[]
  /** Danh mục đơn vị cho ô *đơn vị giao dịch*. */
  units: UnitOption[]
  /** Tồn trước / tồn sau theo id dòng, từ lần xem trước gần nhất. Trống = chưa kiểm tồn. */
  stockByLine: Map<number, LineStockView>
}

/**
 * Bảng dòng của phiếu kho (M2) trên `LinesTable` chung. Cột theo mục 5 tệp 05: mã, tên, đơn vị, thương hiệu, tình trạng,
 * (phiếu chuyển) thương hiệu nhận, tình trạng nhận, số lượng, giá, tồn trước, tồn sau, ghi chú.
 *
 * Tồn trước / tồn sau lấy từ đường xem trước của máy chủ, chỉ có ở dòng ĐÃ LƯU; dòng mới hoặc vừa sửa hiện trống tới lần
 * *Kiểm tồn* kế. Tồn sau âm thì tô đỏ và ghi rõ thiếu bao nhiêu.
 */
export function StockDocLinesTable({
  docType,
  lines,
  onChange,
  onAddLine,
  editable,
  saleLine,
  brands,
  units,
  stockByLine,
}: StockDocLinesTableProps) {
  const transfer = isTransferDoc(docType)
  const withCost = typesUnitCost(docType)
  const signed = allowsNegativeQty(docType)
  //  Không tự che tiền theo quyền: máy chủ đã bỏ / trả `null` ở chỗ người xem không được xem. Phiếu nhập luôn có cột vì
  //  người lập gõ giá; loại khác có cột khi máy chủ trả ít nhất một thành tiền.
  const showMoney = withCost || lines.some((line) => line.amount !== null)
  //  Dòng đang mở phần *nhập theo đơn vị khác* (chưa gõ gì). Dòng đã có đơn vị giao dịch thì luôn mở.
  const [entryOpen, setEntryOpen] = useState<ReadonlySet<string>>(() => new Set())
  const isEntryOpen = (line: StockDocLineDraft) => usesEntryUnit(line) || line.entry_unit_id !== null || entryOpen.has(line.key)

  const columns = useMemo<LinesTableColumn[]>(() => {
    const cols: LinesTableColumn[] = [
      { key: 'no', header: '#', width: 44, minWidth: 40, hideable: false, defaultPinned: true, align: 'center' },
      { key: 'product', header: 'Mã hàng *', width: 240, minWidth: 160, hideable: false, defaultPinned: true },
      { key: 'unit', header: 'Đơn vị', width: 80 },
      { key: 'brand', header: 'Thương hiệu', width: 160 },
      { key: 'condition', header: 'Tình trạng', width: 130 },
      //  Chưa có đường API danh mục lô: ô chỉ hiện lô đang có trên dòng và giữ nguyên khi lưu (chọn / tạo lô làm ở M10).
      { key: 'lot', header: 'Lô', width: 110, compactHidden: true },
    ]
    if (transfer) {
      cols.push({ key: 'to_brand', header: 'Thương hiệu nhận', width: 160 }, { key: 'to_condition', header: 'Tình trạng nhận', width: 130 })
    }
    cols.push(
      { key: 'qty_requested', header: 'Số yêu cầu', width: 110, align: 'right', compactHidden: true },
      { key: 'qty', header: signed ? 'Số chênh *' : 'Số thực *', width: 130, align: 'right' },
      { key: 'entry_unit', header: 'Đơn vị giao dịch', width: 170, compactHidden: true },
      { key: 'entry_qty', header: 'Số theo đơn vị giao dịch', width: 130, align: 'right', compactHidden: true },
      { key: 'entry_factor', header: 'Hệ số', width: 100, align: 'right', compactHidden: true },
    )
    if (withCost) {
      cols.push(
        { key: 'entry_unit_cost', header: 'Giá một đơn vị giao dịch', width: 140, align: 'right', compactHidden: true },
        { key: 'unit_cost', header: 'Đơn giá', width: 140, align: 'right' },
        { key: 'vat_rate', header: 'VAT %', width: 80, align: 'right', compactHidden: true },
      )
    }
    if (showMoney) cols.push({ key: 'amount', header: 'Thành tiền', width: 130, align: 'right' })
    if (saleLine) {
      cols.push(
        { key: 'sale_price', header: 'Đơn giá bán', width: 130, align: 'right' },
        { key: 'sale_amount', header: 'Thành tiền bán', width: 130, align: 'right' },
      )
    }
    cols.push(
      { key: 'pack_qty', header: 'Số thùng', width: 100, align: 'right', compactHidden: true },
      { key: 'pack_size', header: 'Quy cách thùng', width: 110, align: 'right', compactHidden: true },
    )
    cols.push(
      { key: 'qty_before', header: 'Tồn trước', width: 110, align: 'right' },
      { key: 'qty_after', header: 'Tồn sau', width: 130, align: 'right' },
      { key: 'note', header: 'Ghi chú', width: 200, compactHidden: true },
    )
    if (editable) cols.push({ key: 'actions', header: 'Xóa dòng', width: 64, align: 'center', hideable: false })
    return cols
  }, [transfer, withCost, showMoney, signed, editable, saleLine])

  const update = (index: number, patch: Partial<StockDocLineDraft>) =>
    onChange(lines.map((line, i) => (i === index ? { ...line, ...patch } : line)))

  const brandName = (id: number | null) => (id ? (brands.find((b) => b.id === id)?.name ?? `#${id}`) : 'Dùng chung')

  const brandSelect = (value: number | null, onPick: (id: number | null) => void, label: string, highlight = false) => (
    <Select value={value ? String(value) : SHARED_BRAND} onValueChange={(v) => onPick(v === SHARED_BRAND ? null : Number(v))}>
      <SelectTrigger aria-label={label} className={cn('h-8 w-full text-xs', highlight && 'bg-amber-50 dark:bg-amber-950/40')}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={SHARED_BRAND}>Dùng chung</SelectItem>
        {brands.map((b) => (
          <SelectItem key={b.id} value={String(b.id)}>
            {b.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const conditionSelect = (value: number, onPick: (v: number) => void, label: string, highlight = false) => (
    <Select value={String(value)} onValueChange={(v) => onPick(Number(v))}>
      <SelectTrigger aria-label={label} className={cn('h-8 w-full text-xs', highlight && 'bg-amber-50 dark:bg-amber-950/40')}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {STOCK_CONDITION.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const renderCell = (key: string, line: StockDocLineDraft, index: number) => {
    const stock = line.id ? stockByLine.get(line.id) : undefined
    const rowLabel = `dòng ${index + 1}`
    switch (key) {
      case 'no':
        return <span className="text-muted-foreground tabular-nums">{index + 1}</span>
      case 'product':
        return editable ? (
          <StockProductPicker
            code={line.product_code}
            name={line.product_name}
            ariaLabel={`Mã hàng ${rowLabel}`}
            onPick={(product) =>
              update(index, {
                product_id: product.id,
                product_code: product.code,
                product_name: product.name,
                unit_name: product.unit,
                //  Điền sẵn thương hiệu của mã nếu có (mục 5 tệp 05); người lập đổi được.
                brand_id: product.brand_id ?? line.brand_id,
              })
            }
          />
        ) : (
          <div className="min-w-0">
            <div className="truncate font-semibold">{line.product_code}</div>
            <div className="truncate text-xs text-muted-foreground">{line.product_name}</div>
          </div>
        )
      case 'unit':
        return line.unit_name
      case 'brand':
        return editable ? brandSelect(line.brand_id, (id) => update(index, { brand_id: id }), `Thương hiệu ${rowLabel}`) : brandName(line.brand_id)
      case 'condition':
        return editable
          ? conditionSelect(line.condition, (v) => update(index, { condition: v }), `Tình trạng ${rowLabel}`)
          : labelOf(STOCK_CONDITION, String(line.condition))
      case 'to_brand': {
        //  Trống nghĩa là bằng bên giao — hiện đúng giá trị sẽ ghi; khác bên giao thì tô sáng ô đó.
        const effective = line.to_brand_id ?? line.brand_id
        const changed = effective !== line.brand_id
        return editable
          ? brandSelect(effective, (id) => update(index, { to_brand_id: id }), `Thương hiệu nhận ${rowLabel}`, changed)
          : <span className={cn(changed && 'font-semibold text-amber-700 dark:text-amber-400')}>{brandName(effective)}</span>
      }
      case 'to_condition': {
        const effective = line.to_condition ?? line.condition
        const changed = effective !== line.condition
        return editable
          ? conditionSelect(effective, (v) => update(index, { to_condition: v }), `Tình trạng nhận ${rowLabel}`, changed)
          : (
              <span className={cn(changed && 'font-semibold text-amber-700 dark:text-amber-400')}>
                {labelOf(STOCK_CONDITION, String(effective))}
              </span>
            )
      }
      case 'lot':
        return line.lot_no
      case 'qty_requested':
        return editable ? (
          <NumberInput
            value={line.qty_requested ?? 0}
            onChange={(v) => update(index, { qty_requested: v || null })}
            aria-label={`Số yêu cầu ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.qty_requested !== null ? formatQuantity(line.qty_requested) : ''}</span>
        )
      case 'entry_unit': {
        if (!isEntryOpen(line)) {
          return editable ? (
            <Button
              type="button"
              variant="link"
              size="sm"
              className="h-auto px-0 text-xs"
              onClick={() => setEntryOpen((current) => new Set(current).add(line.key))}
            >
              <Repeat className="size-3.5" />
              Nhập theo đơn vị khác
            </Button>
          ) : null
        }
        if (!editable) return line.entry_unit_name
        return (
          <div className="flex items-center gap-1">
            <Select
              value={line.entry_unit_id ? String(line.entry_unit_id) : undefined}
              onValueChange={(v) => {
                const unit = units.find((u) => u.id === Number(v))
                update(index, { entry_unit_id: Number(v), entry_unit_name: unit?.name ?? '' })
              }}
            >
              <SelectTrigger aria-label={`Đơn vị giao dịch ${rowLabel}`} className="h-8 w-full text-xs">
                <SelectValue placeholder="Chọn đơn vị" />
              </SelectTrigger>
              <SelectContent>
                {units.map((u) => (
                  <SelectItem key={u.id} value={String(u.id)}>
                    {u.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-7 shrink-0"
              aria-label={`Bỏ nhập theo đơn vị khác ${rowLabel}`}
              title="Bỏ, gõ thẳng theo đơn vị tồn"
              onClick={() => {
                setEntryOpen((current) => {
                  const next = new Set(current)
                  next.delete(line.key)
                  return next
                })
                //  Giữ lại số đã quy đổi làm số thực để người dùng không mất số vừa gõ.
                update(index, {
                  qty: effectiveQty(line),
                  entry_unit_id: null,
                  entry_unit_name: '',
                  entry_qty: null,
                  entry_factor: 1,
                  entry_unit_cost: null,
                })
              }}
            >
              <X className="size-3.5" />
            </Button>
          </div>
        )
      }
      case 'entry_qty':
        if (!isEntryOpen(line)) return ''
        return editable ? (
          <NumberInput
            value={line.entry_qty ?? 0}
            onChange={(v) => update(index, { entry_qty: v })}
            aria-label={`Số theo đơn vị giao dịch ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.entry_qty !== null ? formatQuantity(line.entry_qty) : ''}</span>
        )
      case 'entry_factor':
        if (!isEntryOpen(line)) return ''
        return editable ? (
          <NumberInput
            value={line.entry_factor}
            onChange={(v) => update(index, { entry_factor: v > 0 ? v : 1 })}
            maxDecimals={6}
            aria-label={`Hệ số ${rowLabel}`}
            title="Một đơn vị giao dịch bằng bao nhiêu đơn vị tồn"
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{formatQuantity(line.entry_factor)}</span>
        )
      case 'entry_unit_cost':
        if (!isEntryOpen(line)) return ''
        return editable ? (
          <NumberInput
            value={line.entry_unit_cost ?? 0}
            onChange={(v) => update(index, { entry_unit_cost: v || null })}
            maxDecimals={2}
            aria-label={`Giá một đơn vị giao dịch ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.entry_unit_cost !== null ? formatUnitPrice(line.entry_unit_cost) : ''}</span>
        )
      case 'vat_rate':
        return editable ? (
          <NumberInput
            value={line.vat_rate ?? 0}
            onChange={(v) => update(index, { vat_rate: v || null })}
            max={100}
            maxDecimals={2}
            aria-label={`VAT ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.vat_rate !== null ? `${line.vat_rate}%` : ''}</span>
        )
      case 'sale_price':
        return editable ? (
          <NumberInput
            value={line.sale_price ?? 0}
            onChange={(v) => update(index, { sale_price: v || null })}
            maxDecimals={PRICE_MAX_DECIMALS}
            aria-label={`Đơn giá bán ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.sale_price !== null ? formatUnitPrice(line.sale_price) : ''}</span>
        )
      case 'sale_amount': {
        const value = line.sale_amount ?? (line.sale_price ? effectiveQty(line) * line.sale_price : null)
        return value !== null ? <span className="tabular-nums">{formatMoney(value)}</span> : ''
      }
      case 'pack_qty':
        return editable ? (
          <NumberInput
            value={line.pack_qty ?? 0}
            onChange={(v) => update(index, { pack_qty: v || null })}
            aria-label={`Số thùng ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.pack_qty !== null ? formatQuantity(line.pack_qty) : ''}</span>
        )
      case 'pack_size':
        return editable ? (
          <NumberInput
            value={line.pack_size ?? 0}
            onChange={(v) => update(index, { pack_size: v ? Math.round(v) : null })}
            decimals={false}
            aria-label={`Quy cách thùng ${rowLabel}`}
            className="h-8 text-right"
          />
        ) : (
          <span className="tabular-nums">{line.pack_size ?? ''}</span>
        )
      case 'qty':
        //  Đang nhập theo đơn vị khác: số thực do máy chủ quy đổi, ô chỉ hiện kết quả.
        if (usesEntryUnit(line)) {
          return (
            <span className="tabular-nums" title="Quy đổi từ số theo đơn vị giao dịch nhân hệ số">
              {formatQuantity(effectiveQty(line))}
            </span>
          )
        }
        if (!editable) return <span className="tabular-nums">{formatQuantity(line.qty)}</span>
        return signed ? (
          <SignedNumberInput value={line.qty} onChange={(qty) => update(index, { qty })} ariaLabel={`Số chênh ${rowLabel}`} className="h-8 text-right" />
        ) : (
          <NumberInput value={line.qty} onChange={(qty) => update(index, { qty })} aria-label={`Số thực ${rowLabel}`} className="h-8 text-right" />
        )
      case 'unit_cost': {
        //  Nhập theo đơn vị khác có giá một đơn vị giao dịch: đơn giá theo đơn vị tồn = giá đó chia hệ số (máy chủ tính).
        const derived =
          usesEntryUnit(line) && line.entry_unit_cost !== null ? line.entry_unit_cost / (line.entry_factor || 1) : null
        const cost = derived ?? line.unit_cost
        const withVat = cost && line.vat_rate ? cost * (1 + line.vat_rate / 100) : null
        return (
          <div className="min-w-0">
            {editable && derived === null ? (
              <NumberInput
                value={line.unit_cost ?? 0}
                onChange={(value) => update(index, { unit_cost: value })}
                maxDecimals={PRICE_MAX_DECIMALS}
                aria-label={`Đơn giá ${rowLabel}`}
                className="h-8 text-right"
              />
            ) : (
              <span className="tabular-nums">{cost !== null ? formatUnitPrice(cost) : ''}</span>
            )}
            {withVat !== null && (
              <div className="text-[11px] text-muted-foreground tabular-nums">giá gồm VAT {formatUnitPrice(withVat)}</div>
            )}
          </div>
        )
      }
      case 'amount': {
        if (line.amount !== null) return <span className="tabular-nums">{formatMoney(line.amount)}</span>
        //  Phiếu nhập chưa xác nhận: thành tiền tạm tính từ số và giá người lập gõ.
        if (withCost && usesEntryUnit(line) && line.entry_unit_cost) {
          return (
            <span className="text-muted-foreground tabular-nums" title="Tạm tính, chốt lúc xác nhận">
              {formatMoney((line.entry_qty ?? 0) * line.entry_unit_cost)}
            </span>
          )
        }
        if (withCost && line.unit_cost) {
          return (
            <span className="text-muted-foreground tabular-nums" title="Tạm tính, chốt lúc xác nhận">
              {formatMoney(effectiveQty(line) * line.unit_cost)}
            </span>
          )
        }
        return ''
      }
      case 'qty_before':
        return stock ? <span className="tabular-nums">{formatQuantity(stock.before)}</span> : ''
      case 'qty_after':
        if (!stock) return ''
        return stock.shortage > 0 ? (
          <span className="font-semibold text-destructive tabular-nums" title={`Thiếu ${formatQuantity(stock.shortage)}`}>
            {formatQuantity(stock.after)} (thiếu {formatQuantity(stock.shortage)})
          </span>
        ) : (
          <span className="tabular-nums">{formatQuantity(stock.after)}</span>
        )
      case 'note':
        return editable ? (
          <Input
            value={line.note}
            maxLength={255}
            aria-label={`Ghi chú ${rowLabel}`}
            className="h-8"
            onChange={(event) => update(index, { note: event.target.value })}
          />
        ) : (
          line.note
        )
      case 'actions':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Xóa ${rowLabel}`}
            onClick={() => onChange(lines.filter((_, i) => i !== index))}
          >
            <X className="size-4 text-destructive" />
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
      storageKey={`inventory.stock-doc-lines.${docType}`}
      rowKey={(line) => line.key}
      renderCell={renderCell}
      title="Dòng hàng"
      actions={
        editable ? (
          <Button type="button" size="sm" variant="outline" onClick={onAddLine}>
            <Plus className="size-4" />
            Thêm dòng
          </Button>
        ) : undefined
      }
      emptyMessage={editable ? 'Chưa có dòng nào. Bấm Thêm dòng để chọn mã hàng.' : 'Phiếu không có dòng nào.'}
      cellClassName={(key, line) => {
        const stock = line.id ? stockByLine.get(line.id) : undefined
        return key === 'qty_after' && stock && stock.shortage > 0 ? 'bg-red-50 dark:bg-red-950' : undefined
      }}
    />
  )
}
