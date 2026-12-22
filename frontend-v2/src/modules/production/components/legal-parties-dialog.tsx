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
import { Textarea } from '@/shared/ui/textarea'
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
import { LEGAL_DIALOG_LIST_FOOTER, LEGAL_DIALOG_ROW, LEGAL_DIALOG_ROW_TOP } from './legal-dialog-style'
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
        <DialogHeader className="gap-1.5 border-b px-4 py-4 pr-12 text-left sm:px-6 sm:pr-12">
          <DialogTitle>Sửa các bên · hồ sơ số {record.record_no}</DialogTitle>
          <DialogDescription>Gõ tên bên, hoặc chọn công ty, nơi gia công có sẵn để lấy tên theo.</DialogDescription>
        </DialogHeader>
        {rows.length === 0 && (
          <div className="flex flex-col items-center gap-2 px-4 pt-8 pb-4 text-sm text-muted-foreground">
            <Users className="size-6" aria-hidden />
            Hồ sơ chưa có bên nào.
          </div>
        )}
        <ul className="divide-y px-4 sm:px-6">
          {rows.map((row, i) => (
            <li
              key={row.uid}
              className="space-y-2 py-3 sm:space-y-3 sm:py-4"
              ref={(node) => {
                if (!node || addedRow.current !== row.uid) return
                addedRow.current = null
                node.scrollIntoView?.({ block: 'nearest' })
                node
                  .querySelector<HTMLInputElement>('input[aria-label^="Tên bên"]')
                  ?.focus({ preventScroll: true })
              }}
            >
              {/*  Hàng đầu của một bên: số thứ tự, vai trò, nút bỏ. Số thứ tự đứng đúng cột nhãn nên ô vai trò thẳng mép trái với các ô dưới. */}
              <div className="flex items-center gap-2 sm:gap-4">
                <span className="w-20 shrink-0 text-sm font-semibold text-primary sm:w-auto">Bên {i + 1}</span>
                <div className="min-w-0 flex-1 sm:max-w-64">
                  <BomOptionSelect
                    ariaLabel={`Vai của bên ${i + 1}`}
                    value={row.party_role}
                    options={LEGAL_PARTY_ROLE}
                    onChange={(v) => patchRow(row.uid, { party_role: v })}
                    className="!h-9"
                  />
                </div>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  className="-mr-2 ml-auto shrink-0 text-muted-foreground hover:bg-destructive/10 hover:text-destructive"
                  aria-label={`Bỏ bên ${i + 1}`}
                  title="Bỏ bên"
                  onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}
                >
                  <Trash2 className="size-4" />
                </Button>
              </div>
              <div className="grid gap-x-4 gap-y-2 sm:grid-cols-2 sm:gap-y-3">
                <Cell label="Tên bên" className="sm:col-span-2">
                  <Input
                    aria-label={`Tên bên ${i + 1}`}
                    maxLength={255}
                    placeholder="Gõ tên bên"
                    value={row.party_name}
                    onChange={(e) => patchRow(row.uid, { party_name: e.target.value })}
                    onKeyDown={blockEnter}
                  />
                </Cell>
                <Cell label="Công ty">
                  <LegalRefPicker
                    kind="company"
                    placeholder="Chọn công ty có sẵn"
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
                    placeholder="Chọn nơi gia công có sẵn"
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
                <Cell label="Ghi chú" className={cn('sm:col-span-2', LEGAL_DIALOG_ROW_TOP)}>
                  <Textarea
                    rows={2}
                    aria-label={`Ghi chú bên ${i + 1}`}
                    maxLength={255}
                    placeholder="Không bắt buộc"
                    value={row.note}
                    onChange={(e) => patchRow(row.uid, { note: e.target.value })}
                  />
                </Cell>
              </div>
            </li>
          ))}
        </ul>
        <div className="px-2 pb-3 sm:px-4">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            className="text-primary hover:text-primary"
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
        </div>
        <DialogFooter className={LEGAL_DIALOG_LIST_FOOTER}>
          {removedCount > 0 && (
            <span role="status" className="mr-auto text-xs text-destructive">
              Sẽ gỡ {removedCount} bên khi lưu
            </span>
          )}
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={setParties.isPending} onClick={() => void submit()}>
            Lưu các bên
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

/** Một ô có nhãn nhỏ phía trên. Nhãn là chữ thường (không phải `<label>`): tên trợ năng của ô đã có `aria-label` kèm số thứ tự bên. */
function Cell({ label, className, children }: { label: string; className?: string; children: React.ReactNode }) {
  return (
    <div className={cn(LEGAL_DIALOG_ROW, 'sm:space-y-1.5', className)}>
      <span className="block text-[13px] text-muted-foreground sm:font-medium sm:text-foreground">{label}</span>
      {children}
    </div>
  )
}
