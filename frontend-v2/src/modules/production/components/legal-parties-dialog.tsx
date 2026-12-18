import { Plus, Trash2, Users } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { LEGAL_PARTY_ROLE } from '@/shared/constants/statuses'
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
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { cn } from '@/shared/utils/cn'
import type { LegalRecord } from '../types/legal'
import {
  buildPartyItems,
  emptyPartyRow,
  MAX_PARTY_ROWS,
  rowsFromParties,
  type PartyRow,
} from '../utils/legal-party-row'
import { BomOptionSelect } from './bom-option-select'
import { LegalRefPicker } from './legal-ref-picker'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

/**
 * Hộp *Sửa các bên* của một hồ sơ (phase 03 mục 3.5): sửa CẢ BỘ rồi `PUT .../parties` (máy chủ so phần chênh theo `id`: dòng vắng mặt là xóa).
 * Mở hộp là dựng từ chi tiết vừa tải (cha dựng hộp khi mở); lưu xong cha tải lại chi tiết. Hộp không nằm trong `<form>` nào, Enter không lưu.
 * Mỗi bên có tên gõ tay HOẶC chọn công ty / nơi gia công (chọn mà để trống tên thì máy chủ chép tên theo).
 */
export function LegalPartiesDialog({
  record,
  onClose,
}: {
  record: LegalRecord
  onClose: () => void
}) {
  const once = useSingleFlight()
  const { setParties } = useLegalMutations()
  const [rows, setRows] = useState<PartyRow[]>(() => rowsFromParties(record.parties))
  const addedRow = useRef<string | null>(null)
  const removedCount = record.parties.filter(
    (party) => !rows.some((row) => row.id === party.id),
  ).length
  const patchRow = (uid: string, patch: Partial<PartyRow>) =>
    setRows((list) => list.map((r) => (r.uid === uid ? { ...r, ...patch } : r)))

  const submit = () =>
    once(async () => {
      const { items, error } = buildPartyItems(rows)
      if (error) return void toast.error(error)
      try {
        await setParties.mutateAsync({ id: record.id, items })
        toast.success('Đã lưu các bên')
        onClose()
      } catch (err) {
        toast.error(extractErrorMessage(err))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="gap-0 rounded-xl p-0 sm:max-w-3xl">
        <DialogHeader className="gap-1 border-b px-4 py-5 pr-12 text-left sm:px-6 sm:pr-12">
          <DialogTitle className="flex items-center gap-2">
            Sửa các bên
            <span className="rounded-md bg-muted px-2 py-1 text-xs font-medium text-muted-foreground">
              Hồ sơ số {record.record_no}
            </span>
          </DialogTitle>
          <DialogDescription>
            Nhập tên hoặc chọn công ty, nơi gia công có sẵn. Nếu để trống tên, hệ thống dùng tên đã
            chọn.
          </DialogDescription>
        </DialogHeader>
        {rows.length === 0 && (
          <div className="flex flex-col items-center gap-2 px-4 py-9 text-sm text-muted-foreground">
            <Users className="size-6" aria-hidden />
            Hồ sơ chưa có bên nào.
          </div>
        )}
        <ul className="divide-y px-4 sm:px-6">
          {rows.map((row, i) => (
            <li
              key={row.uid}
              className="space-y-3 py-4 sm:py-5"
              ref={(node) => {
                if (!node || addedRow.current !== row.uid) return
                addedRow.current = null
                node.scrollIntoView?.({ block: 'start' })
                node
                  .querySelector<HTMLInputElement>('input[aria-label^="Tên bên"]')
                  ?.focus({ preventScroll: true })
              }}
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-semibold text-primary">Bên {i + 1}</span>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="h-8 gap-1.5 px-2 text-xs text-destructive hover:bg-destructive/10 hover:text-destructive"
                  aria-label={`Bỏ bên ${i + 1}`}
                  onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}
                >
                  <Trash2 className="size-3.5" />
                  Bỏ bên
                </Button>
              </div>
              <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
                <Cell label="Vai trò">
                  <BomOptionSelect
                    ariaLabel={`Vai của bên ${i + 1}`}
                    value={row.party_role}
                    options={LEGAL_PARTY_ROLE}
                    onChange={(v) => patchRow(row.uid, { party_role: v })}
                  />
                </Cell>
                <Cell label="Tên bên">
                  <Input
                    aria-label={`Tên bên ${i + 1}`}
                    maxLength={255}
                    placeholder="Nhập tên bên tham gia"
                    value={row.party_name}
                    onChange={(e) => patchRow(row.uid, { party_name: e.target.value })}
                    onKeyDown={blockEnter}
                    className="h-8"
                  />
                </Cell>
                <Cell label="Công ty trong hệ thống">
                  <LegalRefPicker
                    kind="company"
                    placeholder="Tìm công ty"
                    ariaLabel={`Công ty của bên ${i + 1}`}
                    value={row.company_id}
                    currentLabel={row.label}
                    onPick={(id, label) =>
                      patchRow(row.uid, {
                        company_id: id,
                        label: id ? label : row.supplier_id ? row.label : '',
                      })
                    }
                  />
                </Cell>
                <Cell label="Nơi gia công">
                  <LegalRefPicker
                    kind="supplier"
                    placeholder="Tìm nơi gia công"
                    ariaLabel={`Nơi gia công của bên ${i + 1}`}
                    value={row.supplier_id}
                    currentLabel={row.label}
                    onPick={(id, label) =>
                      patchRow(row.uid, {
                        supplier_id: id,
                        label: id ? label : row.company_id ? row.label : '',
                      })
                    }
                  />
                </Cell>
                <Cell label="Ghi chú" className="sm:col-span-2">
                  <Input
                    aria-label={`Ghi chú bên ${i + 1}`}
                    maxLength={255}
                    placeholder="Thêm ghi chú nếu có"
                    value={row.note}
                    onChange={(e) => patchRow(row.uid, { note: e.target.value })}
                    onKeyDown={blockEnter}
                    className="h-8"
                  />
                </Cell>
              </div>
            </li>
          ))}
        </ul>
        <DialogFooter className="sticky bottom-0 z-10 flex-row flex-wrap items-center justify-between rounded-b-xl border-t bg-background px-4 py-3 sm:justify-between sm:px-6">
          <Button
            type="button"
            variant="outline"
            className="max-sm:w-full"
            disabled={setParties.isPending || rows.length >= MAX_PARTY_ROWS}
            onClick={() => {
              const row = emptyPartyRow()
              addedRow.current = row.uid
              setRows((list) => [...list, row])
            }}
          >
            <Plus />
            Thêm bên
          </Button>
          {removedCount > 0 && (
            <span role="status" className="text-xs text-destructive">
              Sẽ gỡ {removedCount} bên khi lưu
            </span>
          )}
          <div className="flex gap-2 max-sm:w-full max-sm:[&>button]:flex-1">
            <Button type="button" variant="outline" onClick={onClose}>
              Hủy
            </Button>
            <Button type="button" disabled={setParties.isPending} onClick={() => void submit()}>
              Lưu các bên
            </Button>
          </div>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

/** Một ô có nhãn nhỏ phía trên. Nhãn là chữ thường (không phải `<label>`): tên trợ năng của ô đã có `aria-label` kèm số thứ tự bên. */
function Cell({
  label,
  className,
  children,
}: {
  label: string
  className?: string
  children: React.ReactNode
}) {
  return (
    <div className={cn('min-w-0 space-y-1.5', className)}>
      <span className="block text-sm font-medium">{label}</span>
      {children}
    </div>
  )
}
