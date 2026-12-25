import { Info, Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_RELATION, LEGAL_RELATION_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { legalApi } from '../api/legal-api'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalName, useLegalNamePicker } from '../hooks/use-legal-names'
import { buildScopeItems, emptyScopeRow, MAX_SCOPE_NOTE, rowsFromScopes, withScopeRef } from '../utils/legal-scope-row'
import { BomOptionSelect } from './bom-option-select'
import { LEGAL_DIALOG_CONTENT, LEGAL_DIALOG_FIELD, LEGAL_DIALOG_FOOTER, LEGAL_DIALOG_HEADER } from './legal-dialog-style'
import { LegalRecordFormDialog } from './legal-record-form-dialog'
import { LegalRefPicker } from './legal-ref-picker'

/**
 * Hộp *Thêm nơi gia công được phép* (duoc-CR-910): chọn tên pháp lý, hồ sơ, nơi gia công rồi thêm MỘT dòng vào *Phạm vi áp dụng* của hồ sơ.
 * Máy chủ chỉ nhận cả bộ phạm vi (`PUT .../scopes`, dòng vắng mặt là xóa) nên lúc lưu đọc lại hồ sơ mới nhất rồi mới ghép dòng mới vào.
 */
export function AllowedProcessorAddDialog({ onClose }: { onClose: () => void }) {
  const once = useSingleFlight()
  const { can } = usePermission()
  const { setScopes } = useLegalMutations()
  const { names, isLoading: namesLoading, isError: namesError } = useLegalNamePicker()
  const [nameId, setNameId] = useState<number | null>(null)
  const [pickedRecordId, setPickedRecordId] = useState<number | null>(null)
  const [processor, setProcessor] = useState<{ id: number; label: string } | null>(null)
  const [relation, setRelation] = useState<number>(LEGAL_RELATION_CODE.UNSET)
  const [note, setNote] = useState('')
  const [addingRecord, setAddingRecord] = useState(false)

  const detail = useLegalName(nameId)
  const records = detail.data?.records.filter((r) => r.is_active) ?? []
  //  Tên chỉ có một hồ sơ thì chọn sẵn, khỏi bắt bấm thêm một lần.
  const record = records.find((r) => r.id === pickedRecordId) ?? (records.length === 1 ? records[0] : undefined)
  const current = record?.scopes.filter((s) => s.supplier_id !== null) ?? []
  const duplicated = processor !== null && current.some((s) => s.supplier_id === processor.id)
  const nameOptions = useMemo(
    () => names.map((n) => ({ value: String(n.id), label: n.name, hint: n.record_count > 0 ? `${n.record_count} hồ sơ` : 'Chưa có hồ sơ', keywords: `${n.code} ${n.active_ingredient}` })),
    [names],
  )
  const ready = record !== undefined && processor !== null && !duplicated

  const submit = () =>
    once(async () => {
      if (!ready || nameId === null) return
      try {
        const latest = (await legalApi.get(nameId)).records.find((r) => r.id === record.id && r.is_active)
        if (!latest) return void toast.error('Hồ sơ này vừa bị ngưng hoặc xóa, hãy chọn hồ sơ khác')
        const row = { ...withScopeRef(emptyScopeRow(), 'supplier', processor.id, processor.label), relation_type: relation, note }
        const { items, error } = buildScopeItems([...rowsFromScopes(latest.scopes), row])
        if (error) return void toast.error(error)
        await setScopes.mutateAsync({ id: latest.id, items })
        toast.success('Đã thêm nơi gia công được phép')
        onClose()
      } catch (err) {
        toast.error(extractErrorMessage(err))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className={LEGAL_DIALOG_CONTENT}>
        <DialogHeader className={LEGAL_DIALOG_HEADER}>
          <DialogTitle>Thêm nơi gia công được phép</DialogTitle>
          <DialogDescription>Cho một nơi gia công làm một tên pháp lý, theo hồ sơ của tên đó.</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
            <Label>Tên pháp lý <RequiredMark hint="Bắt buộc chọn" /></Label>
            <SearchSelect ariaLabel="Tên pháp lý cần thêm" wrap value={nameId === null ? '' : String(nameId)} options={nameOptions}
              placeholder="Chọn tên pháp lý" searchPlaceholder="Gõ tên, mã, hoạt chất…"
              emptyMessage={namesLoading ? 'Đang tải…' : namesError ? 'Không tải được danh sách tên' : 'Không có tên nào khớp'}
              onChange={(v) => { setNameId(v ? Number(v) : null); setPickedRecordId(null) }} />
          </div>
          {nameId !== null && (
            <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
              <Label>Hồ sơ <RequiredMark hint="Bắt buộc chọn" /></Label>
              {detail.isLoading ? <p className="text-sm text-muted-foreground">Đang tải hồ sơ…</p>
                : detail.isError ? <p role="alert" className="text-sm text-destructive">Không tải được hồ sơ của tên này.</p>
                  : records.length > 0 ? (
                    <SearchSelect ariaLabel="Hồ sơ" value={record ? String(record.id) : ''} placeholder="Chọn hồ sơ"
                      options={records.map((r) => ({ value: String(r.id), label: `Hồ sơ số ${r.record_no}`, hint: [r.ownership_type_label, r.state_label].filter(Boolean).join(' · ') }))}
                      onChange={(v) => setPickedRecordId(v ? Number(v) : null)} />
                  ) : (
                    <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-dashed px-3 py-2">
                      <p className="text-sm text-muted-foreground">Tên này chưa có hồ sơ nào đang dùng.</p>
                      {can('legal_name', 'create') && <Button type="button" variant="outline" size="sm" onClick={() => setAddingRecord(true)}><Plus />Thêm hồ sơ</Button>}
                    </div>
                  )}
            </div>
          )}
          <div className={LEGAL_DIALOG_FIELD}>
            <Label>Nơi gia công <RequiredMark hint="Bắt buộc chọn" /></Label>
            <LegalRefPicker kind="supplier" ariaLabel="Nơi gia công cần thêm" placeholder="Chọn nơi gia công" value={processor?.id ?? null} currentLabel={processor?.label ?? ''}
              onPick={(id, label) => setProcessor(id === null ? null : { id, label })} />
            {duplicated && <p role="alert" className="text-xs text-destructive">Nơi này đã có trong hồ sơ số {record?.record_no}.</p>}
          </div>
          <div className={LEGAL_DIALOG_FIELD}>
            <Label>Quan hệ</Label>
            <BomOptionSelect ariaLabel="Quan hệ của nơi gia công" value={relation} options={LEGAL_RELATION} onChange={setRelation} />
          </div>
          <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
            <Label htmlFor="allowed-processor-note">Ghi chú</Label>
            <Textarea id="allowed-processor-note" rows={2} maxLength={MAX_SCOPE_NOTE} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
          {record && current.length === 0 && (
            <p role="note" className="flex gap-2 rounded-md bg-muted px-3 py-2 text-xs text-muted-foreground sm:col-span-2">
              <Info className="size-4 shrink-0" aria-hidden />
              Hồ sơ số {record.record_no} đang không giới hạn nơi làm. Thêm xong thì chỉ những nơi được ghi mới làm được theo hồ sơ này.
            </p>
          )}
        </div>
        <DialogFooter className={LEGAL_DIALOG_FOOTER}>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={!ready || setScopes.isPending} onClick={() => void submit()}>Thêm</Button>
        </DialogFooter>
        {addingRecord && nameId !== null && <LegalRecordFormDialog nameId={nameId} onClose={() => setAddingRecord(false)} />}
      </DialogContent>
    </Dialog>
  )
}
