import { Lock, Plus, TriangleAlert } from 'lucide-react'

import { BOM_LINE_ROLE, BOM_SUPPLIER } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { describeQtyUnit } from '../utils/bom-qty-meaning'
import type { BomEditLinesProps } from './bom-edit-lines-table'
import { LABEL_WARNING_ROW } from '../utils/bom-label-notes'
import { BomLabelNote } from './bom-label-note'

function label(options: readonly { value: string; label: string }[], value: number): string {
  return options.find((o) => o.value === String(value))?.label ?? ''
}

/**
 * Khổ 390: mỗi dòng một thẻ (vai, mã hoặc mô tả, lượng, bên lo, dấu lỗi); chạm thẻ mở hộp dòng. `LinesTable` không có chế độ thẻ nên tự dựng (quyết 2).
 */
export function BomLineCardList({ lines, positions, issues, labelNotes, ctx, onOpen, onAdd, canAdd }: BomEditLinesProps) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between gap-2">
        <span className="text-sm font-semibold">Dòng thành phần ({positions.size}/200)</span>
        <Button type="button" size="sm" variant="outline" disabled={ctx.disabled || !canAdd} onClick={onAdd}>
          <Plus className="size-4" />
          Thêm dòng
        </Button>
      </div>
      {lines.length === 0 && <p className="py-4 text-center text-sm text-muted-foreground">Chưa có dòng nào.</p>}
      {lines.map((l) => {
        const errors = issues.get(l.uid)
        const note = labelNotes?.get(l.uid)
        return (
          <button
            key={l.uid}
            type="button"
            data-bom-line={l.uid}
            onClick={() => onOpen(l.uid)}
            className={cn('block w-full rounded-lg border bg-card p-3 text-left text-sm', note?.wrong && LABEL_WARNING_ROW, errors && 'border-destructive bg-destructive/5')}
          >
            <span className="flex items-center justify-between gap-2">
              <span className="inline-flex items-center gap-1 font-medium">
                {errors && <TriangleAlert className="size-3.5 text-destructive" aria-label="Dòng có lỗi" />}
                {l.locked && <Lock className="size-3.5 text-muted-foreground" aria-label="Dòng chỉ xem" />}
                {positions.get(l.uid) ? `${positions.get(l.uid)}. ` : ''}{label(BOM_LINE_ROLE, l.line_role)}
              </span>
              <span className="text-right tabular-nums">{l.qty === null ? '—' : `${l.qty.replace('.', ',')} ${describeQtyUnit(l.unit_name, l.qty_basis, ctx.output)}`}</span>
            </span>
            <span className="mt-0.5 block break-words">
              {l.component_code ? `${l.component_code} · ${l.component_name}` : l.component_text || <span className="italic text-muted-foreground">chưa chọn mã</span>}
            </span>
            <span className="block text-xs text-muted-foreground">{label(BOM_SUPPLIER, l.supplied_by)}</span>
            {note && <BomLabelNote text={note.text} className="mt-1" />}
            {errors && <span className="mt-1 block text-xs text-destructive">{errors[0]}</span>}
          </button>
        )
      })}
    </div>
  )
}
