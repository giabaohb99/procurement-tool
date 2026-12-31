import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { OrderVatInput } from '../additions/order-vat-field'
import type { LookupOption } from '../api/lookup-api'
import { ORDER_NOTE_KEYS, ORDER_NOTE_LABEL, ORDER_NOTE_MAX, type OrderNoteKey } from '../config/order-notes'
import { useAutoSave } from '../hooks/use-auto-save'
import type { OrderDraftController } from '../hooks/use-order-draft'
import { useOwnerCandidates } from '../hooks/use-production-orders'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { AutoSaveError, AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { OrderDatesGroup } from './order-dates-group'
import { OrderFacts } from './order-facts'
import { Notice } from './notice'

/**
 * Các ô gõ được của thẻ *Thông tin chung*, dùng chung đúng một bộ cho trang tạo và trang chi tiết của đơn nháp
 * (plan điều 60). Mọi ô ghi vào bản đang gõ, chờ nút Lưu của trang.
 */
interface DraftFieldProps {
  draft: OrderDraftController
}

/** Thẻ *Thông tin chung* của đơn nháp và trang tạo: đủ trường như đơn đã gửi (plan điều 72). */
export function OrderDraftInfoCard({
  draft,
  order,
  onPatchDates,
  owner,
  companyHint,
}: DraftFieldProps & {
  /** Đơn đã lưu; trang tạo thì chưa có. */
  order?: ProductionOrderDetail
  /** Ba ngày tự lưu riêng, không nằm trong lượt lưu cả đơn. */
  onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown>
  /** Ô Người phụ trách: trang tạo chỉ hiện tên người đang lập, trang chi tiết là `OrderOwnerField`. */
  owner: ReactNode
  companyHint?: string
}) {
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      {draft.approvalWillReset && (
        <Notice tone="warning" role="status" className="mb-4">
          Đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận sẽ duyệt lại từ đầu.
        </Notice>
      )}
      <div className="space-y-4">
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
          <RequiredSelect
            label="Công ty"
            hint={companyHint}
            options={draft.companyOptions}
            value={draft.values.companyId}
            error={draft.headerErrors.company_id}
            onChange={(companyId) => draft.patch({ companyId })}
          />
          <RequiredSelect
            label="Nơi gia công"
            hint="Cả đơn một nơi gia công thực tế."
            options={draft.processorOptions}
            value={draft.values.processorId}
            error={draft.headerErrors.processor_id}
            //  Đổi nơi thì thuế suất điền lại theo hồ sơ của nơi mới.
            onChange={(processorId) => draft.patch({ processorId, vat: null })}
          />
          {owner}
          <OrderVatInput order={order} rate={draft.processorVat} value={draft.values.vat} onChange={(vat) => draft.patch({ vat })} />
        </div>
        <OrderDatesGroup order={order} onPatchDates={onPatchDates} typing={order ? undefined : { material_ready_date: draft.values.readyDate, expected_date: draft.values.expectedDate }} onType={(field, value) => draft.patch(field === 'expected_date' ? { expectedDate: value } : { readyDate: value })} />
        <FieldGroup title="Ghi chú" className="lg:grid-cols-3">
          {ORDER_NOTE_KEYS.map((field) => (
            <DraftNote key={field} draft={draft} field={field} />
          ))}
        </FieldGroup>
        <OrderFacts
          lines={draft.values.lines}
          processorName={draft.hintContext.processorName}
          order={order}
          brandName={draft.values.brandName}
          onBrand={(brandName) => draft.patch({ brandName })}
        />
      </div>
    </FormCard>
  )
}

const NOTE_VALUE = { note: 'note', processor_note: 'processorNote', plan_change_note: 'planChangeNote' } as const

function DraftNote({ draft, field }: DraftFieldProps & { field: OrderNoteKey }) {
  const id = `order-${field}`
  const error = draft.headerErrors[field]
  return (
    <div className="min-w-0">
      <Label htmlFor={id} className="mb-1.5">
        {ORDER_NOTE_LABEL[field]}
      </Label>
      <Textarea
        id={id}
        rows={2}
        maxLength={ORDER_NOTE_MAX[field]}
        value={draft.values[NOTE_VALUE[field]]}
        aria-invalid={Boolean(error)}
        className={cn(error && 'border-destructive')}
        onChange={(event) => draft.patch({ [NOTE_VALUE[field]]: event.target.value })}
      />
      {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
    </div>
  )
}

/**
 * Ô *Người phụ trách* (plan điều 70): Quản lý sản xuất đổi được ngay, lưu liền kể cả khi đơn còn nháp vì ô này đi đường
 * riêng của máy chủ, không nằm trong lượt lưu cả đơn. Người khác chỉ xem.
 */
export function OrderOwnerField({ order, onSave }: { order: ProductionOrderDetail; onSave: (ownerId: number) => Promise<unknown> }) {
  return order.actions.can_edit_owner ? (
    <OwnerSelect order={order} onSave={onSave} />
  ) : (
    <PlainField label="Người phụ trách">{order.owner_name}</PlainField>
  )
}

function OwnerSelect({ order, onSave }: { order: ProductionOrderDetail; onSave: (ownerId: number) => Promise<unknown> }) {
  const { data: people = [] } = useOwnerCandidates(order.id)
  const state = useAutoSave(onSave, 'owner_id')
  const options = people.some((person) => person.id === order.owner_id)
    ? people
    : [{ id: order.owner_id, name: order.owner_name }, ...people]
  return (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2">
        <Label>Người phụ trách</Label>
        <AutoSaveMark state={state} />
      </div>
      <SearchSelect
        value={String(state.failed?.value ?? order.owner_id)}
        options={options.map((person) => ({ value: String(person.id), label: person.name }))}
        placeholder="Chọn người phụ trách"
        searchPlaceholder="Tìm người…"
        ariaLabel="Người phụ trách"
        className={cn('w-full', state.failed && 'border-destructive')}
        onChange={(next) => {
          if (!next) return
          if (Number(next) !== order.owner_id) state.save(Number(next))
          else state.clear()
        }}
      />
      <AutoSaveError state={state} />
    </div>
  )
}

function RequiredSelect({
  label,
  hint,
  options,
  value,
  error,
  onChange,
}: {
  label: string
  hint?: string
  options: LookupOption[]
  value: number | null
  error?: string
  onChange: (id: number) => void
}) {
  const noun = label.toLowerCase()
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">
        {label} <span className="text-destructive">*</span>
      </Label>
      <SearchSelect
        value={value ? String(value) : ''}
        options={options.map((option) => ({ value: String(option.id), label: option.name }))}
        placeholder={`Chọn ${noun}`}
        searchPlaceholder={`Tìm ${noun}…`}
        ariaLabel={label}
        className={cn('w-full', error && 'border-destructive')}
        onChange={(next) => next && onChange(Number(next))}
      />
      {error ? (
        <p className="mt-1 text-xs text-destructive">{error}</p>
      ) : (
        hint && <p className="mt-1 text-xs text-muted-foreground">{hint}</p>
      )}
    </div>
  )
}
