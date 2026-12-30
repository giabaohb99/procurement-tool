import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_PURPOSE, BOM_PURPOSE_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { useBomLabelCheck } from '../hooks/use-bom-label-check'
import { useBomMutations } from '../hooks/use-bom-mutations'
import { useBomRefOptions } from '../hooks/use-bom-ref-options'
import { useProductBoms } from '../hooks/use-boms'
import type { Product } from '../types/product'
import { resolveLabelReference } from '../utils/bom-label-notes'
import { BomComponentPicker } from './bom-component-picker'
import { BomLabelNote } from './bom-label-note'
import { BomOptionSelect } from './bom-option-select'
import { PackQtyInput } from './pack-qty-input'

interface BomCreateDialogProps {
  /** Bỏ trống khi lập từ màn Định mức: hộp có thêm ô chọn sản phẩm. */
  productId?: number
  productLabel?: string
  /** Đơn vị thành phẩm của mã, để ô quy cách ghi rõ *Chai / thùng*. */
  unitName?: string
  /** Bản mới nhất của mã đã khai quy cách thùng: hiện làm số tham chiếu, bấm là điền. */
  cartonReference?: { code: string; qty: number }
  open: boolean
  onOpenChange: (open: boolean) => void
}

/** Hộp *Lập bản mới* (phase 02 mục 2), của một mã hoặc chọn mã ngay trong hộp: nơi làm, mục đích, công ty (chỉ khi Thuế), quy cách thùng, mã bản. Lập xong mở trang bản chế độ sửa. */
export function BomCreateDialog({ productId: fixedProductId, productLabel, unitName: fixedUnitName, cartonReference: fixedReference, open, onOpenChange }: BomCreateDialogProps) {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { can } = usePermission()
  const { create } = useBomMutations()
  const options = useBomRefOptions(open)
  const [picked, setPicked] = useState<Product | null>(null)
  const [processorId, setProcessorId] = useState<number | null>(null)
  const [purpose, setPurpose] = useState<number>(BOM_PURPOSE_CODE.INTERNAL)
  const [companyId, setCompanyId] = useState<number | null>(null)
  const [cartonQty, setCartonQty] = useState(0)
  const [validFrom, setValidFrom] = useState('')
  const [validTo, setValidTo] = useState('')
  const [code, setCode] = useState('')
  const productId = fixedProductId ?? picked?.id
  const unitName = fixedUnitName ?? picked?.unit
  const { data: pickedBoms } = useProductBoms(picked?.id ?? 0, { enabled: open && picked !== null })
  const pickedSource = picked ? pickedBoms?.items.find((b) => Number(b.carton_qty) > 0 && (!unitName || b.base_unit_name === unitName)) : undefined
  const cartonReference = fixedReference ?? (pickedSource && { code: pickedSource.code, qty: Number(pickedSource.carton_qty) })
  const { data: labelCheck } = useBomLabelCheck(productId ?? 0, open && can('bom', 'read'))
  const label = labelCheck && resolveLabelReference(labelCheck)
  const tax = purpose === BOM_PURPOSE_CODE.TAX
  const unit = unitName || 'đơn vị thành phẩm'
  const missingCompany = tax && companyId === null

  const submit = () =>
    once(async () => {
      if (!productId) return void toast.error('Chọn sản phẩm trước')
      if (missingCompany) return void toast.error('Bản thuế phải chọn công ty')
      if (validFrom && validTo && validTo < validFrom) return void toast.error('Hiệu lực đến không được trước Hiệu lực từ')
      try {
        const bom = await create.mutateAsync({
          product_id: productId,
          code: code.trim() || undefined,
          processor_id: processorId,
          purpose,
          company_id: tax ? companyId : null,
          carton_qty: cartonQty,
          ...(validFrom && { valid_from: validFrom }),
          ...(validTo && { valid_to: validTo }),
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
          <DialogDescription>{productLabel ?? 'Chọn sản phẩm cần lập định mức'}</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          {fixedProductId === undefined && (
            <div className="space-y-1 sm:col-span-2">
              <Label>Sản phẩm<RequiredMark /></Label>
              <BomComponentPicker ariaLabel="Sản phẩm" value={picked?.id ?? null} currentLabel={picked ? `${picked.code} · ${picked.name}` : ''} onPick={setPicked} />
            </div>
          )}
          {label && (
            <BomLabelNote className="rounded-md bg-warning/15 px-2 py-1.5 text-sm sm:col-span-2" text={`Mã này đã có định mức. Dòng Nhãn của bản mới phải cùng tên với bản ${label.code}: ${label.names.join('; ')}`} />
          )}
          <div className="space-y-1">
            <Label>Làm tại</Label>
            {options.canProcessors ? (
              <SearchSelect ariaLabel="Làm tại" value={processorId ? String(processorId) : ''} options={options.processorOptions} clearable placeholder="Làm trong nhà" onChange={(v) => setProcessorId(v === '' ? null : Number(v))} />
            ) : <span className="text-sm text-muted-foreground">Làm trong nhà (không đủ quyền chọn nơi làm)</span>}
          </div>
          <div className="space-y-1">
            <Label>Mục đích</Label>
            <BomOptionSelect ariaLabel="Mục đích" value={purpose} options={BOM_PURPOSE} className="h-9 data-[size=default]:h-9" onChange={setPurpose} />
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
            <PackQtyInput id="bom-create-carton" label="Quy cách thùng" pack="thùng" unitName={unitName} value={cartonQty} placeholder="VD: 40" onChange={setCartonQty} />
            <p className="text-xs text-muted-foreground">
              {cartonQty > 0 ? `1 thùng xếp ${cartonQty.toLocaleString('vi-VN')} ${unit}.` : `1 thùng xếp mấy ${unit}? Chưa biết thì để trống.`}
            </p>
            {cartonReference && cartonReference.qty !== cartonQty && (
              <button type="button" className="text-left text-xs break-words text-primary hover:underline" onClick={() => setCartonQty(cartonReference.qty)}>
                Dùng {cartonReference.qty.toLocaleString('vi-VN')} như bản {cartonReference.code}
              </button>
            )}
          </div>
          <div className="space-y-1">
            <Label>Hiệu lực từ</Label>
            <DatePicker value={validFrom} onChange={setValidFrom} />
          </div>
          <div className="space-y-1">
            <Label>Hiệu lực đến</Label>
            <DatePicker value={validTo} onChange={setValidTo} />
          </div>
          <p className="text-xs text-muted-foreground sm:col-span-2">
            Bản mặc định hết hạn thì máy tự chuyển mặc định sang bản kế tiếp còn hạn. Để trống là không giới hạn.
          </p>
          <div className="space-y-1">
            <Label htmlFor="bom-create-code">Mã bản</Label>
            <Input id="bom-create-code" maxLength={64} value={code} placeholder="Để trống thì tự sinh" onChange={(e) => setCode(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" className="max-md:h-11" onClick={() => onOpenChange(false)}>Hủy</Button>
          <Button type="button" className="max-md:h-11" disabled={create.isPending || missingCompany || !productId} onClick={() => void submit()}>Lập bản</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
