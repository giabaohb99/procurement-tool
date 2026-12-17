import { AlertTriangle, ArrowRightLeft, Info } from 'lucide-react'
import { Controller, type Control } from 'react-hook-form'

import { NumberInput } from '@/shared/ui/number-input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { Label } from '@/shared/ui/label'
import type { ProductSupplierCodeFormValues } from '../schemas/product-supplier-code-schema'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { SupplierCodeFactorText } from './supplier-code-factor-text'

interface Props {
  control: Control<ProductSupplierCodeFormValues>
  pair: ProductSupplierCode | null
  /** Cặp đã ngưng: chỉ xem. */
  stopped: boolean
  unitOptions: { value: string; label: string }[]
  stockUnitName: string
  /** Câu quy đổi đang gõ (vd "1 Bao = 25 Cái"), `null` khi chưa đủ dữ liệu. */
  sentence: string | null
  /** Ví dụ kiểm nhanh (vd "Mua 10 Bao → nhập kho 250 Cái"), `null` khi chưa đủ dữ liệu thì ẩn. */
  example: string | null
  recompute: boolean
  error?: string
}

const BLOCK_LABEL = 'text-xs font-medium text-muted-foreground'

/**
 * Khối *Quy đổi đơn vị* của hộp thêm / sửa cặp mã. duoc-CR-817 viết thành một câu; duoc-CR-840 dựng lại thành khung
 * "phương trình" nhìn là hiểu: bên trái *Bên họ bán* (số 1 + đơn vị của họ), dấu bằng ở giữa, bên phải *Kho của mình* (hệ số + đơn vị tồn),
 * dưới là câu kết quả và ví dụ kiểm nhanh. 17/12/2026: thu gọn (ô cao chuẩn, bỏ khung lồng) vì khối cũ quá to. Khổ hẹp: hai khối xếp dọc, dấu bằng nằm giữa. Chỉ xem (cặp ngưng): cùng khung, giá trị khóa.
 */
export function SupplierCodeConversionField({ control, pair, stopped, unitOptions, stockUnitName, sentence, example, recompute, error }: Props) {
  const stock = stockUnitName || 'đơn vị tồn'
  return (
    <div className="space-y-2" role="group" aria-labelledby="supplier-code-conversion-label">
      <div className="flex items-center gap-1.5">
        <Label id="supplier-code-conversion-label">Quy đổi đơn vị</Label>
        <Popover>
          <PopoverTrigger asChild>
            <button type="button" aria-label="Xem ví dụ quy đổi" className="inline-flex size-6 items-center justify-center rounded-full text-muted-foreground hover:text-foreground">
              <Info className="size-4" />
            </button>
          </PopoverTrigger>
          <PopoverContent align="start" className="w-72 text-sm">
            Ví dụ: nhà cung cấp bán theo <strong>Bao</strong>, mình tính kho theo <strong>Cái</strong>, một Bao có 25 Cái. Chọn Bao ở khối bên trái,
            nhập 25 ở khối bên phải. Mua 10 Bao thì nhập kho 250 Cái.
          </PopoverContent>
        </Popover>
      </div>
      <p className="text-sm text-muted-foreground">Nhà cung cấp bán theo đơn vị nào, thì 1 đơn vị đó bằng bao nhiêu {stock}?</p>
      <div className="rounded-lg border bg-muted/30 px-3 py-2.5">
        <div className="grid grid-cols-1 items-end gap-2 sm:grid-cols-[1fr_auto_1fr] sm:gap-3">
          <div className="min-w-0 space-y-1">
            <p className={BLOCK_LABEL}>Bên họ bán</p>
            {stopped ? (
              <ReadOnlyValue>{pair?.supplier_unit_name || 'Chưa chọn đơn vị'}</ReadOnlyValue>
            ) : (
              <div className="flex items-center gap-2">
                <span className="text-base font-semibold tabular-nums">1</span>
                <div className="min-w-0 flex-1">
                  <Controller control={control} name="supplier_unit_id" render={({ field }) => (
                    <SearchSelect clearable value={field.value ? String(field.value) : ''} onChange={(v) => field.onChange(v ? Number(v) : null)} options={unitOptions} placeholder="Chọn đơn vị" searchPlaceholder="Tìm đơn vị" aria-label="Đơn vị bên họ" />
                  )} />
                </div>
              </div>
            )}
          </div>
          <span aria-hidden className="mx-auto select-none text-lg font-semibold leading-9 text-muted-foreground">=</span>
          <div className="min-w-0 space-y-1">
            <p className={BLOCK_LABEL}>Kho của mình</p>
            <div className="flex items-center gap-2">
              {stopped ? (
                <ReadOnlyValue className="flex-1 font-semibold">{pair?.conversion_factor ?? ''}</ReadOnlyValue>
              ) : (
                <div className="min-w-0 flex-1">
                  <Controller control={control} name="conversion_factor" render={({ field }) => (
                    <NumberInput className="text-center font-semibold placeholder:font-normal" aria-label="Hệ số quy đổi" value={field.value ?? 0} onChange={(n) => field.onChange(n || null)} maxDecimals={6} placeholder={pair ? 'Để trống = giữ nguyên' : 'Để trống = tự tính'} />
                  )} />
                </div>
              )}
              <span className="max-w-[40%] shrink-0 break-words text-sm font-medium [overflow-wrap:anywhere]">{stock}</span>
            </div>
          </div>
        </div>
        <div className="mt-2.5 flex items-start gap-2 border-t pt-2" aria-live="polite">
          <ArrowRightLeft className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
          <div className="flex min-w-0 flex-1 flex-wrap items-center gap-x-3 gap-y-0.5">
            {stopped ? (
              <SupplierCodeFactorText theirUnit={pair?.supplier_unit_name} factor={pair?.conversion_factor} stockUnit={pair?.stock_unit_name} className="text-sm" />
            ) : sentence ? (
              <strong className="text-sm font-semibold tabular-nums text-foreground [overflow-wrap:anywhere]">{sentence}</strong>
            ) : (
              <span className="text-sm text-muted-foreground">{pair ? 'Để trống thì giữ nguyên hệ số hiện có.' : 'Để trống thì hệ thống tự tính khi hai đơn vị cùng loại (kg và g), không thì lấy bằng 1.'}</span>
            )}
            {!stopped && example && <span className="text-sm text-muted-foreground">{example}</span>}
          </div>
        </div>
      </div>
      {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
      {recompute && (
        <p className="flex items-center gap-1.5 rounded-md bg-warning/15 px-2.5 py-1.5 text-sm text-foreground">
          <AlertTriangle className="size-4 shrink-0 text-warning" aria-hidden />
          Hệ số sẽ được tính lại theo đơn vị mới.
        </p>
      )}
    </div>
  )
}
