import { Controller, type Control } from 'react-hook-form'

import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { Label } from '@/shared/ui/label'
import type { ProductSupplierCodeFormValues } from '../schemas/product-supplier-code-schema'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { factorSentence } from '../utils/decimal-format'

interface Props {
  control: Control<ProductSupplierCodeFormValues>
  pair: ProductSupplierCode | null
  /** Cặp đã ngưng: chỉ xem. */
  stopped: boolean
  unitOptions: { value: string; label: string }[]
  stockUnitName: string
  /** Câu quy đổi đang gõ (vd "1 Bao = 25 Cái"), `null` khi chưa đủ dữ liệu. */
  sentence: string | null
  recompute: boolean
  error?: string
}

/**
 * Khối *Quy đổi đơn vị* của hộp thêm / sửa cặp mã (duoc-CR-817): viết thẳng thành một câu "1 [đơn vị bên họ] = [số] [đơn vị
 * tồn của mình]" để người nhập hiểu ngay hệ số là gì (bản đầu tách hai ô rời "Đơn vị bên họ" / "Hệ số quy đổi" bị chê khó hiểu).
 */
export function SupplierCodeConversionField({ control, pair, stopped, unitOptions, stockUnitName, sentence, recompute, error }: Props) {
  return (
    <div className="space-y-1.5">
      <Label>Quy đổi đơn vị</Label>
      <p className="text-xs text-muted-foreground">
        Nhà cung cấp bán theo đơn vị nào, thì một đơn vị đó bằng bao nhiêu {stockUnitName || 'đơn vị tồn của mình'}. Ví dụ họ bán theo Bao,
        mình tính theo Cái, một Bao có 25 Cái: chọn Bao, nhập 25.
      </p>
      {stopped ? (
        <ReadOnlyValue>{factorSentence(pair?.supplier_unit_name, pair?.conversion_factor, pair?.stock_unit_name)}</ReadOnlyValue>
      ) : (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-medium">1</span>
          <div className="min-w-40 flex-1">
            <Controller control={control} name="supplier_unit_id" render={({ field }) => (
              <SearchSelect clearable value={field.value ? String(field.value) : ''} onChange={(v) => field.onChange(v ? Number(v) : null)} options={unitOptions} placeholder="Đơn vị bên họ" searchPlaceholder="Tìm đơn vị" />
            )} />
          </div>
          <span className="text-sm font-medium">=</span>
          <div className="w-28">
            <Controller control={control} name="conversion_factor" render={({ field }) => (
              <NumberInput value={field.value ?? 0} onChange={(n) => field.onChange(n || null)} maxDecimals={6} placeholder={pair ? 'Giữ nguyên' : 'Tự tính'} />
            )} />
          </div>
          <span className="text-sm font-medium">{stockUnitName || 'đơn vị tồn'}</span>
        </div>
      )}
      {error && <p className="text-xs text-destructive">{error}</p>}
      <p className="text-xs text-muted-foreground">
        {sentence ?? (pair ? 'Để trống thì giữ nguyên số hiện có (đổi đơn vị thì tự tính lại).' : 'Để trống thì hệ thống tự tính khi hai đơn vị cùng loại (ví dụ kg và g), không thì lấy bằng 1.')}
      </p>
      {recompute && <p className="text-xs text-warning">Hệ số sẽ được tính lại theo đơn vị mới.</p>}
    </div>
  )
}
