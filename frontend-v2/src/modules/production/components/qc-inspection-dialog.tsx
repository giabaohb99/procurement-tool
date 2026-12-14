import { Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'

import { QC_CONCLUSION, QC_KIND_CODE, labelOf } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Textarea } from '@/shared/ui/textarea'
import { qcRequestApi } from '../api/qc-request-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { QcInspection, QcInspectionInput, QcRequest } from '../types/qc-request'
import { qcConclusionTone } from '../utils/coordination-tone'
import { MAX_CRITERIA, initialInspectionInput, previewConclusion, validateInspection } from '../utils/qc-inspection'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'
import { CoordinationStatusPill } from './coordination-status-pill'

interface QcInspectionDialogProps {
  request: QcRequest
  /** Có = sửa phiếu nháp này; bỏ trống = thêm phiếu mới. */
  inspection?: QcInspection | null
  onClose: () => void
}

/**
 * Phiếu kiểm của một yêu cầu KTCL. Hai khuôn theo loại yêu cầu:
 * - **KCS kho nhận hàng**: SL thực nhận / đạt / không đạt, phụ kiện, ngoại dạng, chứng từ NCC, lô / NSX / HSD, đồng ý nhập kho;
 * - **Kiểm mẫu Lab**: số mẫu, mẫu lỗi, bảng tiêu chí (thêm / xóa / đạt từng tiêu chí).
 * *Lưu nháp* giữ phiếu Đang thực hiện; *Chốt phiếu* tính kết luận (xem trước ngay trên hộp) và cộng số đạt / lỗi vào lần báo.
 */
export function QcInspectionDialog({ request, inspection, onClose }: QcInspectionDialogProps) {
  const { run, busy } = useCoordinationAction()
  const lab = request.kind === QC_KIND_CODE.LAB
  const [input, setInput] = useState<QcInspectionInput>(() =>
    initialInspectionInput(request.kind, request.qty_requested, inspection),
  )
  const [acceptStock, setAcceptStock] = useState<boolean>(() =>
    inspection ? inspection.accept_stock || inspection.qty_passed > 0 : !lab,
  )
  const [dirty, setDirty] = useState(false)
  const patch = (value: Partial<QcInspectionInput>) => {
    setInput((s) => ({ ...s, ...value }))
    setDirty(true)
  }
  const problem = validateInspection(request.kind, input)
  const conclusion = previewConclusion(request.kind, input)

  const save = async (complete: boolean) => {
    const body: QcInspectionInput = {
      ...input,
      lot_no: input.lot_no.trim(),
      defect_reason: input.defect_reason.trim(),
      note: input.note.trim(),
      criteria: input.criteria.map((c) => ({ ...c, name: c.name.trim(), note: c.note.trim() })),
      accept_stock: lab ? null : acceptStock,
      complete,
    }
    const done = complete ? 'Đã chốt phiếu kiểm' : 'Đã lưu nháp phiếu kiểm'
    const saved = await run(
      () => (inspection ? qcRequestApi.updateInspection(request.id, inspection.id, body) : qcRequestApi.addInspection(request.id, body)),
      done,
    )
    if (saved) onClose()
  }

  const setCriterion = (index: number, value: Partial<QcInspectionInput['criteria'][number]>) =>
    patch({ criteria: input.criteria.map((c, i) => (i === index ? { ...c, ...value } : c)) })

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={`${inspection ? `Sửa phiếu ${inspection.code}` : 'Thêm phiếu kiểm'} · ${request.kind_label}`}
      description={`${request.product_code} — ${request.product_name}. Lần báo ${request.receipt_code}.`}
      dirty={dirty}
      pending={busy}
      confirmText="Chốt phiếu"
      confirmDisabled={!!problem}
      onConfirm={() => void save(true)}
      footerExtra={
        <Button type="button" variant="outline" disabled={busy || !!problem} onClick={() => void save(false)}>
          Lưu nháp
        </Button>
      }
      className="sm:max-w-2xl"
    >
      <div className="grid gap-4 sm:grid-cols-3">
        <CoordinationField label="Ngày kiểm" htmlFor="qid-date" required>
          <DatePicker id="qid-date" value={input.inspected_at} clearable={false} onChange={(v) => patch({ inspected_at: v })} />
        </CoordinationField>
        {lab ? (
          <>
            <CoordinationField label="Số mẫu kiểm" htmlFor="qid-sample">
              <NumberInput id="qid-sample" value={input.sample_qty} onChange={(v) => patch({ sample_qty: v })} />
            </CoordinationField>
            <CoordinationField label="Số mẫu lỗi" htmlFor="qid-sample-failed">
              <NumberInput id="qid-sample-failed" value={input.sample_failed} onChange={(v) => patch({ sample_failed: v })} />
            </CoordinationField>
          </>
        ) : (
          <>
            <CoordinationField label="SL thực nhận" htmlFor="qid-received">
              <NumberInput id="qid-received" value={input.qty_received} onChange={(v) => patch({ qty_received: v })} />
            </CoordinationField>
            <div />
            <CoordinationField label="SL đạt" htmlFor="qid-passed">
              <NumberInput id="qid-passed" value={input.qty_passed} onChange={(v) => patch({ qty_passed: v })} />
            </CoordinationField>
            <CoordinationField label="SL không đạt" htmlFor="qid-failed">
              <NumberInput id="qid-failed" value={input.qty_failed} onChange={(v) => patch({ qty_failed: v })} />
            </CoordinationField>
            <CoordinationField label="Số lô" htmlFor="qid-lot">
              <Input id="qid-lot" maxLength={50} value={input.lot_no} onChange={(e) => patch({ lot_no: e.target.value })} />
            </CoordinationField>
            <CoordinationField label="NSX" htmlFor="qid-mfg">
              <DatePicker id="qid-mfg" value={input.mfg_date ?? ''} clearable onChange={(v) => patch({ mfg_date: v || null })} />
            </CoordinationField>
            <CoordinationField label="HSD" htmlFor="qid-exp">
              <DatePicker id="qid-exp" value={input.expiry_date ?? ''} clearable onChange={(v) => patch({ expiry_date: v || null })} />
            </CoordinationField>
            <div className="space-y-2 sm:col-span-3">
              {(
                [
                  ['accessories_ok', 'Phụ kiện đủ, đạt'],
                  ['appearance_ok', 'Ngoại dạng đạt'],
                  ['documents_match', 'Chứng từ NCC khớp hàng thực nhận'],
                ] as const
              ).map(([key, label]) => (
                <div key={key} className="flex items-center gap-2">
                  <Checkbox id={`qid-${key}`} checked={input[key]} onCheckedChange={(v) => patch({ [key]: v === true })} />
                  <Label htmlFor={`qid-${key}`} className="font-normal">
                    {label}
                  </Label>
                </div>
              ))}
              <div className="flex items-center gap-2 border-t pt-2">
                <Checkbox
                  id="qid-accept"
                  checked={acceptStock}
                  onCheckedChange={(v) => {
                    setAcceptStock(v === true)
                    setDirty(true)
                  }}
                />
                <Label htmlFor="qid-accept" className="font-normal">
                  Đồng ý nhập kho phần đạt
                </Label>
              </div>
            </div>
          </>
        )}
      </div>

      {lab && (
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <Label>Tiêu chí kiểm</Label>
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={input.criteria.length >= MAX_CRITERIA}
              onClick={() => patch({ criteria: [...input.criteria, { name: '', passed: true, note: '' }] })}
            >
              <Plus />
              Thêm tiêu chí
            </Button>
          </div>
          {input.criteria.length === 0 && <p className="text-sm text-muted-foreground">Chưa có tiêu chí nào.</p>}
          {input.criteria.map((c, i) => (
            <div key={i} className="grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)_auto] items-center gap-2">
              <Input
                aria-label={`Tên tiêu chí ${i + 1}`}
                maxLength={100}
                value={c.name}
                placeholder="Tên tiêu chí"
                onChange={(e) => setCriterion(i, { name: e.target.value })}
              />
              <div className="flex items-center gap-1.5">
                <Checkbox
                  id={`qid-crit-${i}`}
                  checked={c.passed}
                  onCheckedChange={(v) => setCriterion(i, { passed: v === true })}
                />
                <Label htmlFor={`qid-crit-${i}`} className="text-xs font-normal">
                  Đạt
                </Label>
              </div>
              <Input
                aria-label={`Ghi chú tiêu chí ${i + 1}`}
                maxLength={500}
                value={c.note}
                placeholder="Ghi chú / số đo"
                onChange={(e) => setCriterion(i, { note: e.target.value })}
              />
              <Button
                type="button"
                size="icon"
                variant="ghost"
                aria-label={`Xóa tiêu chí ${i + 1}`}
                onClick={() => patch({ criteria: input.criteria.filter((_, j) => j !== i) })}
              >
                <Trash2 />
              </Button>
            </div>
          ))}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="Lý do lỗi" htmlFor="qid-defect">
          <Textarea id="qid-defect" rows={2} maxLength={500} value={input.defect_reason} onChange={(e) => patch({ defect_reason: e.target.value })} />
        </CoordinationField>
        <CoordinationField label="Ghi chú" htmlFor="qid-note">
          <Textarea id="qid-note" rows={2} maxLength={500} value={input.note} onChange={(e) => patch({ note: e.target.value })} />
        </CoordinationField>
      </div>

      <div className="flex flex-wrap items-center gap-2 text-sm">
        <span className="text-muted-foreground">Kết luận nếu chốt:</span>
        <CoordinationStatusPill label={labelOf(QC_CONCLUSION, String(conclusion))} tone={qcConclusionTone(conclusion)} />
        {problem && <span className="text-destructive">{problem}</span>}
      </div>
    </CoordinationDialog>
  )
}
