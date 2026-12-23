import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { BomCardChip } from './bom-card-chip'
import type { ChangedField, DiffKind, DiffRow } from '../utils/bom-diff'
import { componentText, DIFF_KIND_LABEL, DIFF_ROW_CLASS, fieldPair } from '../utils/bom-compare-display'

const KIND_BADGE: Readonly<Record<DiffKind, string>> = {
  added: 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300',
  removed: 'bg-red-500/15 text-red-700 dark:text-red-300',
  changed: 'bg-amber-500/20 text-amber-800 dark:text-amber-300',
  same: 'bg-muted text-muted-foreground',
}

export function KindBadge({ kind }: { kind: DiffKind }) {
  return <Badge variant="outline" className={cn('border-transparent', KIND_BADGE[kind])}>{DIFF_KIND_LABEL[kind]}</Badge>
}

/** Một ô: ô đổi hiện `cũ → mới` (cũ gạch ngang); ô không đổi hiện giá trị đang có; trống hiện gạch. */
export function PairText({ row, field }: { row: DiffRow; field: ChangedField }) {
  const { before, after, changed } = fieldPair(row, field)
  if (changed) {
    return (
      <span className="tabular-nums">
        <span className="text-muted-foreground line-through">{before || '—'}</span>
        <span aria-hidden> → </span>
        <span className="sr-only"> đổi thành </span>
        <span className="font-semibold">{after || '—'}</span>
      </span>
    )
  }
  const value = after || before
  return <span className="tabular-nums">{value || '—'}</span>
}

export function ComponentText({ row }: { row: DiffRow }) {
  const { code, name } = componentText(row.after ?? row.before)
  return (
    <span className="block min-w-0">
      {code ? <span className="font-mono font-medium">{code}</span> : <span className="italic text-muted-foreground">{name}</span>}
      {code && name && <span className="block text-xs text-muted-foreground">{name}</span>}
    </span>
  )
}

const FIELD_COLUMNS: { field: ChangedField; header: string; width: number; align?: 'right' }[] = [
  { field: 'qty', header: 'Lượng cần', width: 150, align: 'right' },
  { field: 'qty_basis', header: 'Cách tính', width: 150 },
  { field: 'unit', header: 'Đơn vị', width: 110 },
  { field: 'density', header: 'Tỷ trọng', width: 110, align: 'right' },
  { field: 'loss_pct', header: 'Hao hụt %', width: 110, align: 'right' },
  { field: 'supplied_by', header: 'Bên lo', width: 130 },
  { field: 'pin', header: 'Ghim bản', width: 150 },
  { field: 'same_as', header: 'Mã cùng ruột', width: 150 },
  { field: 'note', header: 'Ghi chú', width: 200 },
]

/** Bảng so từng dòng (khổ rộng) và thẻ từng dòng (điện thoại). Hàng tô xanh khi thêm, đỏ khi bỏ, vàng khi đổi. */
export function BomCompareTable({ rows }: { rows: DiffRow[] }) {
  const columns = useMemo<DataTableColumn<DiffRow>[]>(
    () => [
      { key: 'kind', header: 'Thay đổi', width: 100, hideable: false, cell: (r) => <KindBadge kind={r.kind} /> },
      { key: 'role', header: 'Vai', width: 150, wrap: true, hideable: false, cell: (r) => (r.after ?? r.before)?.line_role_label ?? '' },
      { key: 'component', header: 'Mã thành phần', width: 240, wrap: true, hideable: false, cell: (r) => <ComponentText row={r} /> },
      ...FIELD_COLUMNS.map<DataTableColumn<DiffRow>>((c) => ({
        key: c.field, header: c.header, width: c.width, align: c.align, wrap: true, cell: (r) => <PairText row={r} field={c.field} />,
      })),
    ],
    [],
  )
  return (
    <DataTable
      columns={columns}
      rows={rows}
      getRowId={(r) => r.id}
      idColumn={false}
      rowClassName={(r) => DIFF_ROW_CLASS[r.kind]}
      storageKey="production.bom-compare"
      emptyMessage="Không có dòng nào để hiện."
      mobileCard={(r) => <BomCompareCard row={r} />}
    />
  )
}

const CARD_FIELDS: ChangedField[] = ['qty', 'qty_basis', 'unit', 'density', 'loss_pct', 'supplied_by', 'pin', 'same_as', 'note']
const CARD_LABEL: Record<ChangedField, string> = {
  qty: 'Lượng cần', qty_basis: 'Cách tính', unit: 'Đơn vị', density: 'Tỷ trọng', loss_pct: 'Hao hụt %', supplied_by: 'Bên lo', pin: 'Ghim bản', same_as: 'Mã cùng ruột', note: 'Ghi chú',
}

/**
 * Thẻ một dòng ở khổ điện thoại (duoc-CR-838, cùng ngôn ngữ thẻ danh sách): đầu thẻ là mã thành phần + nhãn Thêm / Bỏ / Đổi / Giống;
 * dòng Đổi kể từng ô đổi trên một hàng `Nhãn  cũ → mới`; dòng Thêm, Bỏ, Giống gom các ô có giá trị thành chip.
 */
export function BomCompareCard({ row }: { row: DiffRow }) {
  const shown = CARD_FIELDS.filter((f) => (row.kind === 'changed' ? row.changed.includes(f) : fieldPair(row, f).after || fieldPair(row, f).before))
  const role = (row.after ?? row.before)?.line_role_label
  return (
    <div className="space-y-1.5">
      <div className="flex items-start justify-between gap-2">
        <ComponentText row={row} />
        <span className="shrink-0"><KindBadge kind={row.kind} /></span>
      </div>
      {row.kind === 'changed' ? (
        <ul className="space-y-1 rounded-md bg-amber-500/10 px-2 py-1.5">
          {shown.map((f) => (
            <li key={f} className="flex items-baseline gap-2 text-sm">
              <span className="w-24 shrink-0 text-xs text-foreground/70">{CARD_LABEL[f]}</span>
              <span className="min-w-0 break-words [overflow-wrap:anywhere]"><PairText row={row} field={f} /></span>
            </li>
          ))}
        </ul>
      ) : (
        <div className="flex flex-wrap gap-1.5">
          {role && <BomCardChip>{role}</BomCardChip>}
          {shown.map((f) => <BomCardChip key={f} label={CARD_LABEL[f]}><PairText row={row} field={f} /></BomCardChip>)}
        </div>
      )}
      {row.kind === 'changed' && role && <p className="text-xs text-foreground/70">{role}</p>}
    </div>
  )
}
