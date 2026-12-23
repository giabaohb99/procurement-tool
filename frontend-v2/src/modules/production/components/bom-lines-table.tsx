import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { HelpHint } from '@/shared/ui/help-hint'
import type { BomLine } from '../types/bom'
import type { BomCost } from '../types/bom-cost'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomFactHelp } from './bom-fact-help'
import { BomLineCard } from './bom-line-card'
import { BomLineAmount, BomLinePrice } from './bom-line-price'
import { ComponentCode, RoleBadge, Supplier } from './bom-line-parts'
import { describeQtyUnit, type BomOutputBase } from '../utils/bom-qty-meaning'
import { pinText, sameText } from '../utils/bom-line-text'

interface BomLinesTableProps {
  lines: BomLine[]
  /** Lượng gốc + đơn vị gốc của bản, để lượng cần ghi đủ *1 Cái / Chai*. */
  output: BomOutputBase
  /** Số dòng (`line_no`) đang có cảnh báo riêng; gắn dấu cạnh vai của dòng đó. */
  warnedLineNos: ReadonlySet<number>
  /** Có (người được xem giá thành) thì thêm hai cột Đơn giá và tiền cho 1 đơn vị thành phẩm. */
  cost?: BomCost
}

const PRICE_HINT =
  'Báo giá mới nhất của nhà cung cấp; không có báo giá thì lấy giá lần mua gần nhất, theo đơn mua hàng trên ERP và sổ mua hàng Misa. Giá chưa VAT. Mã chưa mua lần nào mà có định mức riêng thì tính từ định mức đó. Dưới mỗi giá ghi rõ ngày, số đơn mua và nhà cung cấp; bấm số đơn để mở đơn.'

function amountHint(unitName: string): string {
  return `Tiền của dòng để làm ra 1 ${unitName}: lượng cần (cộng hao hụt) nhân đơn giá. Thứ tính theo thùng thì chia đều cho số ${unitName} trong thùng. Khách hoặc nơi gia công lo thì không tính.`
}

function HintedHeader({ label, hint }: { label: string; hint: string }) {
  return (
    <span className="inline-flex items-center gap-1">
      {label}
      <HelpHint label={`Giải thích ${label}`}>{hint}</HelpHint>
    </span>
  )
}

/** Mã, tên và ghim bản / cùng ruột chung một ô: để rời ba cột thì thêm cột tiền là bảng phải cuộn ngang. */
function Component({ line }: { line: BomLine }) {
  const link = [pinText(line), sameText(line)].filter(Boolean).join(' · ')
  return (
    <span className="block space-y-0.5">
      <span className="block"><ComponentCode line={line} /></span>
      {line.component_name && <span className="line-clamp-2 text-xs text-foreground/80" title={line.component_name}>{line.component_name}</span>}
      {link && <span className="block text-xs text-muted-foreground">{link}</span>}
    </span>
  )
}

/**
 * Dòng thành phần của một bản, chỉ đọc. Nạp đủ một lượt (tối đa 200 dòng) nên không phân trang. Cột nào MỌI dòng đều trống
 * (hao hụt, ghi chú) thì không dựng. Không có cột *Cách tính*: lượng đã ghi đủ *1 Cái / Chai* hay *1 Cái / thùng*.
 * Mọi cột `hideable: false` để bảng không đẻ thêm thanh công cụ riêng (Tải lại, Cột) lạc lõng trong thẻ chi tiết.
 */
export function BomLinesTable({ lines, output, warnedLineNos, cost }: BomLinesTableProps) {
  const shape = useMemo(() => {
    return {
      hasLoss: lines.some((l) => !isBlankDecimal(l.loss_pct)),
      hasNote: lines.some((l) => l.note),
    }
  }, [lines])

  const columns = useMemo<DataTableColumn<BomLine>[]>(() => {
    const cols: DataTableColumn<BomLine>[] = [
      { key: 'role', header: 'Vai', width: 190, hideable: false, cell: (l) => <RoleBadge line={l} warned={warnedLineNos.has(l.line_no)} /> },
      { key: 'component_code', header: 'Thành phần', width: 250, hideable: false, wrap: true, cell: (l) => <Component line={l} /> },
    ]
    cols.push({ key: 'qty', header: 'Lượng cần', width: 150, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.qty} suffix={describeQtyUnit(l.unit_name, l.qty_basis, output)} /> })
    if (shape.hasLoss) cols.push({ key: 'loss_pct', header: 'Hao hụt %', width: 95, align: 'right', hideable: false, cell: (l) => <BomDecimalCell value={l.loss_pct} /> })
    if (cost) {
      cols.push({ key: 'price', header: 'Đơn giá', headerContent: <HintedHeader label="Đơn giá" hint={PRICE_HINT} />, width: 180, align: 'right', hideable: false, wrap: true, cell: (l) => <BomLinePrice line={l} cost={cost} /> })
      const amountLabel = `Tiền / ${cost.unit_name}`
      cols.push({ key: 'amount', header: amountLabel, headerContent: <HintedHeader label={amountLabel} hint={amountHint(cost.unit_name)} />, width: 120, align: 'right', hideable: false, cell: (l) => <BomLineAmount line={l} cost={cost} /> })
    }
    cols.push({ key: 'supplied_by', header: 'Bên lo', width: 110, hideable: false, cell: (l) => <Supplier line={l} /> })
    if (shape.hasNote) cols.push({ key: 'note', header: 'Ghi chú', width: 160, hideable: false, wrap: true, cell: (l) => l.note || <span>—</span> })
    return cols
  }, [warnedLineNos, shape, output, cost])

  return (
    <section className="space-y-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h4 className="text-sm font-semibold">
          Dòng thành phần <span className="font-normal text-muted-foreground tabular-nums">({lines.length})</span>
        </h4>
        {/* Điện thoại là dạng thẻ, không có tiêu đề cột để gắn dấu hỏi. */}
        {cost && <BomFactHelp hints={[{ label: 'Đơn giá', text: PRICE_HINT }, { label: `Tiền / ${cost.unit_name}`, text: amountHint(cost.unit_name) }]} />}
      </div>
      <DataTable
        columns={columns}
        rows={lines}
        getRowId={(l) => l.id}
        idColumn={false}
        emptyMessage="Bản này chưa có dòng nào."
        storageKey="production.bom-lines-v3"
        mobileCard={(l) => <BomLineCard line={l} output={output} warned={warnedLineNos.has(l.line_no)} cost={cost} />}
      />
    </section>
  )
}
