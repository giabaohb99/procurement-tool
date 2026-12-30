import { ArrowDown, ArrowUp, Lock, Pencil, Plus, Trash2, TriangleAlert } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import { Button } from '@/shared/ui/button'
import type { BomDraftLine } from '../utils/bom-draft'
import { LABEL_WARNING_ROW, type BomLabelNote } from '../utils/bom-label-notes'
import { BOM_EDIT_COLUMNS } from '../utils/bom-line-columns'
import { BomLabelNote as BomLabelNoteText } from './bom-label-note'
import { BomLineCell, type BomLineCellContext } from './bom-line-cell'

export interface BomEditLinesProps {
  lines: BomDraftLine[]
  /** `uid` -> số thứ tự khi gửi (dòng trống không có). */
  positions: ReadonlyMap<string, number>
  /** `uid` -> các câu lỗi của dòng. */
  issues: ReadonlyMap<string, string[]>
  /** `uid` -> câu nhắc nhãn lệch tên với định mức khác của mã. */
  labelNotes?: ReadonlyMap<string, BomLabelNote>
  ctx: BomLineCellContext
  onMove: (uid: string, delta: -1 | 1) => void
  onRemove: (uid: string) => void
  onOpen: (uid: string) => void
  onAdd: () => void
  canAdd: boolean
}

function RowActions({ line, props, index }: { line: BomDraftLine; props: BomEditLinesProps; index: number }) {
  const { ctx, onMove, onRemove, onOpen } = props
  return (
    <span className="inline-flex items-center gap-0.5">
      <Button type="button" variant="ghost" size="icon" className="size-7" disabled={ctx.disabled || index === 0} aria-label="Đưa dòng lên" onClick={() => onMove(line.uid, -1)}>
        <ArrowUp className="size-4" />
      </Button>
      <Button type="button" variant="ghost" size="icon" className="size-7" disabled={ctx.disabled || index === props.lines.length - 1} aria-label="Đưa dòng xuống" onClick={() => onMove(line.uid, 1)}>
        <ArrowDown className="size-4" />
      </Button>
      <Button type="button" variant="ghost" size="icon" className="size-7" aria-label="Mở chi tiết dòng" onClick={() => onOpen(line.uid)}>
        <Pencil className="size-4" />
      </Button>
      {line.locked ? (
        <span title="Bạn không được sửa dòng này" className="inline-flex size-7 items-center justify-center text-muted-foreground">
          <Lock className="size-4" aria-label="Dòng chỉ xem" />
        </span>
      ) : (
        <Button type="button" variant="ghost" size="icon" className="size-7 text-destructive" disabled={ctx.disabled} aria-label="Xóa dòng" onClick={() => onRemove(line.uid)}>
          <Trash2 className="size-4" />
        </Button>
      )}
    </span>
  )
}

/** Bảng dòng thành phần SỬA ĐƯỢC trên `LinesTable` (khổ rộng). Một `renderCell`, ô `memo`, mọi nút `type="button"` (phase 02 mục 4.14, 4.18). */
export function BomEditLinesTable(props: BomEditLinesProps) {
  const { lines, positions, issues, labelNotes, ctx, onAdd, canAdd } = props
  return (
    <LinesTable
      columns={BOM_EDIT_COLUMNS}
      rows={lines}
      storageKey="production.bom-edit-lines-v2"
      rowKey={(l) => l.uid}
      defaultCompact
      title={`Dòng thành phần (${positions.size}/200)`}
      actions={
        <Button type="button" size="sm" variant="outline" disabled={ctx.disabled || !canAdd} onClick={onAdd}>
          <Plus className="size-4" />
          Thêm dòng
        </Button>
      }
      emptyMessage="Chưa có dòng nào."
      rowClassName={(l) => (issues.has(l.uid) ? 'odd:bg-destructive/5 even:bg-destructive/5' : labelNotes?.get(l.uid)?.wrong ? LABEL_WARNING_ROW : undefined)}
      cellClassName={(key, l) => (key === 'stt' && issues.has(l.uid) ? 'text-destructive' : undefined)}
      renderCell={(key, line, index) => {
        if (key === 'stt') {
          return (
            <span data-bom-line={line.uid} className="inline-flex items-center gap-1 tabular-nums">
              {issues.has(line.uid) && <TriangleAlert className="size-3.5 text-destructive" aria-label="Dòng có lỗi" />}
              {positions.get(line.uid) ?? '·'}
            </span>
          )
        }
        if (key === 'actions') return <RowActions line={line} props={props} index={index} />
        const column = BOM_EDIT_COLUMNS.find((c) => c.key === key)
        if (!column?.field) return null
        const note = key === 'component' ? labelNotes?.get(line.uid) : undefined
        return (
          <div className="min-w-0">
            <BomLineCell line={line} field={column.field} ctx={ctx} />
            {note && <BomLabelNoteText text={note.text} className="mt-1" />}
          </div>
        )
      }}
    />
  )
}
