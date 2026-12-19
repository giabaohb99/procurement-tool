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
import { cn } from '@/shared/utils/cn'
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

  //  Bảng gọn: mỗi phạm vi MỘT hàng, tiêu đề cột hiện một lần ở trên (khổ rộng). Khổ hẹp mỗi hàng thành một thẻ,
  //  nhãn nhỏ hiện lại trong từng ô. Cùng lưới cột cho tiêu đề và hàng để các ô thẳng hàng.
  const gridCols = 'sm:grid-cols-[9.5rem_minmax(0,1fr)_minmax(0,1fr)_2rem]'

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="gap-0 rounded-xl p-0 sm:max-w-3xl">
        <DialogHeader className="gap-1 border-b px-4 py-4 pr-12 text-left sm:px-6 sm:pr-12">
          <DialogTitle className="flex flex-wrap items-center gap-2">
            Sửa phạm vi áp dụng
            <span className="rounded-md bg-muted px-2 py-1 text-xs font-medium text-muted-foreground">
              Hồ sơ số {record.record_no}
            </span>
          </DialogTitle>
          <DialogDescription>
            Mỗi dòng một đối tượng. Bỏ hết các dòng để áp dụng cho mọi mã mang tên này.
          </DialogDescription>
        </DialogHeader>
        <div className="px-4 py-4 sm:px-6">
          {rows.length === 0 ? (
            <p className="rounded-lg border border-dashed py-8 text-center text-sm text-muted-foreground">
              Không giới hạn: hồ sơ áp dụng cho mọi mã mang tên này.
            </p>
          ) : (
            <div
              aria-hidden
              className={cn(
                'mb-1.5 hidden gap-x-3 px-0.5 text-xs font-medium text-muted-foreground sm:grid',
                gridCols,
              )}
            >
              <span>Loại</span>
              <span>Đối tượng áp dụng</span>
              <span>Ghi chú</span>
            </div>
          )}
          <ul className="space-y-2.5 sm:space-y-2">
            {rows.map((row, i) => {
              const multi = scopeKindOf(row) === 'multi'
              const kind = row.kind
              const locked = kind !== '' && !allowed[kind]
              return (
                <li
                  key={row.uid}
                  className="relative rounded-lg border p-3 sm:border-0 sm:p-0"
                  ref={(node) => {
                    if (!node || addedRow.current !== row.uid) return
                    addedRow.current = null
                    node.scrollIntoView?.({ block: 'nearest' })
                    node
                      .querySelector<HTMLElement>('[role="combobox"]')
                      ?.focus({ preventScroll: true })
                  }}
                >
                  <div className={cn('grid gap-x-3 gap-y-2 sm:items-start', gridCols)}>
                    <ScopeCell label="Loại" className="max-sm:pr-10">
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
                    </ScopeCell>
                    <ScopeCell label="Đối tượng áp dụng" className="space-y-2">
                      {kind === '' ? (
                        //  Chưa chọn loại thì chưa biết tra danh mục nào: chỉ là chữ nhắc, không phải ô nhập bị khóa.
                        <p className="flex h-8 items-center rounded-md border border-dashed px-3 text-sm text-muted-foreground">
                          Chọn loại trước
                        </p>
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
                      {kind === 'supplier' && (
                        <div className="flex items-center gap-2">
                          <span className="shrink-0 text-xs text-muted-foreground">Quan hệ</span>
                          <BomOptionSelect
                            ariaLabel={`Quan hệ của dòng ${i + 1}`}
                            value={row.relation_type}
                            options={LEGAL_RELATION}
                            onChange={(v) => patchRow(row.uid, (r) => ({ ...r, relation_type: v }))}
                          />
                        </div>
                      )}
                    </ScopeCell>
                    <ScopeCell label="Ghi chú">
                      <Input
                        disabled={locked}
                        aria-label={`Ghi chú dòng ${i + 1}`}
                        maxLength={255}
                        placeholder="Ghi chú"
                        value={row.note}
                        onChange={(e) => patchRow(row.uid, (r) => ({ ...r, note: e.target.value }))}
                        onKeyDown={blockEnter}
                        className="h-8"
                      />
                    </ScopeCell>
                    {/*  Khổ hẹp nút bỏ nằm góc phải trên của thẻ; khổ rộng là cột cuối của hàng. */}
                    <div className="flex justify-end max-sm:absolute max-sm:top-2 max-sm:right-2">
                      {!locked && (
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="size-8 text-muted-foreground hover:bg-destructive/10 hover:text-destructive"
                          disabled={setScopes.isPending}
                          aria-label={`Bỏ dòng ${i + 1}`}
                          title="Bỏ dòng"
                          onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}
                        >
                          <Trash2 className="size-4" />
                        </Button>
                      )}
                    </div>
                  </div>
                  {multi && (
                    <p role="alert" className="mt-1.5 text-xs text-destructive">
                      Dòng này đang có hơn một loại. Chọn lại loại để giữ đúng một.
                    </p>
                  )}
                  {locked && (
                    <p className="mt-1.5 text-xs text-muted-foreground">
                      Không đủ quyền đọc danh mục nguồn nên chỉ xem. Dòng được giữ nguyên khi lưu.
                    </p>
                  )}
                </li>
              )
            })}
          </ul>
        </div>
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

/** Một ô của hàng phạm vi. Nhãn chỉ hiện ở khổ hẹp (khổ rộng đã có tiêu đề cột); tên trợ năng nằm ở `aria-label` của ô nhập. */
function ScopeCell({
  label,
  className,
  children,
}: {
  label: string
  className?: string
  children: React.ReactNode
}) {
  return (
    <div className={cn('min-w-0 space-y-1', className)}>
      <span className="block text-xs font-medium text-muted-foreground sm:hidden">{label}</span>
      {children}
    </div>
  )
}
