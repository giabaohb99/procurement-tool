import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_PURPOSE, BOM_PURPOSE_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { useBomMutations } from '../hooks/use-bom-mutations'
import { useBomRefOptions } from '../hooks/use-bom-ref-options'
import { BomOptionSelect } from './bom-option-select'

interface BomCreateDialogProps {
  productId: number
  productLabel: string
  open: boolean
  onOpenChange: (open: boolean) => void
}

/** Hộp *Lập bản mới* của một mã (phase 02 mục 2): nơi làm, mục đích, công ty (chỉ khi Thuế), quy cách thùng, mã bản. Lập xong mở trang bản chế độ sửa. */
export function BomCreateDialog({ productId, productLabel, open, onOpenChange }: BomCreateDialogProps) {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { create } = useBomMutations()
  const options = useBomRefOptions(open)
  const [processorId, setProcessorId] = useState<number | null>(null)
  const [purpose, setPurpose] = useState<number>(BOM_PURPOSE_CODE.INTERNAL)
  const [companyId, setCompanyId] = useState<number | null>(null)
  const [cartonQty, setCartonQty] = useState('')
  const [code, setCode] = useState('')
  const tax = purpose === BOM_PURPOSE_CODE.TAX
  const missingCompany = tax && companyId === null

  const submit = () =>
    once(async () => {
      if (missingCompany) return void toast.error('Bản thuế phải chọn công ty')
      try {
        const bom = await create.mutateAsync({
          product_id: productId,
          code: code.trim() || undefined,
          processor_id: processorId,
          purpose,
          company_id: tax ? companyId : null,
          carton_qty: Number(cartonQty || 0),
        })
        toast.success('Đã lập bản định mức nháp')
        onOpenChange(false)
        void navigate(`${appRoutes.production.bomDetail(bom.id)}?edit=1`)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Lập bản mới</DialogTitle>
          <DialogDescription>{productLabel}</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-1">
            <Label>Làm tại</Label>
            {options.canProcessors ? (
              <SearchSelect ariaLabel="Làm tại" value={processorId ? String(processorId) : ''} options={options.processorOptions} clearable placeholder="Làm trong nhà" onChange={(v) => setProcessorId(v === '' ? null : Number(v))} />
            ) : <span className="text-sm text-muted-foreground">Làm trong nhà (không đủ quyền chọn nơi làm)</span>}
          </div>
          <div className="space-y-1">
            <Label>Mục đích</Label>
            <BomOptionSelect ariaLabel="Mục đích" value={purpose} options={BOM_PURPOSE} className="h-9" onChange={setPurpose} />
          </div>
          {tax && (
            <div className="space-y-1">
              <Label>Công ty</Label>
              {options.canCompanies ? (
                <SearchSelect ariaLabel="Công ty" value={companyId ? String(companyId) : ''} options={options.companyOptions} placeholder="Chọn công ty" onChange={(v) => setCompanyId(v === '' ? null : Number(v))} />
              ) : <span className="text-sm text-muted-foreground">Không đủ quyền chọn công ty</span>}
            </div>
          )}
          <div className="space-y-1">
            <Label htmlFor="bom-create-carton">Quy cách thùng</Label>
            <Input id="bom-create-carton" inputMode="numeric" maxLength={7} value={cartonQty} placeholder="0" onChange={(e) => setCartonQty(e.target.value.replace(/\D/g, ''))} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
          </div>
          <div className="space-y-1">
            <Label htmlFor="bom-create-code">Mã bản (trống = tự sinh)</Label>
            <Input id="bom-create-code" maxLength={64} value={code} onChange={(e) => setCode(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" className="max-md:h-11" onClick={() => onOpenChange(false)}>Hủy</Button>
          <Button type="button" className="max-md:h-11" disabled={create.isPending || missingCompany} onClick={() => void submit()}>Lập bản</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
