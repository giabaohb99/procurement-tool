import { Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { LEGAL_PARTY_ROLE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { cn } from '@/shared/utils/cn'
import type { LegalRecord } from '../types/legal'
import { buildPartyItems, emptyPartyRow, MAX_PARTY_ROWS, rowsFromParties, type PartyRow } from '../utils/legal-party-row'
import { BomOptionSelect } from './bom-option-select'
import { LegalRefPicker } from './legal-ref-picker'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

/**
 * Hộp *Sửa các bên* của một hồ sơ (phase 03 mục 3.5): sửa CẢ BỘ rồi `PUT .../parties` (máy chủ so phần chênh theo `id`: dòng vắng mặt là xóa).
 * Mở hộp là dựng từ chi tiết vừa tải (cha dựng hộp khi mở); lưu xong cha tải lại chi tiết. Hộp không nằm trong `<form>` nào, Enter không lưu.
 * Mỗi bên có tên gõ tay HOẶC chọn công ty / nơi gia công (chọn mà để trống tên thì máy chủ chép tên theo).
 */
export function LegalPartiesDialog({ record, onClose }: { record: LegalRecord; onClose: () => void }) {
  const once = useSingleFlight()
  const { setParties } = useLegalMutations()
  const [rows, setRows] = useState<PartyRow[]>(() => rowsFromParties(record.parties))
  const patchRow = (uid: string, patch: Partial<PartyRow>) => setRows((list) => list.map((r) => (r.uid === uid ? { ...r, ...patch } : r)))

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
      <DialogContent className="sm:max-w-3xl">
        <DialogHeader>
          <DialogTitle>Sửa các bên · hồ sơ số {record.record_no}</DialogTitle>
          <DialogDescription>Chủ sở hữu, bên cho thuê, bên nhận thuê tên, nơi gia công… Mỗi bên gõ tên, hoặc chọn công ty / nơi gia công có sẵn. Bỏ một bên là xóa bên đó khỏi hồ sơ.</DialogDescription>
        </DialogHeader>
        {rows.length === 0 && <p className="py-3 text-center text-sm text-muted-foreground">Hồ sơ chưa có bên nào.</p>}
        {/* 17/12/2026 (anh Được: "UI này tệ quá"): bản cũ dồn năm ô không nhãn vào một hàng nên tên bị cắt, hai ô "Chọn…" không biết chọn gì.
            Nay mỗi bên một thẻ: đầu thẻ ghi số thứ tự + nút bỏ; hàng 1 Vai + Tên; hàng 2 Công ty + Nơi gia công + Ghi chú, ô nào cũng có nhãn. */}
        <ul className="-mr-2 max-h-[60dvh] space-y-3 overflow-y-auto pr-2">
          {rows.map((row, i) => (
            <li key={row.uid} className="rounded-lg border bg-muted/20">
              <div className="flex items-center justify-between border-b px-3 py-1.5">
                <span className="text-xs font-semibold text-muted-foreground">Bên {i + 1}</span>
                <Button type="button" variant="ghost" size="sm" className="h-7 gap-1 px-2 text-xs text-muted-foreground hover:text-destructive" aria-label={`Bỏ bên ${i + 1}`} onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}>
                  <Trash2 className="size-3.5" />
                  Bỏ
                </Button>
              </div>
              <div className="grid gap-x-3 gap-y-2.5 p-3 md:grid-cols-6">
                <Cell label="Vai" className="md:col-span-2">
                  <BomOptionSelect ariaLabel={`Vai của bên ${i + 1}`} value={row.party_role} options={LEGAL_PARTY_ROLE} onChange={(v) => patchRow(row.uid, { party_role: v })} />
                </Cell>
                <Cell label="Tên bên" className="md:col-span-4">
                  <Input aria-label={`Tên bên ${i + 1}`} maxLength={255} placeholder="Gõ tên, hoặc chọn công ty / nơi gia công ở dưới" value={row.party_name} onChange={(e) => patchRow(row.uid, { party_name: e.target.value })} onKeyDown={blockEnter} className="h-8" />
                </Cell>
                <Cell label="Công ty trong hệ thống" className="md:col-span-2">
                  <LegalRefPicker kind="company" placeholder="Không chọn" ariaLabel={`Công ty của bên ${i + 1}`} value={row.company_id} currentLabel={row.label} onPick={(id, label) => patchRow(row.uid, { company_id: id, label: id ? label : row.supplier_id ? row.label : '' })} />
                </Cell>
                <Cell label="Nơi gia công" className="md:col-span-2">
                  <LegalRefPicker kind="supplier" placeholder="Không chọn" ariaLabel={`Nơi gia công của bên ${i + 1}`} value={row.supplier_id} currentLabel={row.label} onPick={(id, label) => patchRow(row.uid, { supplier_id: id, label: id ? label : row.company_id ? row.label : '' })} />
                </Cell>
                <Cell label="Ghi chú" className="md:col-span-2">
                  <Input aria-label={`Ghi chú bên ${i + 1}`} maxLength={255} value={row.note} onChange={(e) => patchRow(row.uid, { note: e.target.value })} onKeyDown={blockEnter} className="h-8" />
                </Cell>
              </div>
            </li>
          ))}
        </ul>
        <Button type="button" variant="outline" size="sm" className="w-fit" disabled={rows.length >= MAX_PARTY_ROWS} onClick={() => setRows((list) => [...list, emptyPartyRow()])}>
          <Plus className="size-4" />
          Thêm bên
        </Button>
        {/* Chừa lề phải cho nút Trợ lý nổi ở góc màn (giữ như bản cũ). */}
        <DialogFooter className="pr-16 sm:pr-20">
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={setParties.isPending} onClick={() => void submit()}>Lưu các bên</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

/** Một ô có nhãn nhỏ phía trên. Nhãn là chữ thường (không phải `<label>`): tên trợ năng của ô đã có `aria-label` kèm số thứ tự bên. */
function Cell({ label, className, children }: { label: string; className?: string; children: React.ReactNode }) {
  return (
    <div className={cn('min-w-0 space-y-1', className)}>
      <span className="block text-xs text-muted-foreground">{label}</span>
      {children}
    </div>
  )
}
