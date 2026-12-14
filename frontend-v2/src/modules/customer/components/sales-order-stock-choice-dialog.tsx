import { useState } from 'react'
import { Check } from 'lucide-react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { useStockCheck } from '../hooks/use-sales-orders'
import type { SalesOrderLine } from '../types/sales-order'
import { needsStockChoice, produceAll, takeAllStock } from '../utils/stock-choice'
import { StockChoiceControl } from './stock-choice-control'

interface SalesOrderStockChoiceDialogProps {
  lines: SalesOrderLine[]
  companyId: number
  orderId: number
  /** Đơn đã duyệt: chọn xong là ghi máy chủ ngay, có ô ghi chú gửi Điều phối. Đơn nháp: chỉ áp vào dòng, lưu cùng đơn. */
  persisted: boolean
  /** Lý do Điều phối trả lại phương án trước đó. */
  returnReason?: string
  busy?: boolean
  onSubmit: (lines: SalesOrderLine[], note: string) => void
  onClose: () => void
}

/**
 * Hộp *Chọn dùng tồn kho*: từng mã của đơn đang còn bao nhiêu hàng dùng được, Kinh doanh chọn lấy từ tồn hay sản xuất. Phần không
 * lấy từ tồn sẽ thành đơn sản xuất khi gửi đi.
 */
export function SalesOrderStockChoiceDialog({
  lines: initial,
  companyId,
  orderId,
  persisted,
  returnReason,
  busy,
  onSubmit,
  onClose,
}: SalesOrderStockChoiceDialogProps) {
  const [lines, setLines] = useState(initial)
  const [note, setNote] = useState('')
  const [dirty, setDirty] = useState(false)
  const checks = useStockCheck(lines, companyId, orderId, true)
  const loaded = lines.every((ln, i) => !ln.product_code || checks[i])

  const apply = (next: SalesOrderLine[]) => {
    setLines(next)
    setDirty(true)
  }
  const requestClose = async () => {
    if (dirty && !(await confirm({ title: 'Bỏ lựa chọn?', message: 'Các lựa chọn vừa đổi chưa được lưu.', confirmLabel: 'Bỏ lựa chọn', tone: 'danger' }))) return
    onClose()
  }
  const submit = () => {
    const open = lines.findIndex((ln, i) => needsStockChoice(ln, checks[i]))
    if (open >= 0) {
      toast.error(`Dòng ${open + 1} (${lines[open].product_code}): chọn dùng tồn kho hoặc không dùng`, { position: 'top-center' })
      return
    }
    onSubmit(lines, note.trim())
  }

  return (
    <Dialog open onOpenChange={(open) => !open && void requestClose()}>
      <DialogContent
        className="flex max-h-[92vh] w-[760px] max-w-[96vw] flex-col gap-0 p-0 sm:max-w-[96vw]"
        onEscapeKeyDown={(e) => dirty && e.preventDefault()}
        onInteractOutside={(e) => e.preventDefault()}
      >
        <DialogHeader className="border-b px-5 py-3.5">
          <DialogTitle>Chọn dùng tồn kho</DialogTitle>
          <DialogDescription>Phần lấy từ tồn do Điều phối sản xuất duyệt. Phần còn lại sẽ lập đơn sản xuất.</DialogDescription>
        </DialogHeader>
        <div className="min-w-0 flex-1 space-y-4 overflow-y-auto px-5 py-4">
          {returnReason && (
            <div className="rounded-md border border-warning/50 bg-warning/5 px-3 py-2 text-sm">
              <p className="font-medium">Điều phối trả lại phương án trước</p>
              <p className="whitespace-pre-line text-muted-foreground">{returnReason}</p>
            </div>
          )}
          <div className="flex flex-wrap gap-2">
            <Button type="button" size="sm" variant="outline" disabled={!loaded} onClick={() => apply(takeAllStock(lines, checks))}>
              Dùng hết phần đang có
            </Button>
            <Button type="button" size="sm" variant="outline" disabled={!loaded} onClick={() => apply(produceAll(lines))}>
              Không dùng tồn, sản xuất tất cả
            </Button>
          </div>
          <ul className="divide-y rounded-md border">
            {lines.map((ln, i) =>
              ln.product_code ? (
                <li key={ln.id ?? `new-${i}`} className="space-y-2 p-3">
                  <p className="text-sm font-semibold">
                    {ln.product_code} <span className="font-normal text-muted-foreground">{ln.product_name}</span>
                  </p>
                  <StockChoiceControl
                    line={ln}
                    check={checks[i]}
                    onChange={(value) => apply(lines.map((x, j) => (j === i ? { ...x, ...value } : x)))}
                  />
                </li>
              ) : null,
            )}
          </ul>
          {persisted && (
            <div className="space-y-1.5">
              <Label htmlFor="stock-choice-note">Ghi chú gửi Điều phối</Label>
              <Textarea id="stock-choice-note" rows={2} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
            </div>
          )}
        </div>
        <DialogFooter className="border-t px-5 py-3">
          <Button type="button" variant="outline" onClick={() => void requestClose()}>
            Đóng
          </Button>
          <Button type="button" disabled={busy || !loaded} onClick={submit}>
            <Check />
            {returnReason ? 'Gửi lại' : persisted ? 'Lưu lựa chọn' : 'Áp dụng'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
