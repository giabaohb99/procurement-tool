import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import type { BomLine } from '../types/bom'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomLineCard } from './bom-line-card'
import { ComponentCode, RoleBadge, Supplier } from './bom-line-parts'
import { pinText, sameText } from '../utils/bom-line-text'

interface BomLinesTableProps {
  lines: BomLine[]
  /** Số dòng (`line_no`) đang có cảnh báo riêng; gắn dấu cạnh vai của dòng đó. */
  warnedLineNos: ReadonlySet<number>
}

function PinAndSameAs({ line }: { line: BomLine }) {
  const pin = pinText(line)
  const same = sameText(line)
  if (!pin && !same) return <span>—</span>
  return (
    <span className="space-y-0.5">
      {pin && <span className="block">{pin}</span>}
      {same && <span className="block text-muted-foreground">{same}</span>}
    </span>
  )
}

/**
 * Dòng thành phần của một bản, chỉ đọc. Nạp đủ một lượt (tối đa 200 dòng) nên không phân trang. Cột nào MỌI dòng đều trống
 * (tên, hao hụt, ghim / cùng ruột, ghi chú) thì không dựng; *Cách tính* mà mọi dòng giống nhau thì xuống dòng chú thích dưới bảng.
 * Mọi cột `hideable: false` để bảng không đẻ thêm thanh công cụ riêng (Tải lại, Cột) lạc lõng trong thẻ chi tiết.
 */
export function BomLinesTable({ lines, warnedLineNos }: BomLinesTableProps) {
  const shape = useMemo(() => {
    const bases = new Set(lines.map((l) => l.qty_basis_label))
    return {
      hasName: lines.some((l) => l.component_name),
      hasLoss: lines.some((l) => !isBlankDecimal(l.loss_pct)),
      hasPin: lines.some((l) => pinText(l) || sameText(l)),
      hasNote: lines.some((l) => l.note),
      mixedBasis: bases.size > 1,
      commonBasis: bases.size === 1 ? [...bases][0] : '',
    }
  }, [lines])

  const columns = useMemo<DataTableColumn<BomLine>[]>(() => {
    const cols: DataTableColumn<BomLine>[] = [
      { key: 'role', header: 'Vai', width: 170, hideable: false, cell: (l) => <RoleBadge line={l} warned={warnedLineNos.has(l.line_no)} /> },
      { key: 'component_code', header: 'Mã thành phần', width: 160, hideable: false, wrap: true, cell: (l) => <ComponentCode line={l} /> },
    ]
    if (shape.hasName) cols.push({ key: 'component_name', header: 'Tên', width: 260, hideable: false, wrap: true, cell: (l) => l.component_name || <span>—</span> })
    cols.push({ key: 'qty', header: 'Lượng', width: 120, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.qty} suffix={l.unit_name} /> })
    if (shape.mixedBasis) cols.push({ key: 'qty_basis', header: 'Cách tính', width: 160, hideable: false, cell: (l) => l.qty_basis_label })
    if (shape.hasLoss) cols.push({ key: 'loss_pct', header: 'Hao hụt %', width: 110, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.loss_pct} /> })
    cols.push({ key: 'supplied_by', header: 'Bên lo', width: 110, hideable: false, cell: (l) => <Supplier line={l} /> })
    if (shape.hasPin) cols.push({ key: 'pin', header: 'Ghim bản / cùng ruột', width: 190, hideable: false, wrap: true, cell: (l) => <PinAndSameAs line={l} /> })
    if (shape.hasNote) cols.push({ key: 'note', header: 'Ghi chú', width: 160, hideable: false, wrap: true, cell: (l) => l.note || <span>—</span> })
    return cols
  }, [warnedLineNos, shape])

  return (
    <section className="space-y-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h4 className="text-sm font-semibold">
          Dòng thành phần <span className="font-normal text-muted-foreground tabular-nums">({lines.length})</span>
        </h4>
        {shape.commonBasis && lines.length > 0 && <p className="text-xs text-muted-foreground">Cách tính chung: {shape.commonBasis}</p>}
      </div>
      <DataTable
        columns={columns}
        rows={lines}
        getRowId={(l) => l.id}
        idColumn={false}
        emptyMessage="Bản này chưa có dòng nào."
        storageKey="production.bom-lines-v2"
        mobileCard={(l) => <BomLineCard line={l} warned={warnedLineNos.has(l.line_no)} />}
      />
    </section>
  )
}
