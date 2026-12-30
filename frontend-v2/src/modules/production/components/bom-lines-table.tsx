import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePersistedToggle } from '@/shared/hooks/use-persisted-toggle'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import type { BomDetail, BomLine } from '../types/bom'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomFormulaView } from './bom-formula-view'
import { BomLabelNote } from './bom-label-note'
import { BomLineCard } from './bom-line-card'
import { ComponentCode, RoleBadge, Supplier } from './bom-line-parts'
import { describeQtyUnit, type BomOutputBase } from '../utils/bom-qty-meaning'
import { LABEL_WARNING_ROW, type BomLabelNotes } from '../utils/bom-label-notes'
import { pinText, sameText } from '../utils/bom-line-text'

/** Nút đang chọn tô kín màu chính, nhìn lướt là biết đang ở kiểu nào. */
const VIEW_BUTTON = 'border-primary font-semibold text-primary data-[state=on]:bg-primary data-[state=on]:text-primary-foreground'

interface BomLinesTableProps {
  bom: BomDetail
  /** Lượng gốc + đơn vị gốc của bản, để lượng cần ghi đủ *1 Cái / Chai*. */
  output: BomOutputBase
  /** Số dòng (`line_no`) đang có cảnh báo riêng; gắn dấu cạnh vai của dòng đó. */
  warnedLineNos: ReadonlySet<number>
  /** Dòng nhãn lệch tên với bản khác của mã: tô cả dòng, ghi lý do tại chỗ. */
  labelNotes?: BomLabelNotes
}

/** Mã, tên và ghim bản / cùng ruột chung một ô cho bảng gọn, không phải cuộn ngang. */
function Component({ line, note }: { line: BomLine; note?: string }) {
  const link = [pinText(line), sameText(line)].filter(Boolean).join(' · ')
  return (
    <span className="block space-y-0.5">
      <span className="block"><ComponentCode line={line} /></span>
      {line.component_name && <span className="line-clamp-2 text-xs text-foreground/80" title={line.component_name}>{line.component_name}</span>}
      {link && <span className="block text-xs text-muted-foreground">{link}</span>}
      {note && <BomLabelNote text={note} />}
    </span>
  )
}

/**
 * Dòng thành phần của một bản, chỉ đọc. Nạp đủ một lượt (tối đa 200 dòng) nên không phân trang. Cột nào MỌI dòng đều trống
 * (hao hụt, ghi chú) thì không dựng. Không có cột *Cách tính*: lượng đã ghi đủ *1 Cái / Chai* hay *1 Cái / thùng*.
 * Hai kiểu xem *Công thức* (mặc định) và *Bảng* (duoc-CR-920), nhớ lựa chọn ở máy của người dùng.
 * Mọi cột `hideable: false` để bảng không đẻ thêm thanh công cụ riêng (Tải lại, Cột) lạc lõng trong thẻ chi tiết.
 */
export function BomLinesTable({ bom, output, warnedLineNos, labelNotes }: BomLinesTableProps) {
  const { lines } = bom
  const [formulaChosen, toggleFormula] = usePersistedToggle('production.bom-lines-view-formula', true)
  const showFormula = formulaChosen && lines.length > 0
  const shape = useMemo(() => {
    return {
      hasLoss: lines.some((l) => !isBlankDecimal(l.loss_pct)),
      hasNote: lines.some((l) => l.note),
    }
  }, [lines])

  const columns = useMemo<DataTableColumn<BomLine>[]>(() => {
    const cols: DataTableColumn<BomLine>[] = [
      { key: 'role', header: 'Vai', width: 190, hideable: false, cell: (l) => <RoleBadge line={l} warned={warnedLineNos.has(l.line_no)} /> },
      { key: 'component_code', header: 'Thành phần', width: 250, hideable: false, wrap: true, cell: (l) => <Component line={l} note={labelNotes?.byLine.get(String(l.id))?.text} /> },
    ]
    cols.push({ key: 'qty', header: 'Lượng cần', width: 150, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.qty} suffix={describeQtyUnit(l.unit_name, l.qty_basis, output)} /> })
    if (shape.hasLoss) cols.push({ key: 'loss_pct', header: 'Hao hụt %', width: 95, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.loss_pct} /> })
    cols.push({ key: 'supplied_by', header: 'Bên lo', width: 110, hideable: false, cell: (l) => <Supplier line={l} /> })
    if (shape.hasNote) cols.push({ key: 'note', header: 'Ghi chú', width: 160, hideable: false, wrap: true, cell: (l) => l.note || <span>—</span> })
    return cols
  }, [warnedLineNos, labelNotes, shape, output])

  return (
    <section className="space-y-2">
      <div className="flex min-h-8 items-center justify-between gap-2">
        <h4 className="text-sm font-semibold">
          Dòng thành phần <span className="font-normal text-muted-foreground tabular-nums">({lines.length})</span>
        </h4>
        {lines.length > 0 && (
          <ToggleGroup
            type="single" variant="outline" size="sm" className="shrink-0" aria-label="Kiểu xem dòng thành phần"
            value={showFormula ? 'formula' : 'table'}
            onValueChange={(next) => next && toggleFormula()}
          >
            <ToggleGroupItem value="formula" className={VIEW_BUTTON}>Công thức</ToggleGroupItem>
            <ToggleGroupItem value="table" className={VIEW_BUTTON}>Bảng</ToggleGroupItem>
          </ToggleGroup>
        )}
      </div>
      {labelNotes?.missing && <BomLabelNote text={labelNotes.missing} className="rounded-md bg-warning/15 px-2 py-1.5 text-sm" />}
      {showFormula ? <BomFormulaView bom={bom} labelNotes={labelNotes} /> : (
        <DataTable
          columns={columns}
          rows={lines}
          getRowId={(l) => l.id}
          idColumn={false}
          emptyMessage="Bản này chưa có dòng nào."
          storageKey="production.bom-lines-v4"
          mobileCard={(l) => <BomLineCard line={l} output={output} warned={warnedLineNos.has(l.line_no)} labelNote={labelNotes?.byLine.get(String(l.id))?.text} />}
          rowClassName={(l) => (labelNotes?.byLine.has(String(l.id)) ? LABEL_WARNING_ROW : undefined)}
        />
      )}
    </section>
  )
}
