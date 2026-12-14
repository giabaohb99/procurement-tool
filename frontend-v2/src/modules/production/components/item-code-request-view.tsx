import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_CODE_REQUEST_REASON, labelOf } from '@/shared/constants/statuses'
import { Card } from '@/shared/ui/card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SectionHeading } from '@/shared/ui/section-heading'
import { formatDateTime } from '@/shared/utils/format-date'
import { useCodeTypeAttributes } from '../hooks/use-item-master'
import type { ItemCodeRequest } from '../types/item-code-request'
import { describeAttributeValue } from '../utils/describe-attribute-value'

function Field({ label, children, wide = false }: { label: string; children: string; wide?: boolean }) {
  return (
    <div className={wide ? 'space-y-1.5 md:col-span-2' : 'space-y-1.5'}>
      <Label>{label}</Label>
      <ReadOnlyValue>{children}</ReadOnlyValue>
    </div>
  )
}

/** Phiếu khai mã mới ở chế độ chỉ xem (đã gửi duyệt, hoặc người xem không phải người khai). */
export function ItemCodeRequestView({ row }: { row: ItemCodeRequest }) {
  const { data: typeAttrs } = useCodeTypeAttributes(row.code_type_id)
  const values = new Map((row.attributes ?? []).map((a) => [a.attribute_id, a.value]))
  const fields = typeAttrs?.items ?? []

  return (
    <div className="space-y-5">
      <Card className="gap-4 p-5">
        <SectionHeading>Thông tin mã đề xuất</SectionHeading>
        <div className="grid gap-4 md:grid-cols-2">
          <Field label="Loại mã">{`${row.code_type_code ?? ''} — ${row.code_type_name ?? ''}`}</Field>
          <Field label="Mã hệ gợi ý">{row.proposed_code || '—'}</Field>
          <Field label="Tên đề xuất" wide>
            {row.name}
          </Field>
          <Field label="Tên trên hóa đơn" wide>
            {row.invoice_name || '—'}
          </Field>
          <Field label="Đơn vị tính">{row.unit || '—'}</Field>
          <Field label="Mã HH">{row.hh_code || '—'}</Field>
          <Field label="Lý do cần mã mới">{labelOf(ITEM_CODE_REQUEST_REASON, String(row.reason_kind))}</Field>
          <Field label="Người khai">{`${row.requester_name ?? ''} · ${formatDateTime(row.created_at)}`}</Field>
          <Field label="Ghi chú" wide>
            {row.note || '—'}
          </Field>
          {row.misa_code && (
            <div className="space-y-1.5">
              <Label>Mã MISA (đã kích hoạt)</Label>
              <ReadOnlyValue>
                {row.product_id ? (
                  <Link className="text-primary hover:underline" to={appRoutes.production.productDetail(row.product_id)}>
                    {row.misa_code}
                  </Link>
                ) : (
                  row.misa_code
                )}
              </ReadOnlyValue>
            </div>
          )}
        </div>
      </Card>

      <Card className="gap-4 p-5">
        <SectionHeading>Thuộc tính theo loại mã</SectionHeading>
        {fields.length === 0 ? (
          <p className="text-sm text-muted-foreground">Loại mã này chưa khai thuộc tính nào.</p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {fields.map((f) => (
              <Field key={f.attribute_id} label={f.unit_label ? `${f.name} (${f.unit_label})` : f.name}>
                {describeAttributeValue(f, values.get(f.attribute_id)) || '—'}
              </Field>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
