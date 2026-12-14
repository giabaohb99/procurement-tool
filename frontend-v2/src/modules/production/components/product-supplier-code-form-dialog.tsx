import { zodResolver } from '@hookform/resolvers/zod'
import { Loader2 } from 'lucide-react'
import { Controller, useForm } from 'react-hook-form'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { STOCK_CONDITION, SUPPLIER_CODE_STATUS_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { useSupplierCodeOptions } from '../hooks/use-supplier-code-options'
import { useSupplierCodeMutations } from '../hooks/use-product-supplier-codes'
import { productSupplierCodeSchema, type ProductSupplierCodeFormValues } from '../schemas/product-supplier-code-schema'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { factorSentence } from '../utils/decimal-format'
import { buildSupplierCodePatch, needsReapproval, willRecomputeFactor } from '../utils/supplier-code-patch'
import { supplierCodeErrorText, toastSupplierCodeWarnings } from '../utils/supplier-code-feedback'

interface Props {
  open: boolean
  onOpenChange: (open: boolean) => void
  productId: number
  /** Tên đơn vị tồn của mã đang xem, để viết câu quy đổi. */
  stockUnitName: string
  /** Có cặp = hộp SỬA; `null` = hộp THÊM. */
  pair: ProductSupplierCode | null
}

/** Tình trạng hàng chỉ 1 đến 3 (quyết 11): mã 4 *Chờ kiểm* backend không nhận cho cặp mã. */
const CONDITION_OPTIONS = STOCK_CONDITION.filter((o) => Number(o.value) <= 3).map((o) => ({ value: o.value, label: o.label }))

/**
 * Hộp thêm / sửa cặp mã nhà cung cấp (duoc-CR-817 phase 03). Là `<form>` riêng, một cột, không chia tab. Lúc sửa chỉ gửi
 * trường đã đổi; nhà cung cấp, tình trạng, mã của mình KHÔNG sửa (muốn đổi thì xóa rồi thêm lại). Cặp đã ngưng: ba ô then
 * chốt (mã bên họ, đơn vị, hệ số) chỉ xem.
 */
export function ProductSupplierCodeFormDialog({ open, onOpenChange, productId, stockUnitName, pair }: Props) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90dvh] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{pair ? 'Sửa cặp mã nhà cung cấp' : 'Thêm cặp mã nhà cung cấp'}</DialogTitle>
          <DialogDescription>
            {pair ? 'Chỉ gửi những ô đã đổi.' : 'Cặp mới vào trạng thái Chờ duyệt, duyệt xong mới dùng để đổi mã bên họ ra mã của mình.'}
          </DialogDescription>
        </DialogHeader>
        {/* Dựng mới mỗi lần mở: giá trị khởi tạo luôn đúng bản đang sửa. */}
        {open && <FormBody productId={productId} stockUnitName={stockUnitName} pair={pair} onClose={() => onOpenChange(false)} />}
      </DialogContent>
    </Dialog>
  )
}

function FormBody({ productId, stockUnitName, pair, onClose }: Omit<Props, 'open' | 'onOpenChange'> & { onClose: () => void }) {
  const once = useSingleFlight()
  const { create, update } = useSupplierCodeMutations()
  const { can } = usePermission()
  // Thiếu quyền đọc danh mục thì không nạp (tránh 403); đơn vị đang có của cặp vẫn hiện được ở ô chọn.
  const canOptions = can('supplier', 'read') && can('unit', 'read')
  const loaded = useSupplierCodeOptions(canOptions)
  const supplierOptions = loaded.supplierOptions
  const unitOptions =
    canOptions || !pair?.supplier_unit_id ? loaded.unitOptions : [{ value: String(pair.supplier_unit_id), label: pair.supplier_unit_name }]
  const stopped = pair?.status === SUPPLIER_CODE_STATUS_CODE.STOPPED
  const form = useForm<ProductSupplierCodeFormValues>({
    resolver: zodResolver(productSupplierCodeSchema),
    defaultValues: {
      supplier_id: pair ? String(pair.supplier_id) : '',
      stock_condition: pair ? String(pair.stock_condition) : '1',
      supplier_item_code: pair?.supplier_item_code ?? '',
      supplier_item_name: pair?.supplier_item_name ?? '',
      supplier_unit_id: pair?.supplier_unit_id ?? null,
      conversion_factor: pair ? Number(pair.conversion_factor) : null,
      note: pair?.note ?? '',
    },
  })
  const values = form.watch()
  const unitName = unitOptions.find((u) => u.value === String(values.supplier_unit_id))?.label ?? pair?.supplier_unit_name ?? ''
  const factor = values.conversion_factor || null
  const sentence = factor ? factorSentence(unitName, factor, stockUnitName) : null
  const livePatch = pair ? buildSupplierCodePatch(pair, values) : {}
  const recompute = pair ? willRecomputeFactor(livePatch) : false

  const save = (v: ProductSupplierCodeFormValues) =>
    once(async () => {
      try {
        if (!pair) {
          if (!v.supplier_id) return form.setError('supplier_id', { message: 'Chọn nhà cung cấp' })
          const saved = await create.mutateAsync({
            product_id: productId,
            supplier_id: Number(v.supplier_id),
            stock_condition: Number(v.stock_condition),
            supplier_item_code: v.supplier_item_code,
            supplier_item_name: v.supplier_item_name,
            supplier_unit_id: v.supplier_unit_id,
            ...(v.conversion_factor ? { conversion_factor: v.conversion_factor } : {}),
            note: v.note,
          })
          toast.success('Đã thêm cặp mã, chờ duyệt')
          toastSupplierCodeWarnings(saved)
          return onClose()
        }
        const patch = buildSupplierCodePatch(pair, v)
        if (Object.keys(patch).length === 0) return void toast.info('Không có gì thay đổi')
        if (needsReapproval(pair, patch) && !(await confirm({ title: 'Sửa cặp đã duyệt', tone: 'default', confirmLabel: 'Lưu', message: 'Cặp sẽ về Chờ duyệt, phải duyệt lại. Lưu thay đổi?' }))) return
        const saved = await update.mutateAsync({ id: pair.id, patch })
        // Câu quy đổi theo hệ số BACKEND trả về, không theo số đã gõ.
        const after = willRecomputeFactor(patch) ? factorSentence(saved.supplier_unit_name, saved.conversion_factor, saved.stock_unit_name) : null
        toast.success(after ? `Đã lưu. ${after}` : 'Đã lưu')
        toastSupplierCodeWarnings(saved)
        onClose()
      } catch (error) {
        toast.error(supplierCodeErrorText(error))
      }
    })

  const pending = create.isPending || update.isPending
  return (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.stopPropagation() // Enter chỉ lưu hộp này, không lan sang biểu mẫu cha qua cổng React.
        void form.handleSubmit((v) => save(v))(event)
      }}
    >
      <Field label="Nhà cung cấp" required={!pair} error={form.formState.errors.supplier_id?.message}>
        {pair ? (
          <ReadOnlyValue>{pair.supplier_code} · {pair.supplier_name}</ReadOnlyValue>
        ) : (
          <Controller control={form.control} name="supplier_id" render={({ field }) => (
            <SearchSelect value={field.value} onChange={field.onChange} options={supplierOptions} placeholder="Chọn nhà cung cấp" searchPlaceholder="Tìm nhà cung cấp" />
          )} />
        )}
      </Field>
      <Field label="Tình trạng hàng">
        {pair ? (
          <ReadOnlyValue>{pair.stock_condition_label}</ReadOnlyValue>
        ) : (
          <Controller control={form.control} name="stock_condition" render={({ field }) => (
            <SearchSelect value={field.value} onChange={field.onChange} options={CONDITION_OPTIONS} />
          )} />
        )}
      </Field>
      <Field label="Mã bên họ" error={form.formState.errors.supplier_item_code?.message}>
        {stopped ? <ReadOnlyValue>{pair?.supplier_item_code}</ReadOnlyValue> : <Input maxLength={100} {...form.register('supplier_item_code')} />}
      </Field>
      <Field label="Tên bên họ" error={form.formState.errors.supplier_item_name?.message}>
        <Input maxLength={255} {...form.register('supplier_item_name')} />
      </Field>
      <Field label="Đơn vị bên họ">
        {stopped ? <ReadOnlyValue>{pair?.supplier_unit_name}</ReadOnlyValue> : (
          <Controller control={form.control} name="supplier_unit_id" render={({ field }) => (
            <SearchSelect clearable value={field.value ? String(field.value) : ''} onChange={(v) => field.onChange(v ? Number(v) : null)} options={unitOptions} placeholder="Chọn đơn vị" searchPlaceholder="Tìm đơn vị" />
          )} />
        )}
      </Field>
      <Field label="Hệ số quy đổi" error={form.formState.errors.conversion_factor?.message}>
        {stopped ? <ReadOnlyValue>{factorSentence(pair?.supplier_unit_name, pair?.conversion_factor, pair?.stock_unit_name)}</ReadOnlyValue> : (
          <Controller control={form.control} name="conversion_factor" render={({ field }) => (
            <NumberInput value={field.value ?? 0} onChange={(n) => field.onChange(n || null)} maxDecimals={6} placeholder={pair ? 'Để trống: giữ nguyên' : 'Để trống: tự tính'} />
          )} />
        )}
        <p className="text-xs text-muted-foreground">
          {sentence ?? (pair ? 'Để trống thì giữ nguyên hệ số hiện có (đổi đơn vị thì tự tính lại).' : 'Để trống thì tự tính theo đơn vị (cùng nhóm vật lý), không thì bằng 1.')}
          {sentence && <> Lượng của mình = lượng bên họ nhân hệ số.</>}
        </p>
        {recompute && <p className="text-xs text-warning">Hệ số sẽ được tính lại theo đơn vị mới.</p>}
      </Field>
      <Field label="Ghi chú" error={form.formState.errors.note?.message}>
        <Textarea rows={3} maxLength={500} {...form.register('note')} />
      </Field>
      <DialogFooter>
        <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
        <Button type="submit" disabled={pending}>
          {pending && <Loader2 className="size-4 animate-spin" />}
          Lưu
        </Button>
      </DialogFooter>
    </form>
  )
}

function Field({ label, required, error, children }: { label: string; required?: boolean; error?: string; children: React.ReactNode }) {
  return (
    <div className="space-y-1.5">
      <Label>{label}{required && <RequiredMark hint="Bắt buộc" />}</Label>
      {children}
      {error && <p className="text-xs text-destructive">{error}</p>}
    </div>
  )
}
