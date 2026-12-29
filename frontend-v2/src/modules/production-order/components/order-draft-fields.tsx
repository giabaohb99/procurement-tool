import { TriangleAlert } from 'lucide-react'

import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import type { LookupOption } from '../api/lookup-api'
import type { OrderDraftController } from '../hooks/use-order-draft'

/**
 * Các ô gõ được của thẻ *Thông tin chung*, dùng chung đúng một bộ cho trang tạo và trang chi tiết của đơn nháp
 * (plan điều 60). Mọi ô ghi vào bản đang gõ, chờ nút Lưu của trang.
 */
interface DraftFieldProps {
  draft: OrderDraftController
}

export function OrderCompanyField({ draft, hint }: DraftFieldProps & { hint?: string }) {
  return (
    <RequiredSelect
      label="Công ty"
      hint={hint}
      options={draft.companyOptions}
      value={draft.values.companyId}
      error={draft.headerErrors.company_id}
      onChange={(companyId) => draft.patch({ companyId })}
    />
  )
}

export function OrderProcessorField({ draft }: DraftFieldProps) {
  return (
    <RequiredSelect
      label="Nơi gia công"
      hint="Cả đơn một nơi gia công thực tế."
      options={draft.processorOptions}
      value={draft.values.processorId}
      error={draft.headerErrors.processor_id}
      onChange={(processorId) => draft.patch({ processorId })}
    />
  )
}

export function OrderNoteField({ draft }: DraftFieldProps) {
  return (
    <DraftTextField
      id="order-note"
      label="Ghi chú"
      maxLength={500}
      value={draft.values.note}
      error={draft.headerErrors.note}
      className="sm:col-span-2"
      onChange={(note) => draft.patch({ note })}
    />
  )
}

/** Ô chữ dài ghi vào bản đang gõ; khác ô chữ của đơn đã gửi (tự lưu khi rời ô). */
export function DraftTextField({
  id,
  label,
  value,
  maxLength,
  error,
  className,
  onChange,
}: {
  id: string
  label: string
  value: string
  maxLength: number
  error?: string
  className?: string
  onChange: (value: string) => void
}) {
  return (
    <div className={cn('min-w-0', className)}>
      <Label htmlFor={id} className="mb-1.5">
        {label}
      </Label>
      <Textarea
        id={id}
        rows={2}
        maxLength={maxLength}
        value={value}
        aria-invalid={Boolean(error)}
        className={cn(error && 'border-destructive')}
        onChange={(event) => onChange(event.target.value)}
      />
      {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
    </div>
  )
}

/** Dải vàng khi đơn từng gửi duyệt bị đổi nơi gia công hoặc công ty. */
export function ApprovalResetNotice({ draft }: DraftFieldProps) {
  if (!draft.approvalWillReset) return null
  return (
    <div
      role="status"
      className="mb-3 flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200"
    >
      <TriangleAlert className="mt-0.5 size-4 shrink-0" />
      Đổi nơi gia công hoặc công ty: lần gửi duyệt sau bảy bộ phận sẽ duyệt lại từ đầu.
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
