import { Plus, Trash2 } from 'lucide-react'
import { useMemo, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_RELATION } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalRecord } from '../types/legal'
import {
  buildScopeItems, clearScopeTarget, emptyScopeRow, MAX_SCOPE_ROWS, rowsFromScopes, SCOPE_KIND_LABEL, scopeKindOf, withScopeRef,
  type ScopeKind, type ScopeRow,
} from '../utils/legal-scope-row'
import { BomOptionSelect } from './bom-option-select'
import { LegalRefPicker } from './legal-ref-picker'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

/**
 * Hộp *Sửa phạm vi* (phase 03 mục 3.5): mỗi dòng ĐÚNG MỘT loại (thương hiệu, công ty, nơi gia công, mã); quan hệ chỉ cho nơi gia công.
 * Sửa cả bộ rồi `PUT .../scopes`. Phạm vi RỖNG nghĩa là *Không giới hạn*: hộp nói rõ khi bỏ hết dòng. Loại nào người xem thiếu quyền đọc
 * danh mục nguồn thì KHÔNG có trong ô chọn loại; dòng cũ loại đó hiện chỉ xem (không mất khi lưu). Dòng sai bị chặn trước khi gửi.
 */
export function LegalScopesDialog({ record, onClose }: { record: LegalRecord; onClose: () => void }) {
  const once = useSingleFlight()
  const { can } = usePermission()
  const { setScopes } = useLegalMutations()
  const [rows, setRows] = useState<ScopeRow[]>(() => rowsFromScopes(record.scopes))
  const allowed = useMemo<Record<ScopeKind, boolean>>(
    () => ({ brand: can('product', 'read'), company: can('company', 'read'), supplier: true, product: can('product', 'read') }),
    [can],
  )
  const kinds = (Object.keys(SCOPE_KIND_LABEL) as ScopeKind[]).filter((k) => allowed[k])
  const patchRow = (uid: string, next: (r: ScopeRow) => ScopeRow) => setRows((list) => list.map((r) => (r.uid === uid ? next(r) : r)))

  const submit = () =>
    once(async () => {
      const { items, error } = buildScopeItems(rows)
      if (error) return void toast.error(error)
      try {
        await setScopes.mutateAsync({ id: record.id, items })
        toast.success('Đã lưu phạm vi')
        onClose()
      } catch (err) {
        toast.error(extractErrorMessage(err))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-3xl">
        <DialogHeader>
          <DialogTitle>Sửa phạm vi áp dụng · hồ sơ số {record.record_no}</DialogTitle>
          <DialogDescription>Hồ sơ chỉ áp dụng cho những thương hiệu, công ty, nơi gia công, mã dưới đây. Để trống là không giới hạn.</DialogDescription>
        </DialogHeader>
        {rows.length === 0 && <p className="py-3 text-center text-sm text-muted-foreground">Không giới hạn: hồ sơ áp dụng cho mọi mã mang tên này.</p>}
        <ul className="space-y-3">
          {rows.map((row, i) => {
            const multi = scopeKindOf(row) === 'multi'
            const kind = row.kind
            const locked = kind !== '' && !allowed[kind]
            return (
              <li key={row.uid} className="grid gap-2 rounded-md border p-3 md:grid-cols-[10rem_1fr_11rem_auto]">
                <Select value={kind} disabled={locked} onValueChange={(v) => patchRow(row.uid, (r) => clearScopeTarget(r, v as ScopeKind))}>
                  <SelectTrigger size="sm" aria-label={`Loại của dòng ${i + 1}`} className="w-full">
                    <SelectValue placeholder="Chọn loại" />
                  </SelectTrigger>
                  <SelectContent>
                    {kinds.map((k) => <SelectItem key={k} value={k}>{SCOPE_KIND_LABEL[k]}</SelectItem>)}
                  </SelectContent>
                </Select>
                {kind === '' ? <span className="self-center text-xs text-muted-foreground">Chọn loại trước</span> : (
                  <LegalRefPicker kind={kind} ariaLabel={`Đối tượng của dòng ${i + 1}`} disabled={locked} value={row[`${kind}_id` as const]} currentLabel={row.label} onPick={(id, label) => patchRow(row.uid, (r) => withScopeRef(r, kind, id, label))} />
                )}
                {kind === 'supplier' ? (
                  <BomOptionSelect ariaLabel={`Quan hệ của dòng ${i + 1}`} value={row.relation_type} options={LEGAL_RELATION} onChange={(v) => patchRow(row.uid, (r) => ({ ...r, relation_type: v }))} />
                ) : <span />}
                <Button type="button" variant="ghost" size="icon" aria-label={`Bỏ dòng ${i + 1}`} onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}>
                  <Trash2 className="size-4" />
                </Button>
                <Input aria-label={`Ghi chú dòng ${i + 1}`} maxLength={255} placeholder="Ghi chú" value={row.note} onChange={(e) => patchRow(row.uid, (r) => ({ ...r, note: e.target.value }))} onKeyDown={blockEnter} className="h-8 md:col-span-4" />
                {multi && <p role="alert" className="text-xs text-destructive md:col-span-4">Dòng này đang có hơn một loại. Chọn lại loại để giữ đúng một.</p>}
                {locked && <p className="text-xs text-muted-foreground md:col-span-4">Không đủ quyền đọc danh mục nguồn nên chỉ xem; dòng được giữ nguyên khi lưu.</p>}
              </li>
            )
          })}
        </ul>
        <Button type="button" variant="outline" size="sm" className="w-fit" disabled={rows.length >= MAX_SCOPE_ROWS} onClick={() => setRows((list) => [...list, emptyScopeRow()])}>
          <Plus className="size-4" />
          Thêm dòng phạm vi
        </Button>
        <DialogFooter className="sticky bottom-0 bg-background pt-2 pr-16 sm:pr-20">
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={setScopes.isPending} onClick={() => void submit()}>Lưu phạm vi</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
