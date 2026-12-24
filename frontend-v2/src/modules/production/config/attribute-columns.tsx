import type { DataTableColumn } from '@/shared/data-table'
import { formatDateTime } from '@/shared/utils/format-date'
import { ActiveStateBadge } from '../components/active-state-badge'
import { AttributeSampleCell } from '../components/attribute-sample-cell'
import type { Attribute, AttributeGroupRef } from '../types/attribute'
import { getAttributeTypeText, getGroupSummary } from '../utils/attribute-display'
import { REST_SECTION_NAME } from '../utils/attribute-section'

/** Một dòng của danh sách: thuộc tính ghép với số liệu dùng. */
export type AttributeRow = Attribute & { product_count: number; groups: AttributeGroupRef[]; top_options: string[] }

export const ATTRIBUTE_COLUMNS: DataTableColumn<AttributeRow>[] = [
  {
    key: 'name', header: 'Thuộc tính', width: 150, sortable: true, hideable: false,
    cell: (a) => (
      <span className="block">
        <span className="block font-medium">{a.name}</span>
        <span className="block text-xs text-muted-foreground">{getAttributeTypeText(a)}</span>
      </span>
    ),
  },
  { key: 'samples', header: 'Lựa chọn', width: 274, wrap: true, cell: (a) => <AttributeSampleCell attribute={a} /> },
  {
    key: 'groups', header: 'Dùng cho phân loại', width: 170, wrap: true,
    cell: (a) => a.groups.length > 0
      ? <span title={a.groups.map((g) => g.name).join(', ')}>{getGroupSummary(a.groups, 2)}</span>
      : <span className="text-muted-foreground">Chưa gắn</span>,
  },
  {
    key: 'product_count', header: 'Số mã', width: 96, align: 'right', sortable: true, sortDescFirst: true,
    cell: (a) => a.product_count > 0 ? a.product_count.toLocaleString('vi-VN') : <span className="text-muted-foreground">Chưa có</span>,
  },
  { key: 'section', header: 'Nhóm', width: 120, defaultHidden: true, sortable: true, cell: (a) => a.section?.name ?? <span className="text-muted-foreground">{REST_SECTION_NAME}</span> },
  { key: 'is_active', header: 'Trạng thái', width: 110, sortable: true, cell: (a) => <ActiveStateBadge active={a.is_active} /> },
  { key: 'updated_at', header: 'Cập nhật lúc', width: 140, sortable: true, sortDescFirst: true, cell: (a) => formatDateTime(a.updated_at) || '—' },
]

/** Xếp tại trình duyệt vì danh sách nạp đủ mọi dòng. */
export function sortAttributeRows(rows: AttributeRow[], sortBy: string, sortDir: 'asc' | 'desc'): AttributeRow[] {
  if (!sortBy) return rows
  const sign = sortDir === 'desc' ? -1 : 1
  return [...rows].sort((a, b) => {
    if (sortBy === 'product_count') return sign * (a.product_count - b.product_count) || a.id - b.id
    //  Đang dùng đứng trước Ngừng khi xếp tăng.
    if (sortBy === 'is_active') return sign * (Number(b.is_active) - Number(a.is_active)) || a.id - b.id
    if (sortBy === 'updated_at') return sign * (a.updated_at ?? '').localeCompare(b.updated_at ?? '') || a.id - b.id
    if (sortBy === 'section') {
      //  Chưa xếp nhóm luôn xuống cuối, cả hai chiều.
      if (!a.section || !b.section) return Number(!a.section) - Number(!b.section) || a.id - b.id
      return sign * a.section.name.localeCompare(b.section.name, 'vi') || a.id - b.id
    }
    return sign * a.name.localeCompare(b.name, 'vi') || a.id - b.id
  })
}
