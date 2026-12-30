import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useBomRefOptions } from '../hooks/use-bom-ref-options'
import { useBomEditor } from '../hooks/use-bom-editor'
import { useBomLabelCheck } from '../hooks/use-bom-label-check'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import type { BomDetail } from '../types/bom'
import { isBomHeaderFieldLocked, listBomLineRoleOptions, listEditableBomTypes } from '../utils/bom-content-access'
import { MAX_BOM_LINES } from '../utils/bom-draft'
import { buildBomLabelNotes } from '../utils/bom-label-notes'
import { confirm } from '@/shared/ui/confirm-dialog'
import { BomContentHiddenNotice } from './bom-content-hidden-notice'
import { BomEditLinesTable } from './bom-edit-lines-table'
import { BomHeaderForm } from './bom-header-form'
import { BomLabelNote } from './bom-label-note'
import { BomLineCardList } from './bom-line-card-list'
import type { BomLineCellContext } from './bom-line-cell'
import { BomLineDialog } from './bom-line-dialog'
import { BomSaveBar } from './bom-save-bar'
import { BomSaveProblemBox } from './bom-save-problem'
import { BomStatusBadge } from './bom-status-badge'
import { BomWarningList } from './bom-warning-list'
import { FormulaViewNotice } from './formula-view-notice'

/** Trần số dòng HIỆN (kể cả dòng trống): thêm dòng trống vô hạn rồi im lặng bỏ lúc lưu là bẫy (rà mã G4). */
const MAX_DRAFT_ROWS = 250

interface BomEditorProps {
  bom: BomDetail
  reload: () => Promise<BomDetail | undefined>
  onExit: () => void
  /** Đang đo thời lượng xem công thức (CR-818, do trang giữ để vào / ra chế độ sửa không mở phiên thứ hai): hiện dòng thông báo như chế độ xem. */
  timing?: boolean
}

/**
 * Biểu mẫu SỬA một bản (duoc-CR-824, đợt 1b), kể cả bản hiệu lực sửa thẳng (CR-926): đầu phiếu, cảnh báo của máy chủ, bảng dòng (khổ 390 là danh sách thẻ),
 * hộp dòng, thanh Lưu dính đáy. KHÔNG có `<form>` bao trang. Nơi gọi đặt `key` theo `bom.id` để đổi bản thì khởi lại state.
 */
export function BomEditor({ bom, reload, onExit, timing }: BomEditorProps) {
  const editor = useBomEditor(bom, reload)
  const options = useBomRefOptions(true)
  const mobile = useIsMobile()
  useUnsavedGuard(editor.dirty)
  const { draft, openUid } = editor

  const { base_unit_id: baseUnitId, base_qty: baseQty } = draft.header
  const baseUnitName = options.unitOptions.find((o) => o.value === String(baseUnitId))?.label ?? (baseUnitId === bom.base_unit_id ? bom.base_unit_name : '')
  const editable = listEditableBomTypes(bom.editable_types, usePermission().can).join(',')
  const roleOptions = useMemo(() => listBomLineRoleOptions(editable.split(',')), [editable])
  //  `ctx` đứng yên giữa các lần gõ (chỉ đổi khi danh mục, cờ khóa hay lượng gốc / đơn vị gốc đổi) để ô `memo` không dựng lại.
  const ctx = useMemo<BomLineCellContext>(
    () => ({ disabled: editor.saving, unitOptions: options.unitOptions, canUnits: options.canUnits, roleOptions, output: { baseQty, baseUnitName }, onChange: editor.changeLine, onInvalid: editor.markInvalid }),
    [editor.saving, options.unitOptions, options.canUnits, roleOptions, baseQty, baseUnitName, editor.changeLine, editor.markInvalid],
  )
  const { data: labelCheck } = useBomLabelCheck(bom.product_id, true)
  const labelNotes = useMemo(() => buildBomLabelNotes(labelCheck, bom, draft.lines, (l) => l.uid), [labelCheck, bom, draft.lines])
  const openLine = draft.lines.find((l) => l.uid === openUid) ?? null
  const tableProps = {
    lines: draft.lines, positions: editor.positions, issues: editor.issuesByUid, labelNotes: labelNotes.byLine, ctx, onMove: editor.moveLine, onRemove: editor.removeLine,
    onOpen: editor.setOpenUid, onAdd: editor.addLine, canAdd: editor.positions.size < MAX_BOM_LINES && draft.lines.length < MAX_DRAFT_ROWS,
  }
  const warnings = bom.warnings.map((w, i) => ({ key: `${w.code}-${i}`, text: w.line_no ? `Dòng ${w.line_no}: ${w.message}` : w.message }))

  const exit = async () => {
    if (editor.dirty && !(await confirm({ title: 'Thoát chế độ sửa', message: 'Bạn có thay đổi chưa lưu. Thoát sẽ mất những thay đổi đó.', confirmLabel: 'Thoát', cancelLabel: 'Ở lại' }))) return
    onExit()
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2 text-sm font-semibold">
        {bom.code} · bản {bom.version_no} <BomStatusBadge status={bom.status} label={bom.status_label} />
        {bom.updated_by_name && <span className="font-normal text-muted-foreground">Sửa lần cuối: {bom.updated_by_name}</span>}
      </div>
      <BomHeaderForm key={`h${editor.epoch}`} bom={bom} header={draft.header} onChange={editor.changeHeader} onInvalid={editor.markInvalid} options={options} disabled={editor.saving} densityLocked={isBomHeaderFieldLocked('density', editable.split(','))} />
      <BomWarningList title="Cảnh báo" items={warnings} />
      <BomContentHiddenNotice bom={bom} />
      {timing && <FormulaViewNotice />}
      <BomSaveProblemBox issues={editor.showIssues ? editor.issues : []} problem={editor.problem} onRetry={() => void editor.submit()} />
      {labelNotes.missing && <BomLabelNote text={labelNotes.missing} className="rounded-md bg-warning/15 px-2 py-1.5 text-sm" />}
      {mobile ? <BomLineCardList key={`l${editor.epoch}`} {...tableProps} /> : <BomEditLinesTable key={`l${editor.epoch}`} {...tableProps} />}
      <BomLineDialog
        line={openLine} position={openLine ? (editor.positions.get(openLine.uid) ?? null) : null} issues={openLine ? (editor.issuesByUid.get(openLine.uid) ?? []) : []}
        labelNote={openLine ? labelNotes.byLine.get(openLine.uid) : undefined} ctx={ctx} onClose={() => editor.setOpenUid(null)} onRemove={editor.removeLine}
      />
      <BomSaveBar dirty={editor.dirty} saving={editor.saving} signatureMissing={!bom.lines_signature} invalidCount={editor.invalidCount} onJumpInvalid={editor.focusFirstInvalid} onSave={() => void editor.submit()} onDiscard={() => void editor.discard()} onExit={() => void exit()} />
    </div>
  )
}
