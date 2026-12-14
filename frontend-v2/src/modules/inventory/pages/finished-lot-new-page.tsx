import { useState, type ReactNode } from 'react'
import { PackagePlus, Save } from 'lucide-react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useSupplierOptions } from '@/modules/production/hooks/use-supplier-options'
import { appRoutes } from '@/shared/constants/app-routes'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { DatePicker } from '@/shared/ui/date-picker'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { PageContainer } from '@/shared/ui/page-container'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { finishedStockApi } from '../api/finished-stock-api'
import { InventoryProductPicker } from '../components/inventory-product-picker'
import { useFinishedLotPickOptions, useFinishedStockAction } from '../hooks/use-finished-stock'
import { useWarehouseOptions } from '../hooks/use-inventory-catalog'
import type { FinishedLotInput } from '../types/finished-stock'
import { validateLotInput } from '../utils/finished-stock-rules'

function Field({ label, required, wide, children }: { label: string; required?: boolean; wide?: boolean; children: ReactNode }) {
  return (
    <div className={wide ? 'space-y-1.5 sm:col-span-2' : 'space-y-1.5'}>
      <Label>
        {label}
        {required && <RequiredMark hint="Bắt buộc" />}
      </Label>
      {children}
    </div>
  )
}

/**
 * Khai lô cho thành phẩm tồn (14/12/2026). Hai việc: gắn số lô cho hàng ĐANG có trong sổ mà chưa khai (tồn không đổi — mở từ nút
 * Khai lô với sẵn mã, kho, số lượng), hoặc nhập thêm tồn đầu chưa từng vào sổ. Hàng sản xuất mới không khai ở đây: lô tự sinh lúc
 * nhập kho từ lệnh gia công.
 */
export function FinishedLotNewPage() {
  const navigate = useNavigate()
  const [query] = useSearchParams()
  const assigning = Boolean(query.get('product'))
  const [form, setForm] = useState<FinishedLotInput>({
    company_id: Number(query.get('company')) || 0,
    product_code: query.get('product') ?? '',
    warehouse_code: query.get('warehouse') ?? '',
    lot_no: '',
    qty: Number(query.get('qty')) || 0,
    mfg_date: null,
    expiry_date: null,
    producer_supplier_id: 0,
    outsource_order_code: '',
    production_order_code: '',
    note: '',
    from_unassigned: assigning,
  })
  const [productName, setProductName] = useState('')
  const { data: pick } = useFinishedLotPickOptions()
  const { data: warehouses } = useWarehouseOptions()
  const { options: suppliers } = useSupplierOptions()
  const { run, busy } = useFinishedStockAction()
  const companyId = form.company_id || pick?.company_id || 0

  const patch = (value: Partial<FinishedLotInput>) => setForm((f) => ({ ...f, ...value }))
  const save = async () => {
    const body = { ...form, company_id: companyId, lot_no: form.lot_no.trim(), note: form.note.trim() }
    const problem = validateLotInput(body)
    if (problem) {
      toast.error(problem, { position: 'top-center' })
      return
    }
    const saved = await run(() => finishedStockApi.createLot(body), 'Đã khai lô')
    if (saved) navigate(appRoutes.inventory.finishedLotDetail(saved.id), { replace: true })
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.finishedLots}
        backLabel="Tồn kho thành phẩm"
        title="Khai lô tồn kho"
        primaryActions={
          <Button type="button" onClick={() => void save()} disabled={busy}>
            <Save />
            Lưu lô
          </Button>
        }
      />
      <Card className="max-w-4xl gap-4 p-5 pb-4">
        <BlockSectionHeader icon={PackagePlus} title="Thông tin lô" />
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Công ty sở hữu" required>
            <SearchSelect
              ariaLabel="Công ty sở hữu"
              value={companyId ? String(companyId) : ''}
              options={(pick?.companies ?? []).map((c) => ({ value: String(c.id), label: c.code, hint: c.name }))}
              placeholder="Chọn công ty…"
              onChange={(v) => patch({ company_id: Number(v) || 0 })}
            />
          </Field>
          <Field label="Kho đang chứa" required>
            <SearchSelect
              ariaLabel="Kho đang chứa"
              value={form.warehouse_code}
              options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: w.code, hint: w.name }))}
              placeholder="Chọn kho…"
              onChange={(v) => patch({ warehouse_code: v })}
            />
          </Field>
          <Field label="Mã hàng" required wide>
            <InventoryProductPicker
              code={form.product_code}
              name={productName}
              onPick={(p) => {
                patch({ product_code: p.code })
                setProductName(p.name)
              }}
            />
          </Field>
          <Field label="Số lô" required>
            <Input aria-label="Số lô" maxLength={50} value={form.lot_no} onChange={(e) => patch({ lot_no: e.target.value })} />
          </Field>
          <Field label="Số lượng" required>
            <NumberInput aria-label="Số lượng" value={form.qty} onChange={(v) => patch({ qty: v })} />
          </Field>
          <Field label="Ngày sản xuất">
            <DatePicker value={form.mfg_date ?? ''} clearable onChange={(v) => patch({ mfg_date: v || null })} />
          </Field>
          <Field label="Hạn sử dụng">
            <DatePicker value={form.expiry_date ?? ''} clearable onChange={(v) => patch({ expiry_date: v || null })} />
          </Field>
          <Field label="Nơi sản xuất">
            <SearchSelect
              ariaLabel="Nơi sản xuất"
              value={form.producer_supplier_id ? String(form.producer_supplier_id) : ''}
              options={suppliers}
              placeholder="Chọn nơi sản xuất…"
              clearable
              onChange={(v) => patch({ producer_supplier_id: Number(v) || 0 })}
            />
          </Field>
          <Field label="Mã lệnh sản xuất">
            <Input
              aria-label="Mã lệnh sản xuất"
              maxLength={30}
              value={form.outsource_order_code}
              onChange={(e) => patch({ outsource_order_code: e.target.value })}
            />
          </Field>
          <Field label="Ghi chú" wide>
            <Textarea aria-label="Ghi chú" rows={2} maxLength={500} value={form.note} onChange={(e) => patch({ note: e.target.value })} />
          </Field>
          <label className="flex items-start gap-2 text-sm sm:col-span-2">
            <Checkbox
              className="mt-0.5"
              checked={form.from_unassigned}
              onCheckedChange={(v) => patch({ from_unassigned: v === true })}
            />
            <span>
              Hàng này đã có trong sổ kho, chỉ gắn số lô (tồn không đổi)
              <span className="block text-xs text-muted-foreground">Bỏ tick nếu là tồn đầu chưa từng nhập sổ: lưu xong tồn tăng thêm.</span>
            </span>
          </label>
        </div>
      </Card>
    </PageContainer>
  )
}
