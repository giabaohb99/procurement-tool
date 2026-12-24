import { ChevronsUpDown, Loader2, Plus } from 'lucide-react'
import { useId, useRef, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { useCreateStockLot, useLotOptions, type LotOption } from '../hooks/use-stock-lots'
import { LOT_SOURCE } from '../types/stock-lot'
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
  /** Dòng lấy hàng ra (xuất, chuyển, dòng giảm): hộp bày tồn theo hạn kèm số còn; dòng nhập bày lô đã có và cho tạo lô mới. */
  outbound: boolean
  /** Người xem có `stock.read`: thiếu thì hộp chỉ hiện số lô, hạn dùng, không hiện số còn (thiết kế 08 mục 3.3). */
  canSeeStock: boolean
  /**
   * Đối tác (nhà cung cấp) của phiếu. Dòng nhập: lô tạo mới lấy làm nơi làm ra, và gợi ý chỉ bày lô của nhà cung cấp này, vì khóa
   * lô gồm mã, nơi làm ra, số lô (08 mục 3.2). Trống: bày mọi lô của mã, lô tạo mới không ghi nơi làm ra.
   */
  supplierId?: number | null
  /** Số các dòng khác của cùng phiếu đã lấy theo lô (khóa `lot_id`, rỗng là *Không lô*): trừ khỏi số còn (rà Kho N22). */
  takenElsewhere?: ReadonlyMap<string, number>
  value: LotChoice
  onPick: (choice: LotChoice) => void
  ariaLabel: string
  className?: string
}

/**
 * Ô Lô sửa được của dòng phiếu kho (bao-CR-810, thiết kế 08 mục 3.2, 3.3). Bấm mở hộp nhỏ:
 * - Dòng lấy hàng ra: dòng tồn còn hàng ở kho của phiếu, xếp như máy chọn (còn hạn gần trước, lô không hạn, không lô, hết hạn
 *   cuối, chữ đỏ), mỗi mục có hạn dùng, còn bao nhiêu ngày, số còn.
 * - Dòng nhập: lô đã có của mã; gõ số lô mới thì ghi kèm ngày sản xuất, hạn dùng rồi bấm *Tạo lô* (máy tìm hoặc tạo).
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
}: StockLotPickerProps) {
  const ids = useId()
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const [mfgDate, setMfgDate] = useState('')
  const [expDate, setExpDate] = useState('')
  const [createError, setCreateError] = useState('')
  const inFlight = useRef(false)
  const withStock = outbound && canSeeStock
  const { data, isLoading } = useLotOptions(productId, warehouseId, withStock, open)
  const create = useCreateStockLot()

  const needle = keyword.trim().toLowerCase()
  const lots = (data ?? []).filter((option) => outbound || !supplierId || option.supplier_id === supplierId)
  const options = lots.filter((option) => !needle || option.lot_no.toLowerCase().includes(needle))
  const exact = lots.some((option) => option.lot_no.trim().toLowerCase() === needle)
  const canCreate = !outbound && needle.length > 0 && !exact
  const hasNoLotRow = options.some((option) => option.lot_id === null)

  const reset = () => {
    setKeyword('')
    setMfgDate('')
    setExpDate('')
    setCreateError('')
  }
  const choose = (choice: LotChoice) => {
    onPick(choice)
    setOpen(false)
    reset()
  }
  const pickOption = (option: LotOption) =>
    choose({ lot_id: option.lot_id, lot_no: option.lot_id === null ? '' : option.lot_no, lot_source: LOT_SOURCE.USER, exp_date: option.exp_date })

  const createLot = async () => {
    const lotNo = keyword.trim()
    if (inFlight.current || !lotNo) return
    if (lotNo.length > LOT_NO_MAX) {
      setCreateError(`Số lô dài quá ${LOT_NO_MAX} ký tự`)
      return
    }
    inFlight.current = true
    try {
      const lot = await create.mutateAsync({
        product_id: productId,
        supplier_id: supplierId,
        lot_no: lotNo,
        mfg_date: mfgDate || null,
        exp_date: expDate || null,
      })
      choose({ lot_id: lot.id, lot_no: lot.lot_no, lot_source: LOT_SOURCE.USER, exp_date: lot.exp_date })
    } catch (err) {
      setCreateError(extractErrorMessage(err))
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        setOpen(next)
        if (!next) reset()
      }}
    >
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          aria-label={ariaLabel}
          className={cn('h-8 w-full min-w-0 justify-between gap-1 px-2 text-xs font-normal', className)}
        >
          <LotValue value={value} />
          <ChevronsUpDown className="size-3.5 shrink-0 opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-[22rem] p-2">
        <Input
          autoFocus
          value={keyword}
          maxLength={LOT_NO_MAX + 10}
          placeholder={outbound ? 'Tìm số lô' : 'Tìm hoặc gõ số lô mới'}
          aria-label="Số lô"
          className="h-8 text-sm"
          onChange={(event) => {
            setKeyword(event.target.value)
            setCreateError('')
          }}
          onKeyDown={(event) => {
            if (event.key === 'Enter') event.preventDefault()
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
          {!isLoading && options.length === 0 && !canCreate && (
            <li className="px-2 py-2 text-sm text-muted-foreground">
              {outbound ? 'Kho này không còn lô nào của mã.' : 'Mã chưa có lô nào. Gõ số lô để tạo.'}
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
        {canCreate && (
          <div className="mt-2 space-y-2 border-t pt-2">
            <div className="grid grid-cols-2 gap-2">
              <div className="space-y-1">
                <Label htmlFor={`${ids}-mfg`} className="text-xs">
                  Ngày sản xuất
                </Label>
                <DatePicker id={`${ids}-mfg`} size="sm" value={mfgDate} onChange={setMfgDate} clearable yearDropdown />
              </div>
              <div className="space-y-1">
                <Label htmlFor={`${ids}-exp`} className="text-xs">
                  Hạn dùng
                </Label>
                <DatePicker id={`${ids}-exp`} size="sm" value={expDate} onChange={setExpDate} clearable yearDropdown />
              </div>
            </div>
            <p className="text-xs text-muted-foreground">Để trống hạn dùng thì máy tính từ ngày sản xuất và số ngày hạn dùng của mã.</p>
            {createError && <p role="alert" className="text-xs text-destructive">{createError}</p>}
            <Button type="button" size="sm" className="w-full" disabled={create.isPending} onClick={() => void createLot()}>
              {create.isPending ? <Loader2 className="size-4 animate-spin" /> : <Plus className="size-4" />}
              Tạo lô {keyword.trim()}
            </Button>
          </div>
        )}
      </PopoverContent>
    </Popover>
  )
}

/** Chữ của ô Lô: số lô, dài quá thì cắt và rê chuột thấy đủ; không lô ghi mờ. Dùng cả khi chỉ xem. */
export function LotValue({ value }: { value: Pick<LotChoice, 'lot_id' | 'lot_no'> }) {
  if (!value.lot_id) return <span className="truncate text-muted-foreground">{NO_LOT_LABEL}</span>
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
