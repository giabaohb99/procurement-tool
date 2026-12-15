import { TriangleAlert } from 'lucide-react'
import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import type { BomLine } from '../types/bom'
import { componentBomHref } from '../utils/bom-links'
import { BomDecimalCell } from './bom-decimal-cell'

interface BomLinesTableProps {
  lines: BomLine[]
  /** Số dòng (`line_no`) đang có cảnh báo riêng; gắn dấu cạnh vai của dòng đó. */
  warnedLineNos: ReadonlySet<number>
}

function ComponentCode({ line }: { line: BomLine }) {
  if (!line.component_code) {
    return (
      <span className="italic text-muted-foreground">
        {line.component_text || 'chưa có mã'}
        {line.component_text ? ' (chưa có mã)' : ''}
      </span>
    )
  }
  const href = componentBomHref(line)
  if (!href) return <span>{line.component_code}</span>
  return (
    <Link
      to={href}
      className="text-primary hover:underline"
      title="Mở bản ruột của mã này"
      onClick={(e) => e.stopPropagation()}
    >
      {line.component_code} ↗
    </Link>
  )
}

/** Bản ghim của thành phần và mã cùng ruột (tên do máy chủ trả, BE-10); máy chủ cũ chưa trả tên thì hiện số id. */
function PinAndSameAs({ line }: { line: BomLine }) {
  const pin = line.component_bom_id ? `Ghim bản ${line.component_bom_code || `#${line.component_bom_id}`}` : ''
  const same = line.same_as_product_id
    ? `Cùng ruột ${line.same_as_product_code || `#${line.same_as_product_id}`}${line.same_as_product_name ? ` · ${line.same_as_product_name}` : ''}`
    : ''
  if (!pin && !same) return <span>—</span>
  return (
    <span className="space-y-0.5">
      {pin && <span className="block">{pin}</span>}
      {same && <span className="block text-muted-foreground">{same}</span>}
    </span>
  )
}

/** Dòng thành phần của một bản, chỉ đọc. Nạp đủ một lượt (tối đa 200 dòng) nên không phân trang. */
export function BomLinesTable({ lines, warnedLineNos }: BomLinesTableProps) {
  const columns = useMemo<DataTableColumn<BomLine>[]>(
    () => [
      {
        key: 'role',
        header: 'Vai',
        width: 140,
        hideable: false,
        cell: (l) => (
          <span className="inline-flex items-center gap-1">
            {warnedLineNos.has(l.line_no) && (
              <TriangleAlert className="size-3.5 shrink-0 text-warning" aria-label={`Dòng ${l.line_no} có cảnh báo`} />
            )}
            {l.line_role_label}
          </span>
        ),
      },
      { key: 'component_code', header: 'Mã thành phần', width: 150, wrap: true, cell: (l) => <ComponentCode line={l} /> },
      { key: 'component_name', header: 'Tên', width: 180, wrap: true, cell: (l) => l.component_name || <span>—</span> },
      { key: 'qty', header: 'Lượng', width: 100, align: 'right', cell: (l) => <BomDecimalCell value={l.qty} suffix={l.unit_name} /> },
      { key: 'qty_basis', header: 'Cách tính', width: 150, cell: (l) => l.qty_basis_label },
      { key: 'loss_pct', header: 'Hao hụt %', width: 80, align: 'right', cell: (l) => <BomDecimalCell value={l.loss_pct} /> },
      { key: 'supplied_by', header: 'Bên lo', width: 100, cell: (l) => l.supplied_by_label },
      { key: 'pin', header: 'Ghim bản / cùng ruột', width: 170, wrap: true, cell: (l) => <PinAndSameAs line={l} /> },
      { key: 'note', header: 'Ghi chú', width: 140, wrap: true, cell: (l) => l.note || <span>—</span> },
    ],
    [warnedLineNos],
  )

  return (
    <DataTable
      columns={columns}
      rows={lines}
      getRowId={(l) => l.id}
      idColumn={false}
      emptyMessage="Bản này chưa có dòng nào."
      storageKey="production.bom-lines"
      mobileCard={(l) => (
        <div className="space-y-0.5 text-sm">
          <div className="flex items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1 font-medium">
              {warnedLineNos.has(l.line_no) && <TriangleAlert className="size-3.5 text-warning" aria-hidden />}
              {l.line_role_label}
            </span>
            <BomDecimalCell value={l.qty} suffix={l.unit_name} />
          </div>
          <div>
            <ComponentCode line={l} />
            {l.component_name && <span className="text-muted-foreground"> · {l.component_name}</span>}
          </div>
          <p className="text-xs text-muted-foreground">
            {l.supplied_by_label} · {l.qty_basis_label}
          </p>
        </div>
      )}
    />
  )
}
