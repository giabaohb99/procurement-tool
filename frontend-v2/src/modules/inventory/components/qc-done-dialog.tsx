import { useRef, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { formatQuantity } from '@/shared/utils/format-money'
import { useCompleteQc } from '../hooks/use-warehouse-sites'
import type { SubStockRow } from '../types/warehouse-site'
import { parseQcQty, validateQcSplit } from '../utils/qc-split'

interface QcDoneDialogProps {
  siteId: number
  subId: number
  /** Dòng đang kiểm; `null` là hộp đóng. */
  row: SubStockRow | null
  onClose: () => void
}

/**
 * Hộp *Kiểm xong* (plan 0.3 mục 4.5): ô **đạt** mặc định bằng hết số đang chờ kiểm, ô **không đạt** mặc định 0. Giao diện chỉ
 * gửi hai số; máy chủ tự lập phiếu chuyển phần đạt sang kho con Dùng được, phần không đạt sang kho con Lỗi.
 */
export function QcDoneDialog({ siteId, subId, row, onClose }: QcDoneDialogProps) {
  return (
    <Dialog open={row !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md">
        {row && <QcDoneBody key={`${row.product_id}-${row.brand_id ?? 0}-${row.lot_code}-${row.owner_type}`} siteId={siteId} subId={subId} row={row} onClose={onClose} />}
      </DialogContent>
    </Dialog>
  )
}

function QcDoneBody({ siteId, subId, row, onClose }: { siteId: number; subId: number; row: SubStockRow; onClose: () => void }) {
  const [passedText, setPassedText] = useState(String(row.qty))
  const [failedText, setFailedText] = useState('0')
  const [error, setError] = useState('')
  const sending = useRef(false)
  const complete = useCompleteQc(siteId)

  const handleSubmit = async () => {
    if (sending.current) return
    const passed = parseQcQty(passedText)
    const failed = parseQcQty(failedText)
    const message = validateQcSplit(passed, failed, row.qty)
    setError(message)
    if (message) return
    sending.current = true
    try {
      await complete.mutateAsync({
        subId,
        payload: {
          product_id: row.product_id,
          brand_id: row.brand_id,
          lot_code: row.lot_code,
          owner_type: row.owner_type,
          passed_qty: passed,
          failed_qty: failed,
        },
      })
      onClose()
    } catch {
      //  Lỗi máy chủ đã hiện bằng thông báo chung; hộp giữ nguyên để sửa số.
    } finally {
      sending.current = false
    }
  }

  return (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.preventDefault()
        void handleSubmit()
      }}
    >
      <DialogHeader>
        <DialogTitle>Kiểm xong: {row.product_code}</DialogTitle>
        <DialogDescription>
          {row.product_name} · đang chờ kiểm {formatQuantity(row.qty)} {row.unit_name}. Phần đạt chuyển sang kho con Dùng được,
          phần không đạt chuyển sang kho con Lỗi.
        </DialogDescription>
      </DialogHeader>
      <div className="grid grid-cols-2 gap-3">
        <div className="space-y-1.5">
          <Label htmlFor="qc-passed">Số đạt</Label>
          <Input id="qc-passed" inputMode="decimal" value={passedText} onChange={(event) => setPassedText(event.target.value)} />
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="qc-failed">Số không đạt</Label>
          <Input id="qc-failed" inputMode="decimal" value={failedText} onChange={(event) => setFailedText(event.target.value)} />
        </div>
      </div>
      {error && (
        <p className="text-sm text-destructive" role="alert">
          {error}
        </p>
      )}
      <DialogFooter>
        <Button type="button" variant="outline" onClick={onClose}>
          Để sau
        </Button>
        <Button type="submit" disabled={complete.isPending}>
          Xác nhận kiểm xong
        </Button>
      </DialogFooter>
    </form>
  )
}
