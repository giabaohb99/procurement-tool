import { Printer } from 'lucide-react'
import { useState, type FormEvent } from 'react'

import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import type { BomPrintLevels } from '../types/bom-print'
import { buildPrintUrl, DEFAULT_PRINT_OPTIONS, MAX_PRINT_TITLE, parsePrintQty } from '../utils/bom-print-options'

interface BomPrintDialogProps {
  bomId: number
  bomCode: string
  baseUnit: string
  open: boolean
  onOpenChange: (open: boolean) => void
}

/**
 * Hộp chọn trước khi in một bản định mức (duoc-CR-824, B04): tiêu đề, một tầng hay mọi tầng (kèm số lượng cần làm), có in cột hao hụt không.
 * Bấm *Mở bản in* mở trang in ở tab mới (ngoài khung); chính trang in mới gọi máy chủ, nên mở hộp này không ghi gì. Phiếu không có cột giá.
 */
export function BomPrintDialog({ bomId, bomCode, baseUnit, open, onOpenChange }: BomPrintDialogProps) {
  const [levels, setLevels] = useState<BomPrintLevels>(DEFAULT_PRINT_OPTIONS.levels)
  const [qtyText, setQtyText] = useState('1')
  const [title, setTitle] = useState(DEFAULT_PRINT_OPTIONS.title)
  const [showLoss, setShowLoss] = useState(true)
  const qty = parsePrintQty(qtyText)
  const blocked = levels === 'all' && qty.error !== undefined

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (blocked) return
    const url = buildPrintUrl(bomId, { levels, qty: qty.value ?? '1', title: title.trim() || DEFAULT_PRINT_OPTIONS.title, showLoss })
    window.open(url, '_blank', 'noopener')
    onOpenChange(false)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <form onSubmit={submit} className="space-y-4">
          <DialogHeader>
            <DialogTitle>In bản {bomCode}</DialogTitle>
            <DialogDescription>Chọn nội dung phiếu rồi mở bản in ở tab mới. Phiếu không có giá.</DialogDescription>
          </DialogHeader>
          <div className="space-y-1.5">
            <Label htmlFor="bom-print-title">Tiêu đề phiếu</Label>
            <Input id="bom-print-title" value={title} maxLength={MAX_PRINT_TITLE} onChange={(e) => setTitle(e.target.value)} />
          </div>
          <RadioGroup value={levels} onValueChange={(v) => setLevels(v === 'all' ? 'all' : '1')} aria-label="Phạm vi phiếu" className="grid gap-2">
            <Label className="flex items-start gap-2 rounded-md border px-3 py-2 font-normal">
              <RadioGroupItem value="1" className="mt-0.5" />
              <span><span className="block text-sm font-medium">Một tầng</span><span className="block text-xs text-foreground/70">Chỉ các dòng của bản này.</span></span>
            </Label>
            <Label className="flex items-start gap-2 rounded-md border px-3 py-2 font-normal">
              <RadioGroupItem value="all" className="mt-0.5" />
              <span><span className="block text-sm font-medium">Mọi tầng</span><span className="block text-xs text-foreground/70">Mở cả bán thành phẩm bên trong, tính theo số lượng cần làm.</span></span>
            </Label>
          </RadioGroup>
          {levels === 'all' ? (
            <div className="space-y-1.5">
              <Label htmlFor="bom-print-qty">Số lượng cần làm{baseUnit ? ` (${baseUnit})` : ''}</Label>
              <Input id="bom-print-qty" inputMode="decimal" value={qtyText} onChange={(e) => setQtyText(e.target.value)} aria-invalid={blocked} />
              {blocked && <p className="text-xs text-destructive" role="alert">{qty.error}</p>}
            </div>
          ) : (
            <Label className="flex items-center gap-2 font-normal">
              <Checkbox checked={showLoss} onCheckedChange={(v) => setShowLoss(v === true)} /> In cột hao hụt
            </Label>
          )}
          <DialogFooter>
            <Button type="button" variant="outline" className="max-md:h-11" onClick={() => onOpenChange(false)}>Hủy</Button>
            <Button type="submit" className="max-md:h-11" disabled={blocked}><Printer className="size-4" /> Mở bản in</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
