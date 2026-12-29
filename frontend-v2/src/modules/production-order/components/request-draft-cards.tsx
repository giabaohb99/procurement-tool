import { Boxes, FileText, Plus } from 'lucide-react'

import { useAuth } from '@/core/auth/use-auth'

import { Button } from '@/shared/ui/button'
import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import type { RequestDraftController } from '../hooks/use-request-draft'
import type { ProductionRequestDetail, RequestOption } from '../types/production-request'
import { RequestFormLinesTable } from './request-form-lines-table'
import { RequestFacts, RequestReasonBanner } from './request-info-card'

/**
 * Thẻ Thông tin chung dạng ô nhập, dùng chung cho trang tạo và trang chi tiết khi yêu cầu còn nháp hoặc bị trả lại (plan
 * điều 60, 63): Công ty, Thương hiệu, Ghi chú một hàng. Số yêu cầu, ngày giờ lập, người lập nằm ở đầu trang.
 */
export function RequestDraftInfoCard({
  draft,
  request,
}: {
  draft: RequestDraftController
  request: ProductionRequestDetail | null
}) {
  const { values, headerErrors, patch } = draft
  const { user } = useAuth()
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      {request && <RequestReasonBanner status={request.status} reason={request.decision_reason} />}
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
        <RequiredSelect
          label="Công ty"
          options={draft.companyOptions}
          value={values.companyId}
          error={headerErrors.company_id}
          onChange={(companyId) => patch({ companyId })}
        />
        <RequiredSelect
          label="Thương hiệu"
          options={draft.brandOptions}
          value={values.brandId}
          error={headerErrors.brand_id}
          onChange={(brandId) => patch({ brandId })}
        />
        <div className="min-w-0 sm:col-span-2 lg:col-span-1">
          <Label htmlFor="request-note" className="mb-1.5">
            Ghi chú
          </Label>
          <Input
            id="request-note"
            maxLength={500}
            value={values.note}
            onChange={(event) => patch({ note: event.target.value })}
          />
        </div>
        <RequestFacts
          request={request}
          draftNeedDates={values.lines.map((line) => line.need_date)}
          fallbackRequester={{ name: user?.full_name, department: user?.department_name }}
        />
      </div>
    </FormCard>
  )
}

/** Thẻ bảng dòng gõ được, kèm nút *Thêm SP*; dùng chung cho trang tạo và trang chi tiết lúc sửa thẳng. */
export function RequestDraftLinesCard({
  draft,
  onOpenLine,
  onRemoveLine,
}: {
  draft: RequestDraftController
  onOpenLine: (index: number) => void
  /** Trang tự quyết có hỏi trước khi xóa hay không (L28). */
  onRemoveLine: (index: number) => void
}) {
  return (
    <FormCard
      title="Danh sách Sản phẩm Yêu cầu"
      icon={Boxes}
      actions={
        <Button type="button" variant="outline" size="sm" onClick={draft.addLine}>
          <Plus className="size-4" />
          Thêm SP
        </Button>
      }
    >
      <RequestFormLinesTable
        lines={draft.values.lines}
        processors={draft.processors}
        errors={draft.lineErrors}
        onChangeLine={draft.changeLine}
        onRemoveLine={onRemoveLine}
        onDuplicateLine={draft.duplicateLine}
        onOpenLine={onOpenLine}
        onDateInvalid={draft.markDateInvalid}
        requestDate={draft.requestDate}
      />
    </FormCard>
  )
}

function RequiredSelect({
  label,
  options,
  value,
  error,
  onChange,
}: {
  label: string
  options: RequestOption[]
  value: number | null
  error: string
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
        options={options.map((option) => ({
          value: String(option.id),
          label: option.name,
          hint: option.code,
        }))}
        placeholder={`Chọn ${noun}`}
        searchPlaceholder={`Tìm ${noun}…`}
        ariaLabel={label}
        className={cn('w-full', error && 'border-destructive')}
        onChange={(next) => next && onChange(Number(next))}
      />
      {error && (
        <p data-field-error className="mt-1 text-xs text-destructive">
          {error}
        </p>
      )}
    </div>
  )
}
