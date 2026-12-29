import { ChevronsUpDown, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { useLotOptions, type LotOption } from '../hooks/use-stock-lots'
import { LOT_SOURCE } from '../types/stock-lot'
import { focusNextField } from '../utils/focus-next-field'
import { sameLotNo } from '../utils/lot-match'
import { LOT_NO_MAX } from '../utils/receipt-lots'
import { ExpiryCell } from './expiry-cell'

/** Lô đang chọn của dòng phiếu, và cũng là thứ hộp trả về khi chọn. */
export interface LotChoice {
  lot_id: number | null
  lot_no: string
  lot_source: number
  exp_date: string | null
}

/** Nhãn ngắn dưới số lô khi máy chọn (thiết kế 08 mục 3.3). */
export const AUTO_LOT_LABEL = 'máy chọn'
/** Câu dưới bảng dòng khi có dòng máy chọn lô. */
export const AUTO_LOT_NOTE = 'Máy lấy lô có hạn dùng gần nhất trước; bấm ô Lô để đổi.'
const NO_LOT_LABEL = 'Không lô'

interface StockLotPickerProps {
  productId: number
  /** Kho của phiếu (bên giao): hộp đọc tồn ở kho này, gồm kho con. */
  warehouseId: number | null
  /** Dòng lấy hàng ra (xuất, chuyển, dòng giảm): hộp bày tồn theo hạn kèm số còn; dòng nhập bày lô đã có. */
  outbound: boolean
  /** Người xem có `stock.read`: thiếu thì hộp chỉ hiện số lô, hạn dùng, không hiện số còn (thiết kế 08 mục 3.3). */
  canSeeStock: boolean
  /**
   * Đối tác (nhà cung cấp) của phiếu. Dòng nhập chỉ bày lô của nhà cung cấp này, vì khóa lô gồm mã, nơi làm ra, số lô (08 mục
   * 3.2). Trống: bày mọi lô của mã.
   */
  supplierId?: number | null
  /** Số các dòng khác của cùng phiếu đã lấy theo lô (khóa `lot_id`, rỗng là *Không lô*): trừ khỏi số còn (rà Kho N22). */
  takenElsewhere?: ReadonlyMap<string, number>
  value: LotChoice
  onPick: (choice: LotChoice) => void
  ariaLabel: string
  className?: string
  /** Chỉ hiện nút mũi tên (đứng cạnh ô gõ số lô của dòng nhập). */
  iconOnly?: boolean
}

/**
 * Ô Lô sửa được của dòng phiếu kho (bao-CR-810, thiết kế 08 mục 3.2, 3.3). Bấm mở hộp nhỏ:
 * - Dòng lấy hàng ra: dòng tồn còn hàng ở kho của phiếu, xếp như máy chọn (còn hạn gần trước, lô không hạn, không lô, hết hạn
 *   cuối, chữ đỏ), mỗi mục có hạn dùng, còn bao nhiêu ngày, số còn.
 * - Dòng nhập (`iconOnly`, nằm trong `StockLotInput`): lô đã có của mã, để chọn khi không nhớ số.
 * Gõ hoặc quét đúng số lô rồi Enter là chọn và sang ô kế.
 * Chọn lô, hay chọn *Không lô*, là người chọn: máy không chọn lại dòng đó nữa.
 */
export function StockLotPicker({
  productId,
  warehouseId,
  outbound,
  canSeeStock,
  supplierId = null,
  takenElsewhere,
  value,
  onPick,
  ariaLabel,
  className,
  iconOnly = false,
}: StockLotPickerProps) {
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const triggerRef = useRef<HTMLButtonElement>(null)
  const pickedByEnter = useRef(false)
  const withStock = outbound && canSeeStock
  const { data, isLoading } = useLotOptions(productId, warehouseId, withStock, open)

  const needle = keyword.trim().toLowerCase()
  const lots = (data ?? []).filter((option) => outbound || !supplierId || option.supplier_id === supplierId)
  const options = lots.filter((option) => !needle || option.lot_no.toLowerCase().includes(needle))
  const emptyText = needle
    ? `${outbound ? 'Kho này' : 'Mã này'} không có lô ${keyword.trim()}.`
    : outbound
      ? 'Kho này không còn lô nào của mã.'
      : supplierId
        ? 'Nhà cung cấp này chưa có lô nào của mã.'
        : 'Mã chưa có lô nào.'
  const hasNoLotRow = options.some((option) => option.lot_id === null)

  const choose = (choice: LotChoice) => {
    onPick(choice)
    setOpen(false)
    setKeyword('')
  }
  const pickOption = (option: LotOption) =>
    choose({ lot_id: option.lot_id, lot_no: option.lot_id === null ? '' : option.lot_no, lot_source: LOT_SOURCE.USER, exp_date: option.exp_date })

  /** Enter: đúng số lô thì chọn luôn (máy quét gửi Enter sau số); không đúng lô nào thì giữ hộp để đọc câu báo. */
  const pickTyped = () => {
    const found = options.find((option) => option.lot_id !== null && sameLotNo(option.lot_no, keyword))
    if (!found) return
    pickedByEnter.current = true
    pickOption(found)
  }

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        setOpen(next)
        if (!next) setKeyword('')
      }}
    >
      <PopoverTrigger asChild>
        <Button
          ref={triggerRef}
          type="button"
          variant={iconOnly ? 'ghost' : 'outline'}
          aria-label={ariaLabel}
          title={iconOnly ? 'Chọn lô đã có' : undefined}
          className={cn(
            'h-8 text-xs font-normal',
            iconOnly ? 'w-7 shrink-0 px-0' : 'w-full min-w-0 justify-between gap-1 px-2',
            className,
          )}
        >
          {!iconOnly && <LotValue value={value} />}
          <ChevronsUpDown className="size-3.5 shrink-0 opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent
        align="start"
        className="w-[22rem] p-2"
        onCloseAutoFocus={(event) => {
          //  Chọn bằng Enter (gõ hoặc quét) thì sang ô kế; bấm chuột thì con trỏ về lại ô Lô như thường.
          if (!pickedByEnter.current || !triggerRef.current) return
          pickedByEnter.current = false
          event.preventDefault()
          focusNextField(triggerRef.current)
        }}
      >
        <Input
          autoFocus
          value={keyword}
          maxLength={LOT_NO_MAX + 10}
          placeholder="Tìm số lô"
          aria-label="Số lô"
          className="h-8 text-sm"
          onChange={(event) => setKeyword(event.target.value)}
          onKeyDown={(event) => {
            if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
            event.preventDefault()
            pickTyped()
          }}
        />
        {withStock && (
          <p className="mt-1 text-xs text-muted-foreground">Xếp như máy chọn: hạn dùng gần nhất trước, lô đã hết hạn cuối.</p>
        )}
        <ul role="listbox" aria-label="Lô của mã" className="mt-2 max-h-64 overflow-y-auto">
          {isLoading && (
            <li className="flex justify-center py-3 text-muted-foreground">
              <Loader2 className="size-4 animate-spin" />
            </li>
          )}
          {!isLoading && options.length === 0 && (
            <li role="status" className={cn('px-2 py-2 text-sm', needle ? 'text-destructive' : 'text-muted-foreground')}>
              {emptyText}
            </li>
          )}
          {options.map((option) => (
            <li key={option.lot_id ?? 'none'}>
              <button
                type="button"
                role="option"
                aria-selected={option.lot_id === value.lot_id}
                className={cn(
                  'grid w-full grid-cols-[minmax(0,1fr)_auto] items-baseline gap-x-2 rounded px-2 py-1.5 text-left text-sm hover:bg-accent',
                  option.lot_id === value.lot_id && 'bg-accent/60',
                )}
                onClick={() => pickOption(option)}
              >
                <span className="truncate font-medium">{option.lot_id === null ? NO_LOT_LABEL : option.lot_no}</span>
                {option.qty !== null ? (
                  <LeftQty qty={option.qty} taken={takenElsewhere?.get(String(option.lot_id ?? '')) ?? 0} />
                ) : (
                  <span />
                )}
                <span className="col-span-2 text-xs text-muted-foreground">
                  {option.lot_id === null ? 'Hàng chưa ghi lô' : option.exp_date ? <ExpiryCell exp={option.exp_date} alwaysDays /> : 'Chưa ghi hạn dùng'}
                </span>
              </button>
            </li>
          ))}
        </ul>
        {!hasNoLotRow && (
          <Button
            type="button"
            variant="ghost"
            size="sm"
            className="mt-1 w-full justify-start text-sm"
            onClick={() => choose({ lot_id: null, lot_no: '', lot_source: LOT_SOURCE.USER, exp_date: null })}
          >
            {NO_LOT_LABEL}
          </Button>
        )}
      </PopoverContent>
    </Popover>
  )
}

/** Chữ của ô Lô: số lô, dài quá thì cắt và rê chuột thấy đủ; không lô ghi mờ. Dùng cả khi chỉ xem. */
export function LotValue({ value }: { value: Pick<LotChoice, 'lot_id' | 'lot_no'> }) {
  //  Số lô gõ thẳng, chưa lưu phiếu nên chưa có id: vẫn hiện số.
  if (!value.lot_id && !value.lot_no) return <span className="truncate text-muted-foreground">{NO_LOT_LABEL}</span>
  return (
    <span className="block min-w-0 truncate" title={value.lot_no}>
      {value.lot_no}
    </span>
  )
}

/** Dòng nhỏ dưới số lô: nhãn *máy chọn* và hạn dùng. Nhãn không đứng cạnh số lô, để số lô có đủ chỗ (A1 soát dev 22/12/2026). */
export function LotNote({ value, className }: { value: Pick<LotChoice, 'lot_id' | 'lot_source' | 'exp_date'>; className?: string }) {
  const auto = value.lot_source === LOT_SOURCE.AUTO
  if (!value.lot_id || (!auto && !value.exp_date)) return null
  return (
    <span className={cn('flex flex-wrap items-center gap-x-1.5', className)}>
      {auto && (
        <Badge variant="secondary" className="shrink-0 px-1 py-0 text-[10px] font-normal">
          {AUTO_LOT_LABEL}
        </Badge>
      )}
      {value.exp_date && <ExpiryCell exp={value.exp_date} />}
    </span>
  )
}

/** *Còn* của một lô sau khi trừ số các dòng khác của phiếu đã lấy; âm thì chữ đỏ (dòng khác đã lấy quá số còn). */
function LeftQty({ qty, taken }: { qty: number; taken: number }) {
  const left = qty - taken
  return (
    <span
      className={cn('text-xs tabular-nums text-muted-foreground', left < 0 && 'text-destructive')}
      title={taken ? `Tồn ${formatQuantity(qty)}, các dòng khác của phiếu đã lấy ${formatQuantity(taken)}` : undefined}
    >
      Còn {formatQuantity(left)}
    </span>
  )
}
