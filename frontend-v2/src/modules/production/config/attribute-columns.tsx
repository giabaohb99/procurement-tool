import type { DataTableColumn } from '@/shared/data-table'
import { ActiveStateBadge } from '../components/active-state-badge'
import { AttributeSampleCell } from '../components/attribute-sample-cell'
import type { Attribute, AttributeGroupRef } from '../types/attribute'
import { getAttributeTypeText, getGroupSummary } from '../utils/attribute-display'

/** Một dòng của danh sách: thuộc tính ghép với số liệu dùng. */
export type AttributeRow = Attribute & { product_count: number; groups: AttributeGroupRef[]; top_options: string[] }

export const ATTRIBUTE_COLUMNS: DataTableColumn<AttributeRow>[] = [
  {
    key: 'name', header: 'Thuộc tính', width: 160, sortable: true, hideable: false,
    cell: (a) => (
      <span className="block">
        <span className="flex items-center gap-2 font-medium">
          {a.name}
          {!a.is_active && <ActiveStateBadge active={false} />}
        </span>
        <span className="block text-xs text-muted-foreground">{getAttributeTypeText(a)}</span>
      </span>
    ),
  },
  { key: 'samples', header: 'Lựa chọn', width: 420, wrap: true, cell: (a) => <AttributeSampleCell attribute={a} /> },
  {
    key: 'groups', header: 'Dùng cho phân loại', width: 200, wrap: true,
    cell: (a) => a.groups.length > 0
      ? <span title={a.groups.map((g) => g.name).join(', ')}>{getGroupSummary(a.groups, 2)}</span>
      : <span className="text-muted-foreground">Chưa gắn</span>,
  },
  {
    key: 'product_count', header: 'Số mã', width: 100, align: 'right', sortable: true, sortDescFirst: true,
    cell: (a) => a.product_count > 0 ? a.product_count.toLocaleString('vi-VN') : <span className="text-muted-foreground">Chưa có</span>,
  },
]

/** Xếp tại trình duyệt vì danh sách nạp đủ mọi dòng. */
export function sortAttributeRows(rows: AttributeRow[], sortBy: string, sortDir: 'asc' | 'desc'): AttributeRow[] {
  if (!sortBy) return rows
  const sign = sortDir === 'desc' ? -1 : 1
  return [...rows].sort((a, b) => {
    if (sortBy === 'product_count') return sign * (a.product_count - b.product_count) || a.id - b.id
    return sign * a.name.localeCompare(b.name, 'vi') || a.id - b.id
  })
}
