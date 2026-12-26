import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { DataTableColumn } from '@/shared/data-table'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { ProductThumbnail } from '../components/product-thumbnail'
import type { Attribute } from '../types/attribute'
import type { FinderCondition, ProductFinderRow } from '../types/product-finder'
import { getAttributeValueText } from '../utils/attribute-display'
import { getProductBizTone } from '../utils/product-biz-status'
import { getSortKey, isActiveCondition } from '../utils/product-finder-conditions'

/** Cột của màn Tra theo thuộc tính: mỗi thuộc tính của phân loại một cột. Cột số chỉ bấm xếp được khi đang lọc theo nó (luật máy chủ). */
export function buildProductFinderColumns(attributes: readonly Attribute[], conditions: readonly FinderCondition[]): DataTableColumn<ProductFinderRow>[] {
  const sortable = new Set(conditions.filter((c) => c.kind === 'num_between' && isActiveCondition(c)).map((c) => c.attribute_id))
  return [
    { key: 'thumbnail', header: 'Ảnh', width: 56, cell: (r) => <ProductThumbnail product={r} className="size-8" /> },
    { key: 'code', header: 'Mã', width: 150, hideable: false, defaultPinned: true, sortable: true, cell: (r) => <span className="font-mono font-medium text-primary">{r.code}</span> },
    { key: 'name', header: 'Tên', width: 260, hideable: false, wrap: true, cell: (r) => r.name },
    ...attributes.map((a): DataTableColumn<ProductFinderRow> => {
      const isNumber = a.data_type === ATTRIBUTE_DATA_TYPE_CODE.NUMBER
      return {
        key: getSortKey(a.id),
        header: a.name,
        headerTitle: isNumber && !sortable.has(a.id) ? 'Lọc theo thuộc tính này thì xếp được' : undefined,
        width: 130,
        align: isNumber ? 'right' : 'left',
        sortable: sortable.has(a.id),
        cell: (r) => getAttributeValueText(r.values[a.id] ?? null),
      }
    }),
    { key: 'brand', header: 'Thương hiệu', width: 130, cell: (r) => r.brand_name },
    {
      key: 'biz_status', header: 'Trạng thái', width: 120,
      cell: (r) => <span className={cn('rounded-full px-2 py-0.5 text-xs font-medium', TONE_CLASS[getProductBizTone(r)])}>{r.biz_status_label}</span>,
    },
    { key: 'design_status', header: 'Thiết kế', width: 150, cell: (r) => (r.design_status ? r.design_status_label : '') },
  ]
}
