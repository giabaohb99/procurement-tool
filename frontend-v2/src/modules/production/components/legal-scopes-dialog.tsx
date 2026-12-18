import { Plus, Trash2 } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_RELATION } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalRecord } from '../types/legal'
import {
  buildScopeItems,
  clearScopeTarget,
  emptyScopeRow,
  MAX_SCOPE_ROWS,
  rowsFromScopes,
  SCOPE_KIND_LABEL,
  scopeKindOf,
  withScopeRef,
  type ScopeKind,
  type ScopeRow,
} from '../utils/legal-scope-row'
import { BomOptionSelect } from './bom-option-select'
import { LegalRefPicker } from './legal-ref-picker'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

/**
 * Hộp *Sửa phạm vi* (phase 03 mục 3.5): mỗi dòng ĐÚNG MỘT loại (thương hiệu, công ty, nơi gia công, mã); quan hệ chỉ cho nơi gia công.
 * Sửa cả bộ rồi `PUT .../scopes`. Phạm vi RỖNG nghĩa là *Không giới hạn*: hộp nói rõ khi bỏ hết dòng. Loại nào người xem thiếu quyền đọc
 * danh mục nguồn thì KHÔNG có trong ô chọn loại; dòng cũ loại đó hiện chỉ xem (không mất khi lưu). Dòng sai bị chặn trước khi gửi.
 */
export function LegalScopesDialog({
  record,
  onClose,
}: {
  record: LegalRecord
  onClose: () => void
}) {
  const once = useSingleFlight()
  const { can } = usePermission()
  const { setScopes } = useLegalMutations()
  const [rows, setRows] = useState<ScopeRow[]>(() => rowsFromScopes(record.scopes))
  const addedRow = useRef<string | null>(null)
  const allowed = useMemo<Record<ScopeKind, boolean>>(
    () => ({
      brand: can('product', 'read'),
      company: can('company', 'read'),
      supplier: true,
      product: can('product', 'read'),
    }),
    [can],
  )
  const kinds = (Object.keys(SCOPE_KIND_LABEL) as ScopeKind[]).filter((k) => allowed[k])
  const patchRow = (uid: string, next: (r: ScopeRow) => ScopeRow) =>
    setRows((list) => list.map((r) => (r.uid === uid ? next(r) : r)))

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
      <DialogContent className="gap-0 rounded-xl p-0 sm:max-w-3xl">
        <DialogHeader className="gap-1 border-b px-4 py-5 pr-12 text-left sm:px-6 sm:pr-12">
          <DialogTitle className="flex flex-wrap items-center gap-2">
            Sửa phạm vi áp dụng
            <span className="rounded-md bg-muted px-2 py-1 text-xs font-medium text-muted-foreground">
              Hồ sơ số {record.record_no}
            </span>
          </DialogTitle>
          <DialogDescription>
            Chọn một đối tượng cho mỗi dòng. Bỏ hết các dòng để áp dụng cho mọi mã mang tên này.
          </DialogDescription>
        </DialogHeader>
        {rows.length === 0 && (
          <p className="px-4 py-9 text-center text-sm text-muted-foreground">
            Không giới hạn: hồ sơ áp dụng cho mọi mã mang tên này.
          </p>
        )}
        <ul className="divide-y px-4 sm:px-6">
          {rows.map((row, i) => {
            const multi = scopeKindOf(row) === 'multi'
            const kind = row.kind
            const locked = kind !== '' && !allowed[kind]
            return (
              <li
                key={row.uid}
                className="space-y-3 py-4 sm:py-5"
                ref={(node) => {
                  if (!node || addedRow.current !== row.uid) return
                  addedRow.current = null
                  node.scrollIntoView?.({ block: 'start' })
                  node
                    .querySelector<HTMLElement>('[role="combobox"]')
                    ?.focus({ preventScroll: true })
                }}
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-primary">Phạm vi {i + 1}</span>
                  {!locked && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      className="h-8 gap-1.5 px-2 text-xs text-destructive hover:bg-destructive/10 hover:text-destructive"
                      disabled={setScopes.isPending}
                      aria-label={`Bỏ dòng ${i + 1}`}
                      onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}
                    >
                      <Trash2 className="size-3.5" />
                      Bỏ dòng
                    </Button>
                  )}
                </div>
                <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
                  <div className="min-w-0 space-y-1.5">
                    <span className="block text-sm font-medium">Loại phạm vi</span>
                    <Select
                      value={kind}
                      disabled={locked}
                      onValueChange={(v) =>
                        patchRow(row.uid, (r) => clearScopeTarget(r, v as ScopeKind))
                      }
                    >
                      <SelectTrigger
                        size="sm"
                        aria-label={`Loại của dòng ${i + 1}`}
                        className="w-full"
                      >
                        <SelectValue placeholder="Chọn loại" />
                      </SelectTrigger>
                      <SelectContent>
                        {kinds.map((k) => (
                          <SelectItem key={k} value={k}>
                            {SCOPE_KIND_LABEL[k]}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="min-w-0 space-y-1.5">
                    <span className="block text-sm font-medium">
                      {kind === ''
                        ? 'Đối tượng áp dụng'
                        : kind === 'product'
                          ? 'Mã sản phẩm'
                          : SCOPE_KIND_LABEL[kind]}
                    </span>
                    {kind === '' ? (
                      <Input
                        disabled
                        placeholder="Chọn loại phạm vi trước"
                        aria-label={`Đối tượng của dòng ${i + 1}`}
                        className="h-8"
                      />
                    ) : (
                      <LegalRefPicker
                        key={kind}
                        kind={kind}
                        placeholder={
                          kind === 'product'
                            ? 'Tìm mã sản phẩm'
                            : `Tìm ${SCOPE_KIND_LABEL[kind].toLowerCase()}`
                        }
                        ariaLabel={`Đối tượng của dòng ${i + 1}`}
                        disabled={locked}
                        value={row[`${kind}_id` as const]}
                        currentLabel={row.label}
                        onPick={(id, label) =>
                          patchRow(row.uid, (r) => withScopeRef(r, kind, id, label))
                        }
                      />
                    )}
                  </div>
                  {kind === 'supplier' && (
                    <div className="min-w-0 space-y-1.5">
                      <span className="block text-sm font-medium">Quan hệ</span>
                      <BomOptionSelect
                        ariaLabel={`Quan hệ của dòng ${i + 1}`}
                        value={row.relation_type}
                        options={LEGAL_RELATION}
                        onChange={(v) => patchRow(row.uid, (r) => ({ ...r, relation_type: v }))}
                      />
                    </div>
                  )}
                  <label
                    className={
                      kind === 'supplier'
                        ? 'min-w-0 space-y-1.5'
                        : 'min-w-0 space-y-1.5 sm:col-span-2'
                    }
                  >
                    <span className="block text-sm font-medium">Ghi chú</span>
                    <Input
                      disabled={locked}
                      aria-label={`Ghi chú dòng ${i + 1}`}
                      maxLength={255}
                      placeholder="Thêm ghi chú nếu có"
                      value={row.note}
                      onChange={(e) => patchRow(row.uid, (r) => ({ ...r, note: e.target.value }))}
                      onKeyDown={blockEnter}
                      className="h-8"
                    />
                  </label>
                </div>
                {multi && (
                  <p role="alert" className="text-xs text-destructive">
                    Dòng này đang có hơn một loại. Chọn lại loại để giữ đúng một.
                  </p>
                )}
                {locked && (
                  <p className="text-xs text-muted-foreground">
                    Không đủ quyền đọc danh mục nguồn nên chỉ xem. Dòng được giữ nguyên khi lưu.
                  </p>
                )}
              </li>
            )
          })}
        </ul>
        <DialogFooter className="sticky bottom-0 z-10 flex-row flex-wrap items-center justify-between rounded-b-xl border-t bg-background px-4 py-3 sm:justify-between sm:px-6">
          <Button
            type="button"
            variant="outline"
            className="max-sm:w-full"
            disabled={setScopes.isPending || rows.length >= MAX_SCOPE_ROWS}
            onClick={() => {
              const row = emptyScopeRow()
              addedRow.current = row.uid
              setRows((list) => [...list, row])
            }}
          >
            <Plus />
            Thêm dòng phạm vi
          </Button>
          <div className="flex gap-2 max-sm:w-full max-sm:[&>button]:flex-1">
            <Button type="button" variant="outline" onClick={onClose}>
              Hủy
            </Button>
            <Button type="button" disabled={setScopes.isPending} onClick={() => void submit()}>
              Lưu phạm vi
            </Button>
          </div>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
