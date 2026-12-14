import { Checkbox } from '@/shared/ui/checkbox'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { formatMoney } from '@/shared/utils/format-money'
import type { CustomerOption } from '../types/customer'
import type { SalesOrder, SalesOrderDraft, SalesOrderPickOptions } from '../types/sales-order'
import { checkUrgentOrder, countProductionDays } from '../utils/sales-order-form'
import { describeApproverLimit, exceedsApproverLimit } from '../utils/sales-order-rules'
import { CustomerPicker } from './customer-picker'
import { DraftDateInput, SalesOrderCard, SalesOrderField as Field } from './sales-order-card-parts'

interface SalesOrderGeneralCardProps {
  order?: SalesOrder
  draft: SalesOrderDraft
  editable: boolean
  pick?: SalesOrderPickOptions
  /** Giá trị đơn (VND) để so với hạn mức người duyệt. */
  amount: number
  /** Số ngày quy định để có hàng của mã hàng chính (theo Phân loại) — `undefined` khi chưa chọn mã. */
  standardDays?: number | null
  onChange: (patch: Partial<SalesOrderDraft>) => void
  onPickCustomer: (option: CustomerOption) => void
}

/**
 * Khối "Thông tin chung" của đơn hàng: mã đơn, ngày yêu cầu, người yêu cầu (nhân sự, bộ phận, trưởng bộ phận — chụp từ tài
 * khoản người lập), người phê duyệt, công ty đặt hàng (nhận hóa đơn chi phí, quyết chữ đầu mã đơn), khách hàng, ngày sẵn kho
 * NCC và cờ Đơn gấp tự tính.
 */
export function SalesOrderGeneralCard({
  order,
  draft,
  editable,
  pick,
  amount,
  standardDays,
  onChange,
  onPickCustomer,
}: SalesOrderGeneralCardProps) {
  const me = pick?.requester
  const requester = order ? order.requester : me?.name
  const department = order ? order.department_name : me?.department_name
  const head = order ? order.department_head_name : me?.head_of_dept
  const days = countProductionDays(draft.order_date, draft.production_due)
  //  Lịch gấp thì ô Đơn gấp tự tick và khóa không bỏ tick được (sửa ngày sẵn kho xa ra rồi mới bỏ) — như YCMH.
  const scheduleUrgent = checkUrgentOrder(days, standardDays) === true
  const urgentChecked = draft.is_urgent || (editable && scheduleUrgent)
  //  Đơn mới chưa chọn công ty: HIỆN công ty của người lập (máy chủ cũng điền đúng công ty đó khi gửi 0).
  const companyId = draft.company_id || (!order ? (me?.company_id ?? 0) : 0)

  const companyOptions = (pick?.companies ?? []).map((c) => ({ value: String(c.id), label: c.name, hint: c.code }))
  if (draft.company_id && !companyOptions.some((o) => o.value === String(draft.company_id))) {
    companyOptions.unshift({ value: String(draft.company_id), label: order?.company_name || `Công ty #${draft.company_id}`, hint: '' })
  }
  const approvers = pick?.approvers ?? []
  const approverOptions = approvers.map((a) => ({ value: String(a.user_id), label: a.name, hint: describeApproverLimit(a.max_amount) }))
  if (draft.approver_user_id && !approverOptions.some((o) => o.value === String(draft.approver_user_id))) {
    approverOptions.unshift({ value: String(draft.approver_user_id), label: order?.approver_name || `#${draft.approver_user_id}`, hint: '' })
  }
  const approver = approvers.find((a) => a.user_id === draft.approver_user_id)
  const overLimit = !!approver && exceedsApproverLimit(amount, approver.max_amount)

  return (
    <SalesOrderCard title="Thông tin chung">
      <Field label="Mã đơn đặt hàng" locked hint={!order ? 'Chữ công ty đặt hàng + TP + ngày yêu cầu (ddmmyy) + số thứ tự trong ngày.' : undefined}>
        <ReadOnlyValue>{order?.code || '— (tự sinh khi lưu)'}</ReadOnlyValue>
      </Field>
      <Field label="Ngày yêu cầu" htmlFor="so-order_date" required={editable ? 'Bắt buộc' : undefined}>
        <DraftDateInput field="order_date" draft={draft} editable={editable} onChange={onChange} clearable={false} />
      </Field>

      <Field label="Nhân sự YC" locked>
        <ReadOnlyValue>{requester}</ReadOnlyValue>
      </Field>
      <Field label="Bộ phận YC" locked>
        <ReadOnlyValue>{department}</ReadOnlyValue>
      </Field>

      <Field label="Trưởng bộ phận" locked>
        <ReadOnlyValue>{head}</ReadOnlyValue>
      </Field>
      <Field label="Người phê duyệt" htmlFor="so-approver" required={editable ? 'Bắt buộc trước khi trình duyệt' : undefined}>
        {editable ? (
          <SearchSelect
            id="so-approver"
            value={draft.approver_user_id ? String(draft.approver_user_id) : ''}
            options={approverOptions}
            placeholder={order ? 'Chọn người phê duyệt…' : 'Mặc định trưởng bộ phận của người lập'}
            onChange={(v) => onChange({ approver_user_id: v ? Number(v) : 0 })}
          />
        ) : (
          <ReadOnlyValue>{order?.approver_name}</ReadOnlyValue>
        )}
        {overLimit && approver && (
          <p className="text-xs text-destructive">
            {describeApproverLimit(approver.max_amount)} — đơn {formatMoney(amount)} vượt hạn mức, chọn người duyệt khác
          </p>
        )}
      </Field>

      <Field
        label="Công ty đặt hàng"
        htmlFor="so-company"
        required={editable ? 'Bắt buộc trước khi trình duyệt' : undefined}
        hint={editable ? 'Chi phí sản xuất xuất hóa đơn về công ty này; quyết chữ đầu mã đơn.' : undefined}
      >
        {editable ? (
          <SearchSelect
            id="so-company"
            value={companyId ? String(companyId) : ''}
            options={companyOptions}
            placeholder="Mặc định công ty của người lập"
            onChange={(v) => onChange({ company_id: v ? Number(v) : 0 })}
          />
        ) : (
          <ReadOnlyValue>{order?.company_name}</ReadOnlyValue>
        )}
      </Field>
      <Field label="Tên khách hàng" htmlFor="so-customer" required={editable ? 'Bắt buộc' : undefined}>
        {editable ? (
          <CustomerPicker id="so-customer" value={draft.customer_id} label={draft.customer_name} onPick={onPickCustomer} />
        ) : (
          <ReadOnlyValue>{draft.customer_name}</ReadOnlyValue>
        )}
      </Field>

      <Field
        label="Ngày sẵn kho NCC"
        htmlFor="so-production_due"
        required={editable ? 'Bắt buộc trước khi gửi yêu cầu sản xuất' : undefined}
        hint={editable ? 'Ngày NCC phải sản xuất xong, không phải ngày nhận hàng.' : undefined}
      >
        <DraftDateInput field="production_due" draft={draft} editable={editable} onChange={onChange} />
      </Field>
      <Field label="Tùy chọn đơn">
        <label
          className="flex h-9 cursor-pointer items-center gap-2 text-sm text-destructive"
          title={
            scheduleUrgent
              ? `Tự tick: SX ${days} ngày, ít hơn ${standardDays} ngày quy định của mã hàng`
              : 'Tick tay khi cần sản xuất gấp'
          }
        >
          <Checkbox
            id="so-is_urgent"
            checked={urgentChecked}
            disabled={!editable || scheduleUrgent}
            onCheckedChange={(checked) => onChange({ is_urgent: checked === true })}
          />
          Đơn gấp
        </label>
      </Field>
    </SalesOrderCard>
  )
}
