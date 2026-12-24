import { ScanLine } from 'lucide-react'
import { useState } from 'react'
import { useController, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { ScanCodeDialog } from '@/shared/scan/scan-code-dialog'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { normalizeBarcode, PRODUCT_BARCODE_MAX_LENGTH } from '../utils/product-barcode'

/** Ô *Mã vạch* (duoc-CR-889): mã in sẵn trên hàng của nhà sản xuất. Gõ, quét bằng máy quét, hoặc bấm nút để dùng camera. */
export function ProductBarcodeField({ control, name, disabled }: { control: Control<CrudRecord>; name: string; disabled: boolean }) {
  const [isScanning, setScanning] = useState(false)
  const { field, fieldState } = useController({
    control, name, rules: { maxLength: { value: PRODUCT_BARCODE_MAX_LENGTH, message: `Mã vạch tối đa ${PRODUCT_BARCODE_MAX_LENGTH} ký tự` } },
  })
  const value = String(field.value ?? '')

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-5 items-center"><Label htmlFor={name}>Mã vạch</Label></div>
      {disabled ? <ReadOnlyValue>{value || '—'}</ReadOnlyValue> : (
        <div className="relative">
          <Input id={name} ref={(element) => field.ref(element)} name={name} value={value} className="pr-10" autoComplete="off" placeholder="Mã in sẵn trên hàng, nếu có"
            aria-invalid={Boolean(fieldState.error)} onBlur={field.onBlur} onChange={(event) => field.onChange(normalizeBarcode(event.target.value))}
            //  Máy quét tự nhấn Enter sau mỗi mã: chặn lại, không thì biểu mẫu bị lưu khi chưa khai xong.
            onKeyDown={(event) => event.key === 'Enter' && event.preventDefault()} />
          <Button type="button" variant="ghost" size="icon-sm" className="absolute top-1/2 right-1 -translate-y-1/2" aria-label="Quét mã vạch" title="Quét mã vạch" onClick={() => setScanning(true)}>
            <ScanLine aria-hidden />
          </Button>
        </div>
      )}
      {fieldState.error && <p className="text-xs text-destructive" role="alert">{fieldState.error.message}</p>}
      {isScanning && (
        <ScanCodeDialog title="Quét mã vạch" description="Quét mã in sẵn trên hàng để điền vào ô Mã vạch." submitLabel="Dùng mã này" onClose={() => setScanning(false)}
          onScan={(scanned) => {
            field.onChange(normalizeBarcode(scanned))
            setScanning(false)
          }} />
      )}
    </div>
  )
}
