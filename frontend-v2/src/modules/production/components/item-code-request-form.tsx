import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { Save } from 'lucide-react'
import { toast } from 'sonner'

import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { ITEM_CODE_REQUEST_REASON, ITEM_CODE_RULE_CODE } from '@/shared/constants/statuses'
import { getCrudRootKey } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { ITEM_CODE_REQUEST_API, itemCodeRequestApi } from '../api/item-code-request-api'
import { useCodeTypeAttributes } from '../hooks/use-item-master'
import { useActiveCodeTypes } from '../hooks/use-item-code-requests'
import type { ItemCodeRequest, ItemCodeRequestInput } from '../types/item-code-request'
import type { AttributeValue } from '../types/item-master'
import { AttributeInput } from './attribute-input'

interface ItemCodeRequestFormProps {
  /** Không có = lập phiếu mới. Có = sửa phiếu nháp / bị trả lại (không đổi được loại mã). */
  initial?: ItemCodeRequest
}

function toValues(row?: ItemCodeRequest): Record<number, AttributeValue> {
  return Object.fromEntries((row?.attributes ?? []).map((a) => [a.attribute_id, a.value]))
}

/**
 * Biểu mẫu phiếu khai mã mới (kế hoạch 261128 P2). Lưu nháp chỉ kiểm kiểu giá trị; đủ thuộc tính bắt buộc và kiểm trùng
 * bộ định danh chạy lúc gửi duyệt ở máy chủ. Mã gợi ý do máy chủ tính sau mỗi lần lưu — chỉ để tham khảo, mã thật là mã
 * Kế toán tạo trên MISA (tạm chốt A2).
 */
export function ItemCodeRequestForm({ initial }: ItemCodeRequestFormProps) {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const savingRef = useRef(false)
  const [saving, setSaving] = useState(false)
  const [codeTypeId, setCodeTypeId] = useState(initial?.code_type_id ?? 0)
  const [name, setName] = useState(initial?.name ?? '')
  const [invoiceName, setInvoiceName] = useState(initial?.invoice_name ?? '')
  const [unit, setUnit] = useState(initial?.unit ?? '')
  const [hhCode, setHhCode] = useState(initial?.hh_code ?? '')
  const [reasonKind, setReasonKind] = useState(String(initial?.reason_kind ?? 1))
  const [note, setNote] = useState(initial?.note ?? '')
  const [values, setValues] = useState<Record<number, AttributeValue>>(() => toValues(initial))

  const { data: types } = useActiveCodeTypes()
  const { data: typeAttrs, isLoading: attrsLoading } = useCodeTypeAttributes(codeTypeId)
  const fields = (typeAttrs?.items ?? []).filter((f) => f.is_active)
  const currentType = types?.items.find((t) => t.id === codeTypeId)
  const needsHh = currentType?.code_rule === ITEM_CODE_RULE_CODE.HH_SUFFIX

  const save = async () => {
    if (savingRef.current) return
    if (!codeTypeId || !name.trim()) {
      toast.error('Chọn loại mã và nhập tên trước khi lưu')
      return
    }
    savingRef.current = true
    setSaving(true)
    const body: ItemCodeRequestInput = {
      code_type_id: codeTypeId,
      name: name.trim(),
      invoice_name: invoiceName.trim(),
      unit: unit.trim(),
      hh_code: hhCode.trim(),
      attributes: fields.map((f) => ({ attribute_id: f.attribute_id, value: values[f.attribute_id] ?? null })),
      reason_kind: Number(reasonKind),
      note: note.trim(),
    }
    try {
      if (initial) {
        const { code_type_id: _locked, ...patch } = body
        void _locked
        const saved = await itemCodeRequestApi.update(initial.id, patch)
        qc.setQueryData(queryKeys.production.itemCodeRequest(initial.id), saved)
        toast.success('Đã lưu phiếu')
      } else {
        const saved = await itemCodeRequestApi.create(body)
        toast.success(`Đã lập phiếu ${saved.code}`)
        navigate(appRoutes.production.itemCodeRequestDetail(saved.id), { replace: true })
      }
      void qc.invalidateQueries({ queryKey: getCrudRootKey(ITEM_CODE_REQUEST_API) })
    } catch {
      //  Câu lỗi của máy chủ đã được lớp gọi API báo.
    } finally {
      savingRef.current = false
      setSaving(false)
    }
  }

  return (
    <div className="space-y-5">
      <Card className="gap-4 p-5">
        <SectionHeading>Thông tin mã đề xuất</SectionHeading>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-1.5">
            <Label htmlFor="icr-type" className="flex items-center gap-1">
              Loại mã <RequiredMark />
            </Label>
            {initial ? (
              <ReadOnlyValue>
                {initial.code_type_code} — {initial.code_type_name}
              </ReadOnlyValue>
            ) : (
              <SearchSelect
                id="icr-type"
                value={codeTypeId ? String(codeTypeId) : ''}
                options={(types?.items ?? []).map((t) => ({ value: String(t.id), label: `${t.code} — ${t.name}` }))}
                placeholder="Chọn loại mã…"
                onChange={(v) => {
                  setCodeTypeId(v ? Number(v) : 0)
                  setValues({})
                }}
              />
            )}
          </div>
          <div className="space-y-1.5">
            <Label>Mã hệ gợi ý</Label>
            <ReadOnlyValue>{initial?.proposed_code || 'Hệ gợi ý sau khi lưu'}</ReadOnlyValue>
          </div>
          <div className="space-y-1.5 md:col-span-2">
            <Label htmlFor="icr-name" className="flex items-center gap-1">
              Tên đề xuất <RequiredMark />
            </Label>
            <Input id="icr-name" maxLength={255} value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="space-y-1.5 md:col-span-2">
            <Label htmlFor="icr-invoice">Tên trên hóa đơn</Label>
            <Input id="icr-invoice" maxLength={255} value={invoiceName} onChange={(e) => setInvoiceName(e.target.value)} />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="icr-unit">Đơn vị tính</Label>
            <Input id="icr-unit" maxLength={25} value={unit} onChange={(e) => setUnit(e.target.value)} />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="icr-hh" className="flex items-center gap-1">
              Mã HH {needsHh && <RequiredMark />}
            </Label>
            <Input id="icr-hh" maxLength={50} value={hhCode} onChange={(e) => setHhCode(e.target.value)} />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="icr-reason">Lý do cần mã mới</Label>
            <SearchSelect
              id="icr-reason"
              value={reasonKind}
              options={ITEM_CODE_REQUEST_REASON.map((o) => ({ value: o.value, label: o.label }))}
              onChange={(v) => setReasonKind(v || '1')}
            />
          </div>
          <div className="space-y-1.5 md:col-span-2">
            <Label htmlFor="icr-note">Ghi chú</Label>
            <Textarea id="icr-note" maxLength={500} rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
      </Card>

      <Card className="gap-4 p-5">
        <SectionHeading>Thuộc tính theo loại mã</SectionHeading>
        {!codeTypeId && <p className="text-sm text-muted-foreground">Chọn loại mã để hiện bộ thuộc tính.</p>}
        {codeTypeId > 0 && attrsLoading && <Skeleton className="h-24 w-full" />}
        {codeTypeId > 0 && !attrsLoading && fields.length === 0 && (
          <p className="text-sm text-muted-foreground">Loại mã này chưa khai thuộc tính nào.</p>
        )}
        {fields.length > 0 && (
          <div className="grid gap-4 md:grid-cols-2">
            {fields.map((f) => (
              <div key={f.attribute_id} className="space-y-1.5">
                <Label htmlFor={`attr-${f.attribute_id}`} className="flex items-center gap-1.5">
                  {f.name}
                  {f.unit_label && <span className="text-muted-foreground">({f.unit_label})</span>}
                  {f.is_required && <RequiredMark />}
                  {f.is_identity && (
                    <Badge variant="secondary" className="px-1.5 py-0 text-[10px]">
                      định danh
                    </Badge>
                  )}
                </Label>
                <AttributeInput
                  field={f}
                  value={values[f.attribute_id] ?? null}
                  onChange={(v) => setValues((prev) => ({ ...prev, [f.attribute_id]: v }))}
                />
              </div>
            ))}
          </div>
        )}
        <p className="text-xs text-muted-foreground">
          Lưu nháp không bắt buộc đủ thuộc tính. Lúc gửi duyệt, hệ kiểm đủ ô bắt buộc và kiểm trùng các ô định danh với mã
          đã có.
        </p>
      </Card>

      <div className="flex items-center gap-2">
        <Button type="button" onClick={() => void save()} disabled={saving}>
          <Save />
          {initial ? 'Lưu phiếu' : 'Lập phiếu nháp'}
        </Button>
      </div>
    </div>
  )
}
