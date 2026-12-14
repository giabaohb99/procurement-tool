import { UserRound } from 'lucide-react'

import { Card } from '@/shared/ui/card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import type { StockDocPickOptions } from '../types/stock-doc'

/** Ô người dùng chọn / gõ được trong khối người yêu cầu. */
export type RequesterFields = {
  companyId: number
  headId: number
  approverUserId: number
  content: string
}

interface StockDocRequesterCardProps {
  /** Người lập đã chụp (phiếu có sẵn) hoặc của tài khoản đang đăng nhập (phiếu mới) — luôn chỉ xem. */
  requester: { name: string; department: string; position: string }
  value: RequesterFields
  /** Tên hiển thị khi chỉ xem (phiếu không sửa được). */
  display: { company: string; head: string; approver: string }
  options?: StockDocPickOptions
  editable: boolean
  onChange: (patch: Partial<RequesterFields>) => void
}

/**
 * Khối 1 của phiếu kho (chốt 01/12/2026, đủ ô như YCMH `/purchase-requests/new`): Nhân sự YC, Bộ phận YC, Chức vụ lấy theo tài
 * khoản và khóa cứng; Trưởng bộ phận / Người liên hệ chọn trong nhân sự của bộ phận (mặc định trưởng phòng); Trưởng phòng phê
 * duyệt chọn trong danh sách người có quyền duyệt phiếu kho; Công ty sở hữu chọn theo danh mục Công ty; Nội dung.
 */
export function StockDocRequesterCard({ requester, value, display, options, editable, onChange }: StockDocRequesterCardProps) {
  const companyOptions = (options?.companies ?? []).map((c) => ({ value: String(c.id), label: `${c.code} — ${c.name}` }))
  const headOptions = (options?.heads ?? []).map((h) => ({
    value: String(h.id),
    label: h.position ? `${h.name} · ${h.position}` : h.name,
  }))
  const approverOptions = (options?.approvers ?? []).map((a) => ({
    value: String(a.user_id),
    label: a.name,
    hint: a.roles.map((r) => `${r.role} · ${r.scope_label}`).join('; '),
  }))
  return (
    <Card className="gap-4 p-5 pb-4">
      <div className="-mx-5 -mt-1 flex items-center gap-2 border-b px-5 pb-3 font-medium">
        <UserRound className="size-4 text-primary" />
        Người yêu cầu và phê duyệt
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-1.5">
          <Label>Nhân sự YC</Label>
          <ReadOnlyValue>{requester.name || '—'}</ReadOnlyValue>
        </div>
        <div className="space-y-1.5">
          <Label>Bộ phận YC</Label>
          <ReadOnlyValue>{requester.department || '—'}</ReadOnlyValue>
        </div>
        <div className="space-y-1.5">
          <Label>Chức vụ</Label>
          <ReadOnlyValue>{requester.position || '—'}</ReadOnlyValue>
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="sd-head">Trưởng bộ phận (TBP) / Người liên hệ</Label>
          {editable ? (
            <SearchSelect
              id="sd-head"
              value={value.headId ? String(value.headId) : ''}
              options={headOptions}
              clearable
              placeholder="Chọn trưởng bộ phận…"
              onChange={(v) => onChange({ headId: v ? Number(v) : 0 })}
            />
          ) : (
            <ReadOnlyValue>{display.head || '—'}</ReadOnlyValue>
          )}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="sd-approver" className="flex items-center gap-1">
            Trưởng phòng phê duyệt {editable && <RequiredMark />}
          </Label>
          {editable ? (
            <SearchSelect
              id="sd-approver"
              value={value.approverUserId ? String(value.approverUserId) : ''}
              options={approverOptions}
              placeholder="Chọn người duyệt…"
              emptyMessage="Chưa ai được giao quyền duyệt phiếu kho"
              onChange={(v) => onChange({ approverUserId: v ? Number(v) : 0 })}
            />
          ) : (
            <ReadOnlyValue>{display.approver || '—'}</ReadOnlyValue>
          )}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="sd-company" className="flex items-center gap-1">
            Công ty sở hữu {editable && <RequiredMark />}
          </Label>
          {editable ? (
            <SearchSelect
              id="sd-company"
              value={value.companyId ? String(value.companyId) : ''}
              options={companyOptions}
              placeholder="Chọn công ty…"
              onChange={(v) => onChange({ companyId: v ? Number(v) : 0 })}
            />
          ) : (
            <ReadOnlyValue>{display.company || '—'}</ReadOnlyValue>
          )}
        </div>
        <div className="space-y-1.5 md:col-span-2">
          <Label htmlFor="sd-content">Nội dung</Label>
          {editable ? (
            <Textarea
              id="sd-content"
              rows={2}
              maxLength={500}
              value={value.content}
              onChange={(e) => onChange({ content: e.target.value })}
            />
          ) : (
            <ReadOnlyValue multiline>{value.content || '—'}</ReadOnlyValue>
          )}
        </div>
      </div>
    </Card>
  )
}
