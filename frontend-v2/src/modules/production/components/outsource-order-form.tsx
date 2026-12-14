import { Save } from 'lucide-react'
import { useQueryClient } from '@tanstack/react-query'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { InventoryProductPicker } from '@/modules/inventory/components/inventory-product-picker'
import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { queryKeys } from '@/shared/constants/query-keys'
import { OUTSOURCE_ORDER_KIND, OUTSOURCE_ORDER_SOURCE_CODE as SRC, PRIORITY } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { outsourceOrderApi } from '../api/outsource-order-api'
import { useCompanyOptions } from '../hooks/use-company-options'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import type { OutsourceOrder, OutsourceOrderCreateInput } from '../types/outsource-order'
import {
  initialOutsourceFormState,
  validateOutsourceForm,
  type OutsourceFormState,
  type OutsourceOrderFormSource,
} from '../utils/outsource-form'
import { CoordinationField } from './coordination-field'

interface OutsourceOrderFormProps {
  source: OutsourceOrderFormSource
  /** Lưu xong: trang lập chuyển sang trang lệnh, trang sửa thoát chế độ sửa. */
  onSaved: (saved: OutsourceOrder) => void
  onCancel?: () => void
}

/**
 * Biểu mẫu lệnh gia công — một component cho cả *lập từ dòng đơn*, *lập lệnh Khác* và *sửa lệnh chưa gửi* (sổ `/ui` C-02:
 * thêm / sửa là trang, không popup). Nút Lưu chặn bấm đúp bằng `useRef`; Enter trong ô không gửi (không có `<form>`).
 */
export function OutsourceOrderForm({ source, onSaved, onCancel }: OutsourceOrderFormProps) {
  const qc = useQueryClient()
  const [state, setState] = useState<OutsourceFormState>(() => initialOutsourceFormState(source))
  const [busy, setBusy] = useState(false)
  const busyRef = useRef(false)
  const { data: warehouses } = useWarehouseOptions()
  const companyOptions = useCompanyOptions()
  const { options: supplierOptions } = useSupplierOptions(
    source.mode === 'line' ? [{ id: source.order.supplier_id, name: source.order.supplier_name }] : [],
  )
  const patch = (value: Partial<OutsourceFormState>) => setState((s) => ({ ...s, ...value }))
  const problem = validateOutsourceForm(source, state)
  const whOptions = (warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))

  const save = async () => {
    if (busyRef.current) return
    if (problem) {
      toast.error(problem)
      return
    }
    busyRef.current = true
    setBusy(true)
    try {
      let saved: OutsourceOrder
      if (source.mode === 'edit') {
        saved = await outsourceOrderApi.update(source.current.id, {
          supplier_warehouse_code: state.warehouse,
          qty: state.qty,
          due_date: state.dueDate || null,
          formula: state.formula.trim(),
          color: state.color.trim(),
          kind: Number(state.kind),
          priority: Number(state.priority),
          note: state.note.trim(),
        })
        toast.success('Đã lưu lệnh gia công')
      } else {
        const body: OutsourceOrderCreateInput = {
          source: source.mode === 'line' ? SRC.FROM_ORDER : SRC.OTHER,
          production_order_line_id: source.mode === 'line' ? source.line.id : 0,
          product_code: source.mode === 'other' ? state.productCode : '',
          company_id: source.mode === 'other' ? Number(state.companyId) : 0,
          supplier_id: Number(state.supplierId) || 0,
          supplier_warehouse_code: state.warehouse,
          qty: state.qty,
          qty_sample: state.sample,
          due_date: state.dueDate || null,
          formula: state.formula.trim(),
          color: state.color.trim(),
          kind: Number(state.kind),
          priority: Number(state.priority),
          note: state.note.trim(),
        }
        saved = await outsourceOrderApi.create(body)
        toast.success(`Đã lập lệnh gia công ${saved.code}`)
        for (const w of saved.warnings ?? []) toast.warning(w)
      }
      void qc.invalidateQueries({ queryKey: queryKeys.coordination.all })
      onSaved(saved)
    } catch {
      //  Câu lỗi của máy chủ (vượt phần còn lập lệnh, đơn chưa xác nhận, mã không có trong danh mục…) đã được lớp gọi API báo.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const editing = source.mode === 'edit'
  return (
    <Card className="gap-4 p-5">
      <SectionHeading>Thông tin lệnh</SectionHeading>
      <div className="grid gap-4 md:grid-cols-2">
        {source.mode === 'line' && (
          <>
            <CoordinationField label="Đơn sản xuất">
              <ReadOnlyValue>
                {source.order.code} · {source.order.customer_name}
              </ReadOnlyValue>
            </CoordinationField>
            <CoordinationField label="Còn chưa lập lệnh">
              <ReadOnlyValue>
                {formatQuantity(source.line.remaining_to_plan)} {source.line.unit} (cần {formatQuantity(source.line.qty_needed)},
                đã lập {formatQuantity(source.line.qty_planned)})
              </ReadOnlyValue>
            </CoordinationField>
          </>
        )}
        <CoordinationField label="Thành phẩm" htmlFor="oo-product" required={source.mode === 'other'}>
          {source.mode === 'other' ? (
            <InventoryProductPicker
              code={state.productCode}
              name={state.productName}
              onPick={(p) => patch({ productCode: p.code, productName: p.name })}
            />
          ) : (
            <ReadOnlyValue>
              {state.productCode} — {state.productName}
            </ReadOnlyValue>
          )}
        </CoordinationField>
        <CoordinationField label="Công ty sở hữu" htmlFor="oo-company" required={source.mode === 'other'}>
          {source.mode === 'other' ? (
            <SearchSelect
              id="oo-company"
              value={state.companyId}
              options={companyOptions}
              placeholder="Chọn công ty…"
              onChange={(v) => patch({ companyId: v })}
            />
          ) : (
            <ReadOnlyValue>
              {source.mode === 'line' ? source.order.company_name : source.current.company_name}
            </ReadOnlyValue>
          )}
        </CoordinationField>
        <CoordinationField label="NCC gia công" htmlFor="oo-supplier" required={!editing}>
          {editing ? (
            <ReadOnlyValue>{source.current.supplier_name}</ReadOnlyValue>
          ) : (
            <SearchSelect
              id="oo-supplier"
              value={state.supplierId}
              options={supplierOptions}
              placeholder="Chọn NCC gia công…"
              searchPlaceholder="Gõ tên hoặc mã NCC…"
              onChange={(v) => patch({ supplierId: v })}
            />
          )}
        </CoordinationField>
        <CoordinationField label="Kho tại NCC" htmlFor="oo-wh" hint="Bỏ trống thì lấy kho NCC ở Thông số NCC.">
          <SearchSelect
            id="oo-wh"
            value={state.warehouse}
            options={whOptions}
            clearable
            placeholder="Kho nhận vật tư tại NCC…"
            onChange={(v) => patch({ warehouse: v })}
          />
        </CoordinationField>
        <CoordinationField label="SL lệnh (gồm mẫu)" htmlFor="oo-qty" required>
          <NumberInput id="oo-qty" value={state.qty} onChange={(v) => patch({ qty: v })} />
        </CoordinationField>
        <CoordinationField label="Trong đó SL mẫu" htmlFor="oo-sample">
          {editing ? (
            <ReadOnlyValue>{formatQuantity(state.sample)}</ReadOnlyValue>
          ) : (
            <NumberInput id="oo-sample" value={state.sample} onChange={(v) => patch({ sample: v })} />
          )}
        </CoordinationField>
        <CoordinationField label="Hạn sẵn kho NCC" htmlFor="oo-due">
          <DatePicker id="oo-due" value={state.dueDate} clearable onChange={(v) => patch({ dueDate: v })} />
        </CoordinationField>
        <CoordinationField label="Dòng công thức" htmlFor="oo-formula" hint="Ví dụ V1, V2 — in trên đơn gửi NCC.">
          <Input id="oo-formula" maxLength={100} value={state.formula} onChange={(e) => patch({ formula: e.target.value })} />
        </CoordinationField>
        <CoordinationField label="Màu BTP" htmlFor="oo-color">
          <Input id="oo-color" maxLength={100} value={state.color} onChange={(e) => patch({ color: e.target.value })} />
        </CoordinationField>
        <CoordinationField label="Loại đơn" htmlFor="oo-kind">
          <Select value={state.kind} onValueChange={(v) => patch({ kind: v })}>
            <SelectTrigger id="oo-kind" className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {OUTSOURCE_ORDER_KIND.map((o) => (
                <SelectItem key={o.value} value={o.value}>
                  {o.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CoordinationField>
        <CoordinationField label="Ưu tiên" htmlFor="oo-priority">
          <Select value={state.priority} onValueChange={(v) => patch({ priority: v })}>
            <SelectTrigger id="oo-priority" className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {PRIORITY.map((o) => (
                <SelectItem key={o.value} value={o.value}>
                  {o.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CoordinationField>
        <CoordinationField
          label="Ghi chú"
          htmlFor="oo-note"
          required={source.mode === 'other'}
          hint={source.mode === 'other' ? 'Ghi lý do lập lệnh ngoài đơn: mẫu, R&D, sản xuất bù…' : 'Ghi chú nội bộ, không in ra đơn gửi NCC.'}
          className="md:col-span-2"
        >
          <Textarea id="oo-note" rows={3} maxLength={500} value={state.note} onChange={(e) => patch({ note: e.target.value })} />
        </CoordinationField>
      </div>
      <div className="flex flex-wrap items-center gap-2 border-t pt-4">
        <Button type="button" disabled={busy} onClick={() => void save()}>
          <Save />
          {editing ? 'Lưu lệnh' : 'Lập lệnh gia công'}
        </Button>
        {onCancel && (
          <Button type="button" variant="outline" disabled={busy} onClick={onCancel}>
            Hủy
          </Button>
        )}
        {problem && <span className="text-xs text-muted-foreground">{problem}</span>}
      </div>
    </Card>
  )
}
