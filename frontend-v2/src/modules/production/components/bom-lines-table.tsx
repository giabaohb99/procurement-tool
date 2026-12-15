import { TriangleAlert } from 'lucide-react'
import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { cn } from '@/shared/utils/cn'
import type { BomLine } from '../types/bom'
import { getBomRoleStyle, isBlankDecimal } from '../utils/bom-display'
import { componentBomHref } from '../utils/bom-links'
import { BomDecimalCell } from './bom-decimal-cell'

interface BomLinesTableProps {
  lines: BomLine[]
  /** Số dòng (`line_no`) đang có cảnh báo riêng; gắn dấu cạnh vai của dòng đó. */
  warnedLineNos: ReadonlySet<number>
}

function RoleBadge({ line, warned }: { line: BomLine; warned: boolean }) {
  const { icon: Icon, className } = getBomRoleStyle(line.line_role)
  return (
    <span className="inline-flex items-center gap-1.5">
      <span className={cn('inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 text-xs font-medium', className)}>
        <Icon className="size-3.5 shrink-0" aria-hidden />
        {line.line_role_label}
      </span>
      {warned && <TriangleAlert className="size-3.5 shrink-0 text-warning" aria-label={`Dòng ${line.line_no} có cảnh báo`} />}
    </span>
  )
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
  if (!href) return <span className="font-medium">{line.component_code}</span>
  return (
    <Link to={href} className="font-medium text-primary hover:underline" title="Mở bản ruột của mã này" onClick={(e) => e.stopPropagation()}>
      {line.component_code} ↗
    </Link>
  )
}

/** Bên lo: bên mình là mặc định nên chữ nhạt; khách / nơi gia công lo thì đậm lên để không bỏ sót. */
function Supplier({ line }: { line: BomLine }) {
  const own = line.supplied_by === BOM_SUPPLIER_CODE.OWN || line.supplied_by === BOM_SUPPLIER_CODE.UNSET
  return <span className={own ? 'text-muted-foreground' : 'font-medium'}>{line.supplied_by_label}</span>
}

/** Bản ghim của thành phần và mã cùng ruột (tên do máy chủ trả, BE-10); máy chủ cũ chưa trả tên thì hiện số id. */
function pinText(line: BomLine): string {
  return line.component_bom_id ? `Ghim bản ${line.component_bom_code || `#${line.component_bom_id}`}` : ''
}
function sameText(line: BomLine): string {
  if (!line.same_as_product_id) return ''
  return `Cùng ruột ${line.same_as_product_code || `#${line.same_as_product_id}`}${line.same_as_product_name ? ` · ${line.same_as_product_name}` : ''}`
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
        mobileCard={(l) => (
          <div className="space-y-1 text-sm">
            <div className="flex items-center justify-between gap-2">
              <RoleBadge line={l} warned={warnedLineNos.has(l.line_no)} />
              <span className="font-medium"><BomDecimalCell value={l.qty} suffix={l.unit_name} /></span>
            </div>
            <div className="break-words">
              <ComponentCode line={l} />
              {l.component_name && <span className="text-muted-foreground"> · {l.component_name}</span>}
            </div>
            <p className="text-xs text-muted-foreground">
              {l.supplied_by_label} · {l.qty_basis_label}
              {!isBlankDecimal(l.loss_pct) && <> · hao hụt <BomDecimalCell value={l.loss_pct} />%</>}
            </p>
            {(pinText(l) || sameText(l)) && <p className="text-xs text-muted-foreground">{[pinText(l), sameText(l)].filter(Boolean).join(' · ')}</p>}
            {l.note && <p className="break-words text-xs text-muted-foreground">{l.note}</p>}
          </div>
        )}
      />
    </section>
  )
}
