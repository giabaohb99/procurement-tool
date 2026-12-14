import type { ReactNode } from 'react'

import { PAYMENT_TERM, SALES_ORDER_TYPE } from '@/shared/constants/statuses'
import { Card } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDate } from '@/shared/utils/format-date'
import { formatUnitPrice } from '@/shared/utils/format-money'
import type { CustomerContact } from '../types/customer'
import type { SalesOrder, SalesOrderDraft } from '../types/sales-order'

interface SalesOrderDetailFormProps {
  order?: SalesOrder
  draft: SalesOrderDraft
  editable: boolean
  /** Liên hệ của khách đang chọn — có thì cho đổi người liên hệ. */
  contacts?: CustomerContact[]
  onChange: (patch: Partial<SalesOrderDraft>) => void
}

function Field({ label, htmlFor, hint, children, wide }: { label: ReactNode; htmlFor?: string; hint?: string; children: ReactNode; wide?: boolean }) {
  return (
    <div className={wide ? 'space-y-1.5 md:col-span-2' : 'space-y-1.5'}>
      <Label htmlFor={htmlFor} className="flex items-center gap-1">
        {label}
      </Label>
      {children}
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
    </div>
  )
}

/**
 * Tab "Thông tin khác" của trang đơn (ảnh MISA B3): tiền tệ, diễn giải, loại đơn, hạn giao, điều khoản thanh toán, số PO của
 * khách, người liên hệ / nhận hàng. Các trường của sổ đặt hàng KD (ngày yêu cầu, ngày sẵn kho NCC, công ty bán, người duyệt…)
 * nằm ở thẻ Thông tin chung (`sales-order-general-card.tsx`, 10/12/2026).
 */
export function SalesOrderDetailForm({ order, draft, editable, contacts, onChange }: SalesOrderDetailFormProps) {
  const contactOptions = (contacts ?? []).map((c) => ({ value: String(c.id ?? 0), label: c.name, hint: c.position }))
  const isForeign = (draft.currency || 'VND').toUpperCase() !== 'VND'

  const text = (key: 'description' | 'customer_po' | 'external_ref' | 'product_category' | 'receiver_name' | 'receiver_phone' | 'delivery_address' | 'currency', max: number) =>
    editable ? (
      <Input id={`so-${key}`} maxLength={max} value={draft[key]} onChange={(e) => onChange({ [key]: e.target.value })} />
    ) : (
      <ReadOnlyValue>{draft[key]}</ReadOnlyValue>
    )
  const date = (key: 'delivery_due', clearable: boolean) =>
    editable ? (
      <DatePicker
        id={`so-${key}`}
        value={draft[key] ?? ''}
        clearable={clearable}
        onChange={(v) => onChange({ [key]: v || (clearable ? null : draft[key]) })}
      />
    ) : (
      <ReadOnlyValue>{formatDate(draft[key])}</ReadOnlyValue>
    )

  return (
    <Card className="gap-4 p-5">
      <SectionHeading>Thông tin tiền tệ</SectionHeading>
      <div className="grid gap-4 md:grid-cols-3">
        <Field label="Loại tiền" htmlFor="so-currency">
          {text('currency', 10)}
        </Field>
        <Field label="Tỷ giá" htmlFor="so-rate" hint={isForeign ? 'Giá trị VND = giá trị nguyên tệ × tỷ giá.' : undefined}>
          {editable ? (
            <NumberInput id="so-rate" value={draft.exchange_rate} maxDecimals={4} onChange={(v) => onChange({ exchange_rate: v })} />
          ) : (
            <ReadOnlyValue>{formatUnitPrice(draft.exchange_rate)}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Giá trị nguyên tệ">
          <ReadOnlyValue>{order ? formatUnitPrice(order.amount_fc) : 'Tính khi lưu'}</ReadOnlyValue>
        </Field>
      </div>

      <SectionHeading className="mt-2">Thông tin khác</SectionHeading>
      <div className="grid gap-4 md:grid-cols-2">
        <Field label="Diễn giải" htmlFor="so-description" wide>
          {text('description', 500)}
        </Field>
        <Field label="Loại đơn hàng">
          {editable ? (
            <Select value={String(draft.order_type)} onValueChange={(v) => onChange({ order_type: Number(v) })}>
              <SelectTrigger className="w-full" aria-label="Loại đơn hàng">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {SALES_ORDER_TYPE.map((o) => (
                  <SelectItem key={o.value} value={o.value}>
                    {o.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          ) : (
            <ReadOnlyValue>{order?.order_type_label}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Hạn giao hàng" htmlFor="so-delivery_due">
          {date('delivery_due', true)}
        </Field>
        <Field label="Điều khoản thanh toán">
          {editable ? (
            <Select value={String(draft.payment_term)} onValueChange={(v) => onChange({ payment_term: Number(v) })}>
              <SelectTrigger className="w-full" aria-label="Điều khoản thanh toán">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {PAYMENT_TERM.map((o) => (
                  <SelectItem key={o.value} value={o.value}>
                    {o.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          ) : (
            <ReadOnlyValue>{order?.payment_term_label}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Số ngày được nợ" htmlFor="so-payment-days">
          {editable ? (
            <NumberInput
              id="so-payment-days"
              value={draft.payment_days}
              decimals={false}
              max={3650}
              onChange={(v) => onChange({ payment_days: v })}
            />
          ) : (
            <ReadOnlyValue>{String(draft.payment_days)}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Số PO của khách" htmlFor="so-customer_po">
          {text('customer_po', 100)}
        </Field>
        <Field label="Số ĐĐH hệ thống khác" htmlFor="so-external_ref">
          {text('external_ref', 100)}
        </Field>
        <Field label="Loại hàng hóa" htmlFor="so-product_category">
          {text('product_category', 100)}
        </Field>
        <Field label="Người liên hệ" htmlFor="so-contact">
          {editable && contactOptions.length > 0 ? (
            <SearchSelect
              id="so-contact"
              value={draft.contact_id ? String(draft.contact_id) : ''}
              options={contactOptions}
              placeholder="Chọn người liên hệ…"
              clearable
              onChange={(v) => {
                const c = contacts?.find((x) => String(x.id) === v)
                onChange({ contact_id: c?.id ?? 0, contact_name: c?.name ?? '' })
              }}
            />
          ) : (
            <ReadOnlyValue>{draft.contact_name}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Người phụ trách">
          <ReadOnlyValue>{order ? order.owner_name : 'Người lập đơn'}</ReadOnlyValue>
        </Field>
        <Field label="Người nhận hàng" htmlFor="so-receiver_name">
          {text('receiver_name', 255)}
        </Field>
        <Field label="Điện thoại người nhận" htmlFor="so-receiver_phone">
          {text('receiver_phone', 30)}
        </Field>
        <Field label="Địa chỉ giao hàng" htmlFor="so-delivery_address" wide>
          {text('delivery_address', 500)}
        </Field>
        {order && (
          <>
            <Field label="Người lập">
              <ReadOnlyValue>{order.requester || order.created_by_name}</ReadOnlyValue>
            </Field>
            <Field label="Bộ phận">
              <ReadOnlyValue>{order.department_name}</ReadOnlyValue>
            </Field>
          </>
        )}
      </div>
    </Card>
  )
}
