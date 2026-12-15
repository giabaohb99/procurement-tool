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
          <DialogDescription>Chủ sở hữu, bên cho thuê, bên nhận thuê tên, nơi gia công… Bỏ một dòng là xóa bên đó khỏi hồ sơ.</DialogDescription>
        </DialogHeader>
        {rows.length === 0 && <p className="py-3 text-center text-sm text-muted-foreground">Hồ sơ chưa có bên nào.</p>}
        <ul className="space-y-3">
          {rows.map((row, i) => (
            <li key={row.uid} className="grid gap-2 rounded-md border p-3 md:grid-cols-[10rem_1fr_1fr_1fr_auto]">
              <BomOptionSelect ariaLabel={`Vai của bên ${i + 1}`} value={row.party_role} options={LEGAL_PARTY_ROLE} onChange={(v) => patchRow(row.uid, { party_role: v })} />
              <Input aria-label={`Tên bên ${i + 1}`} maxLength={255} placeholder="Tên bên (hoặc chọn bên cạnh)" value={row.party_name} onChange={(e) => patchRow(row.uid, { party_name: e.target.value })} onKeyDown={blockEnter} className="h-8" />
              <LegalRefPicker kind="company" ariaLabel={`Công ty của bên ${i + 1}`} value={row.company_id} currentLabel={row.label} onPick={(id, label) => patchRow(row.uid, { company_id: id, label: id ? label : row.supplier_id ? row.label : '' })} />
              <LegalRefPicker kind="supplier" ariaLabel={`Nơi gia công của bên ${i + 1}`} value={row.supplier_id} currentLabel={row.label} onPick={(id, label) => patchRow(row.uid, { supplier_id: id, label: id ? label : row.company_id ? row.label : '' })} />
              <Button type="button" variant="ghost" size="icon" aria-label={`Bỏ bên ${i + 1}`} onClick={() => setRows((list) => list.filter((r) => r.uid !== row.uid))}>
                <Trash2 className="size-4" />
              </Button>
              <Input aria-label={`Ghi chú bên ${i + 1}`} maxLength={255} placeholder="Ghi chú" value={row.note} onChange={(e) => patchRow(row.uid, { note: e.target.value })} onKeyDown={blockEnter} className="h-8 md:col-span-5" />
            </li>
          ))}
        </ul>
        <Button type="button" variant="outline" size="sm" className="w-fit" disabled={rows.length >= MAX_PARTY_ROWS} onClick={() => setRows((list) => [...list, emptyPartyRow()])}>
          <Plus className="size-4" />
          Thêm bên
        </Button>
        <DialogFooter className="sticky bottom-0 bg-background pt-2 pr-16 sm:pr-20">
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={setParties.isPending} onClick={() => void submit()}>Lưu các bên</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
