import { FileText, TriangleAlert } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import type { LookupOption } from '../api/lookup-api'
import type { OrderDraftController } from '../hooks/use-order-draft'
import { useOwnerCandidates } from '../hooks/use-production-orders'
import type { ProductionOrderDetail } from '../types/production-order'
import { AutoSaveMark, PlainField } from './detail-fields'

/**
 * Các ô gõ được của thẻ *Thông tin chung*, dùng chung đúng một bộ cho trang tạo và trang chi tiết của đơn nháp
 * (plan điều 60). Mọi ô ghi vào bản đang gõ, chờ nút Lưu của trang.
 */
interface DraftFieldProps {
  draft: OrderDraftController
}

/** Thẻ *Thông tin chung* của đơn nháp: ba ô chính và ghi chú đơn (plan điều 63). */
export function OrderDraftInfoCard({
  draft,
  owner,
  companyHint,
}: DraftFieldProps & {
  /** Ô Người phụ trách: trang tạo chỉ hiện tên người đang lập, trang chi tiết là `OrderOwnerField`. */
  owner: ReactNode
  companyHint?: string
}) {
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      {draft.approvalWillReset && (
        <div
          role="status"
          className="mb-3 flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200"
        >
          <TriangleAlert className="mt-0.5 size-4 shrink-0" />
          Đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận sẽ duyệt lại từ đầu.
        </div>
      )}
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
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
          onChange={(processorId) => draft.patch({ processorId })}
        />
        {owner}
        <div className="min-w-0 sm:col-span-2 lg:col-span-3">
          <Label htmlFor="order-note" className="mb-1.5">
            Ghi chú đơn
          </Label>
          <Textarea
            id="order-note"
            rows={2}
            maxLength={500}
            value={draft.values.note}
            aria-invalid={Boolean(draft.headerErrors.note)}
            className={cn(draft.headerErrors.note && 'border-destructive')}
            onChange={(event) => draft.patch({ note: event.target.value })}
          />
          {draft.headerErrors.note && <p className="mt-1 text-xs text-destructive">{draft.headerErrors.note}</p>}
        </div>
      </div>
    </FormCard>
  )
}

/**
 * Ô *Người phụ trách* (plan điều 70): Quản lý sản xuất đổi được ngay, lưu liền kể cả khi đơn còn nháp vì ô này đi đường
 * riêng của máy chủ, không nằm trong lượt lưu cả đơn. Người khác chỉ xem.
 */
export function OrderOwnerField({ order, onChange }: { order: ProductionOrderDetail; onChange: (ownerId: number) => void }) {
  return order.actions.can_edit_owner ? (
    <OwnerSelect order={order} onChange={onChange} />
  ) : (
    <PlainField label="Người phụ trách">{order.owner_name}</PlainField>
  )
}

function OwnerSelect({ order, onChange }: { order: ProductionOrderDetail; onChange: (ownerId: number) => void }) {
  const { data: people = [] } = useOwnerCandidates(order.id)
  const options = people.some((person) => person.id === order.owner_id)
    ? people
    : [{ id: order.owner_id, name: order.owner_name }, ...people]
  return (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2">
        <Label>Người phụ trách</Label>
        <AutoSaveMark />
      </div>
      <SearchSelect
        value={String(order.owner_id)}
        options={options.map((person) => ({ value: String(person.id), label: person.name }))}
        placeholder="Chọn người phụ trách"
        searchPlaceholder="Tìm người…"
        ariaLabel="Người phụ trách"
        className="w-full"
        onChange={(next) => next && Number(next) !== order.owner_id && onChange(Number(next))}
      />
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
