import { FileText, TriangleAlert } from 'lucide-react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import type { LookupOption } from '../api/lookup-api'
import type { OrderDraftController } from '../hooks/use-order-draft'
import { useOwnerOptions } from '../hooks/use-production-orders'
import { PlainField } from './detail-fields'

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
  ownerName,
  canEditOwner = false,
  companyHint,
}: DraftFieldProps & {
  ownerName: string
  canEditOwner?: boolean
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
        {canEditOwner ? (
          <OrderOwnerSelect
            ownerId={draft.values.ownerId}
            ownerName={ownerName}
            error={draft.headerErrors.owner_id}
            onChange={(ownerId) => draft.patch({ ownerId })}
          />
        ) : (
          <PlainField label="Người phụ trách">{ownerName}</PlainField>
        )}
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

/** Ô chọn người phụ trách; chỉ vẽ cho người được đổi (điều 61, L14). */
export function OrderOwnerSelect({
  ownerId,
  ownerName,
  error,
  onChange,
}: {
  ownerId: number | null
  ownerName: string
  error?: string
  onChange: (id: number) => void
}) {
  const { data: owners = [] } = useOwnerOptions()
  const options =
    !ownerId || owners.some((option) => option.id === ownerId) ? owners : [{ id: ownerId, name: ownerName }, ...owners]
  return <RequiredSelect label="Người phụ trách" options={options} value={ownerId} error={error} onChange={onChange} />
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
