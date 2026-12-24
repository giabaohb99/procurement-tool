import type { DataTableColumn } from '@/shared/data-table'
import type { AttributeTemplate } from '../api/attribute-template-api'

/** Một mẫu kèm câu tóm tắt các giá trị điền sẵn. */
export type AttributeTemplateRow = AttributeTemplate & { summary: string }

export const ATTRIBUTE_TEMPLATE_COLUMNS: DataTableColumn<AttributeTemplateRow>[] = [
  { key: 'name', header: 'Tên mẫu', width: 260, hideable: false, wrap: true, cell: (t) => <span className="font-medium">{t.name}</span> },
  { key: 'item_group', header: 'Phân loại hàng', width: 180, wrap: true, cell: (t) => t.item_group || '—' },
  { key: 'summary', header: 'Điền sẵn', width: 420, wrap: true, cell: (t) => t.summary },
]
