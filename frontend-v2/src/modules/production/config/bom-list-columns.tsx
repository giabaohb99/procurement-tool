import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Checkbox } from '@/shared/ui/checkbox'
import { formatDate } from '@/shared/utils/format-date'
import { BomStatusBadge } from '../components/bom-status-badge'
import { BomValidityBadge } from '../components/bom-validity-badge'
import type { BomSummary } from '../types/bom'
import { whereUsedPlace } from '../utils/bom-where-used-display'

const dash = <span className="text-muted-foreground">—</span>
const date = (value: string | null) => (value ? formatDate(value) : dash)

/**
 * Cột bảng danh sách định mức (B05). Khóa cột TRÙNG khóa xếp của máy chủ (`code`, `product_code`, `version_no`, `status`,
 * `valid_from`, `updated_at`) nên bấm tiêu đề là xếp tại máy chủ; các cột khác không bật xếp (luật xếp cột mục 8).
 * Cột *Trạng thái* xếp theo mã số, đúng dòng đời (Nháp, Chờ duyệt, Hiệu lực, Hết hiệu lực).
 */
export function buildBomListColumns(pick?: { isPicked: (id: number) => boolean; toggle: (bom: BomSummary) => void }): DataTableColumn<BomSummary>[] {
  //  Cột tick chọn hai bản để so (B08). Chặn nổi bọt để tick không mở trang bản; `label` để bấm cạnh ô vuông cũng tick.
  const pickColumn: DataTableColumn<BomSummary>[] = pick
    ? [{
        key: 'pick', header: 'So', width: 56, align: 'center', hideable: false, defaultPinned: true,
        cell: (r) => (
          <label className="flex cursor-pointer items-center justify-center py-1" onClick={(e) => e.stopPropagation()}>
            <Checkbox checked={pick.isPicked(r.id)} aria-label={`Chọn ${r.code} để so sánh`} onCheckedChange={() => pick.toggle(r)} />
          </label>
        ),
      }]
    : []
  return [
    ...pickColumn,
    { key: 'code', header: 'Mã định mức', width: 200, sortable: true, hideable: false, cell: (r) => <span className="font-mono font-medium">{r.code}</span> },
    { key: 'product_code', header: 'Mã sản phẩm', width: 140, sortable: true, cell: (r) => <span className="font-mono">{r.product_code}</span> },
    { key: 'product_name', header: 'Tên sản phẩm', width: 260, wrap: true, cell: (r) => r.product_name },
    { key: 'version_no', header: 'Phiên bản', width: 120, align: 'right', sortable: true, cell: (r) => r.version_no },
    { key: 'status', header: 'Trạng thái', width: 125, sortable: true, cell: (r) => <span className="inline-flex flex-wrap gap-1"><BomStatusBadge status={r.status} label={r.status_label} /><BomValidityBadge bom={r} /></span> },
    { key: 'is_default', header: 'Bản mặc định', width: 140, cell: (r) => (r.is_default ? <Badge variant="secondary">Mặc định</Badge> : '') },
    { key: 'processor_name', header: 'Làm tại', width: 180, wrap: true, cell: (r) => whereUsedPlace(r) },
    { key: 'purpose_label', header: 'Mục đích', width: 100, cell: (r) => r.purpose_label },
    { key: 'carton_qty', header: 'Quy cách thùng', width: 135, align: 'right', cell: (r) => (Number(r.carton_qty) > 0 ? `${Number(r.carton_qty)}${r.base_unit_name ? ` ${r.base_unit_name}` : ''} / thùng` : dash) },
    { key: 'line_count', header: 'Số dòng', width: 90, align: 'right', cell: (r) => r.line_count },
    {
      key: 'unnamed_line_count', header: 'Dòng chưa có mã', width: 135, align: 'right',
      cell: (r) => (r.unnamed_line_count > 0 ? <span className="font-medium text-amber-700 dark:text-amber-400">{r.unnamed_line_count}</span> : 0),
    },
    { key: 'valid_from', header: 'Hiệu lực từ', width: 120, sortable: true, cell: (r) => date(r.valid_from) },
    { key: 'valid_to', header: 'Hiệu lực đến', width: 120, cell: (r) => date(r.valid_to) },
    { key: 'updated_at', header: 'Cập nhật lần cuối', width: 150, sortable: true, cell: (r) => date(r.updated_at) },
  ]
}
