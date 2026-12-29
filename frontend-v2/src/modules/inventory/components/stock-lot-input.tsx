import { useId, useRef, useState } from 'react'

import { Badge } from '@/shared/ui/badge'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import { useLotMatch } from '../hooks/use-stock-lots'
import type { StockDocLineDraft } from '../types/stock-doc'
import { LOT_SOURCE, type LotMatchItem } from '../types/stock-lot'
import { focusNextField } from '../utils/focus-next-field'
import { cleanLotNo, judgeLot, type LotVerdict } from '../utils/lot-match'
import { LOT_NO_MAX } from '../utils/receipt-lots'
import { ExpiryCell } from './expiry-cell'
import { StockLotPicker } from './stock-lot-picker'

interface StockLotInputProps {
  line: StockDocLineDraft
  productId: number
  warehouseId: number | null
  /** Nhà cung cấp của phiếu: nơi làm ra của lô mới, và là nơi được tự gắn khi trùng số. */
  supplierId: number | null
  update: (patch: Partial<StockDocLineDraft>) => void
  /** Tên ô cho trình đọc màn hình, vd *Lô dòng 1*. */
  ariaLabel: string
  className?: string
}

/** Bỏ mọi thứ gắn với số lô cũ khi số đổi. */
const CLEARED = { lot_id: null, exp_date: null, lot_mfg_date: '', lot_exp_date: '', lot_create_new: false, lot_conflict: null } as const

/**
 * Ô Lô của dòng NHẬP (plan 261229 mục 4): gõ hoặc quét thẳng số lô, Enter là sang ô kế. Chữ gõ nằm ngay trong dòng nháp nên bấm Lưu
 * lúc nào cũng đủ; máy chủ tìm hoặc tạo lô lúc lưu, không tạo lúc đang gõ. Rời ô thì hỏi máy chủ một lần để báo trước: lô đã có, lô
 * mới (hiện ô hai ngày), trùng số ở nơi khác (chọn một), hay gần giống một lô đã có.
 */
export function StockLotInput({ line, productId, warehouseId, supplierId, update, ariaLabel, className }: StockLotInputProps) {
  const ids = useId()
  const cellRef = useRef<HTMLDivElement>(null)
  const typed = line.lot_id ? '' : cleanLotNo(line.lot_no)
  //  Số đã rời ô (hoặc Enter); đang gõ dở thì khác `typed` nên không hỏi và không hiện gì.
  const [checked, setChecked] = useState(typed)
  const settled = Boolean(typed) && checked === typed
  const { data } = useLotMatch(productId, settled ? typed : '', supplierId)
  const conflict = line.lot_conflict && (line.lot_conflict.supplierId ?? null) === supplierId ? line.lot_conflict : null
  const verdict: LotVerdict | null = conflict
    ? { kind: 'ask', lots: conflict.lots, canCreate: conflict.canCreate }
    : settled && data
      ? judgeLot(data, supplierId, Boolean(line.lot_create_new))
      : null

  const attachLot = (lot: LotMatchItem) =>
    update({ ...CLEARED, lot_id: lot.id, lot_no: lot.lot_no, lot_source: LOT_SOURCE.USER, exp_date: lot.exp_date })

  return (
    <div ref={cellRef} className="min-w-0 space-y-1">
      <div className="flex items-center gap-0.5">
        <Input
          value={line.lot_no}
          maxLength={LOT_NO_MAX}
          placeholder="Gõ số lô"
          aria-label={ariaLabel}
          autoComplete="off"
          className={cn('h-8 min-w-0 flex-1 px-2 text-xs', className)}
          onChange={(event) => update({ ...CLEARED, lot_no: event.target.value, lot_source: LOT_SOURCE.USER })}
          onBlur={() => setChecked(typed)}
          onKeyDown={(event) => {
            if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
            event.preventDefault()
            setChecked(typed)
            if (cellRef.current) focusNextField(cellRef.current)
          }}
        />
        <StockLotPicker
          iconOnly
          productId={productId}
          warehouseId={warehouseId}
          outbound={false}
          canSeeStock={false}
          supplierId={supplierId}
          value={line}
          onPick={(choice) => update({ ...CLEARED, ...choice })}
          ariaLabel={`Chọn lô đã có, ${ariaLabel}`}
        />
      </div>

      {verdict?.kind === 'attach' && (
        <p className="flex flex-wrap items-center gap-x-1.5 text-[11px] text-muted-foreground">
          Lô đã có
          {verdict.lot.exp_date && <ExpiryCell exp={verdict.lot.exp_date} />}
        </p>
      )}

      {verdict?.kind === 'ask' && (
        <div role="status" className="space-y-1 text-[11px] text-amber-700 dark:text-amber-400">
          <p>{verdict.canCreate ? 'Số lô này đã có ở nơi khác. Chọn một:' : 'Số lô này có ở nhiều nơi làm ra. Chọn một:'}</p>
          {verdict.lots.map((lot) => (
            <LotSuggestion key={lot.id} onClick={() => attachLot(lot)}>
              {`Dùng lô ${lot.supplier ? `của ${lot.supplier.name}` : 'chưa ghi nơi làm ra'}`}
            </LotSuggestion>
          ))}
          {verdict.canCreate && (
            <LotSuggestion onClick={() => update({ lot_create_new: true, lot_conflict: null })}>Tạo lô mới cho nơi này</LotSuggestion>
          )}
        </div>
      )}

      {verdict?.kind === 'new' && (
        <div className="space-y-1 text-[11px]">
          <Badge variant="secondary" className="px-1 py-0 text-[10px] font-normal">
            Lô mới
          </Badge>
          {verdict.similar.map((lot) => (
            <p key={lot.id} role="status" className="text-amber-700 dark:text-amber-400">
              Có phải lô {lot.lot_no} không?{' '}
              <LotSuggestion onClick={() => attachLot(lot)}>{`Dùng ${lot.lot_no}`}</LotSuggestion>
            </p>
          ))}
          <label htmlFor={`${ids}-mfg`} className="block text-muted-foreground">
            Ngày sản xuất
          </label>
          <DatePicker
            id={`${ids}-mfg`}
            size="sm"
            value={line.lot_mfg_date ?? ''}
            onChange={(lot_mfg_date) => update({ lot_mfg_date })}
            yearDropdown
          />
          <label
            htmlFor={`${ids}-exp`}
            className="block text-muted-foreground"
            title="Để trống thì máy tính từ ngày sản xuất và số ngày hạn dùng của mã"
          >
            Hạn dùng
          </label>
          <DatePicker
            id={`${ids}-exp`}
            size="sm"
            value={line.lot_exp_date ?? ''}
            onChange={(lot_exp_date) => update({ lot_exp_date })}
            yearDropdown
          />
        </div>
      )}
    </div>
  )
}

function LotSuggestion({ children, onClick }: { children: string; onClick: () => void }) {
  return (
    <button type="button" className="block text-left font-medium text-primary underline-offset-2 hover:underline" onClick={onClick}>
      {children}
    </button>
  )
}
