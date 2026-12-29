import type { DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import type { BomSummary } from '../types/bom'
import { buildBomListColumns } from './bom-list-columns'

/** Cột mượn nguyên của màn *Định mức*, chỉ thu hẹp cho vừa bảng không cuộn ngang. */
const REUSED_WIDTHS: Record<string, number> = { code: 190, version_no: 110, status: 120, is_default: 130, processor_name: 130 }

const formatRange = ({ valid_from: from, valid_to: to }: BomSummary) => {
  if (!from && !to) return ''
  return `${from ? formatDate(from) : '...'} - ${to ? formatDate(to) : '...'}`
}

/** Cột bảng *Định mức đang dùng* của một bộ hao hụt (duoc-CR-924): mã và tên sản phẩm chung một ô, hiệu lực từ và đến chung một ô. */
export function buildWasteSetBomColumns(): DataTableColumn<BomSummary>[] {
  const [code, ...rest] = buildBomListColumns().filter((c) => c.key in REUSED_WIDTHS).map((c) => ({ ...c, width: REUSED_WIDTHS[c.key] }))
  return [
    code,
    {
      key: 'product_code', header: 'Sản phẩm', width: 230, wrap: true, sortable: true,
      cell: (b) => (
        <>
          <span className="block font-mono text-xs text-muted-foreground">{b.product_code}</span>
          {b.product_name}
        </>
      ),
    },
    ...rest,
    { key: 'valid_from', header: 'Hiệu lực', width: 190, sortable: true, cell: formatRange },
  ]
}
