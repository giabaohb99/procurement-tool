import { Barcode } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { SerialInputDialog } from './serial-input-dialog'
import type { SerialStockKey } from './serial-stock-picker'
import { SerialSummary } from './serial-summary'

/**
 * P1 hợp đồng seri (bản sửa 22/12/2026): dòng lấy hàng ra chưa chọn lô mà có seri thì phần có seri lấy lô của seri; phần còn lại,
 * kể cả seri chưa có trong sổ, máy chia lô theo hạn như dòng không ghi seri. Câu này hiện dưới nút và trong hộp nhập seri.
 */
export const SERIAL_LOT_NOTE = 'Seri đã có lô thì lấy lô của seri; phần còn lại máy chia lô theo hạn dùng.'

/**
 * T1 bản rà ô seri (A1 chốt 22/12/2026): chuyển hai bước (phiếu gửi, phiếu nhận) chưa ghi seri ở bản cơ bản (plan seri 0.5 mục
 * 4): nhận chuyến không mang seri nên seri gõ ở phiếu gửi nằm mãi ở Đang vận chuyển.
 */
export const TWO_STEP_SERIAL_NOTE = 'Chuyển hai bước chưa ghi seri'

/** Ô seri ở dòng phiếu nhập về kho chưa dùng sổ kho: máy chủ bỏ seri (N4), nên không cho gõ. */
export const SERIAL_OFF_LEDGER_NOTE = 'Kho chưa dùng sổ kho, không ghi seri'

interface StockDocSerialCellProps {
  serials: readonly string[]
  productId: number | null
  productCode: string
  /** Nhãn dòng cho trình đọc màn hình và tiêu đề hộp, vd `dòng 3`. */
  rowLabel: string
  /** Dòng lấy hàng ra (xuất, chuyển, dòng giảm): hộp không ghi *đang ở …* (P3), dòng chưa có lô thì nhắc P1. */
  outbound: boolean
  /** Dòng chưa chọn lô: cùng với `outbound` thì nhắc máy sẽ lấy lô theo seri. */
  noLot: boolean
  /** Khóa dòng tồn để chọn seri đang trong kho; trống (dòng nhập, thiếu `stock.read`, chưa chọn kho) thì hộp chỉ cho gõ. */
  stock?: SerialStockKey | null
  /** Trong hộp chi tiết dòng: bày cả danh sách seri dưới nút. */
  inDialog?: boolean
  onSave: (serials: string[]) => void
}

/**
 * Ô *Số seri* của một dòng phiếu kho đang sửa (bao-CR-810, thiết kế 08 mục 3.6): nút mở hộp nhập seri (dán, quét, dải số), nút
 * ghi số seri đã có. Seri chỉ nhắc, không chặn, không bắt khớp số lượng.
 */
export function StockDocSerialCell({
  serials,
  productId,
  productCode,
  rowLabel,
  outbound,
  noLot,
  stock = null,
  inDialog = false,
  onSave,
}: StockDocSerialCellProps) {
  const [open, setOpen] = useState(false)
  const count = serials.length
  return (
    <div className={cn('min-w-0 space-y-1', inDialog ? 'text-sm' : 'text-xs')}>
      <Button
        type="button"
        variant="outline"
        size="sm"
        className="h-8"
        aria-label={`Số seri ${rowLabel}`}
        onClick={() => setOpen(true)}
      >
        <Barcode className="size-4" />
        {count ? `${count} seri` : 'Seri'}
      </Button>
      {inDialog && <SerialSummary serials={serials} />}
      {outbound && noLot && count > 0 && <p className="text-muted-foreground">{SERIAL_LOT_NOTE}</p>}
      {open && (
        <SerialInputDialog
          open
          onOpenChange={setOpen}
          title={`Số seri của ${productCode || 'dòng'} (${rowLabel})`}
          productId={productId}
          value={serials}
          showLocation={!outbound}
          stock={stock}
          note={outbound && noLot ? SERIAL_LOT_NOTE : undefined}
          onSave={onSave}
        />
      )}
    </div>
  )
}

/** Seri của dòng khi chỉ xem: bảng ghi số seri, hộp chi tiết dòng bày danh sách. */
export function StockDocSerialValue({ serials, inDialog = false }: { serials: readonly string[]; inDialog?: boolean }) {
  if (inDialog) return <SerialSummary serials={serials} />
  return (
    <span className="tabular-nums" title={serials.slice(0, 20).join(', ') + (serials.length > 20 ? ' …' : '')}>
      {serials.length} seri
    </span>
  )
}
