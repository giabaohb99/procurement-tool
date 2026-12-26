import type { DataTableColumn } from '@/shared/data-table'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { ProductThumbnail } from '../components/product-thumbnail'
import type { Attribute } from '../types/attribute'
import type { ProductFinderRow } from '../types/product-finder'
import { getAttributeValueText } from '../utils/attribute-display'
import { getProductBizTone } from '../utils/product-biz-status'

type KeywordRow = ProductFinderRow & { facts: { id: number; label: string; text: string }[] }

/** Các thuộc tính mã đã khai, dạng *Dung tích: 500 ML*. */
export function listRowFacts(row: ProductFinderRow, attributes: readonly Attribute[]): KeywordRow['facts'] {
  return attributes.flatMap((a) => {
    const text = getAttributeValueText(row.values[a.id] ?? null)
    return text ? [{ id: a.id, label: a.name, text }] : []
  })
}

/** Cột của bảng kết quả gõ tự do; tổng bề rộng vừa màn laptop 1280. */
export const PRODUCT_FINDER_KEYWORD_COLUMNS: DataTableColumn<KeywordRow>[] = [
  { key: 'thumbnail', header: 'Ảnh', width: 56, cell: (r) => <ProductThumbnail product={r} className="size-8" /> },
  { key: 'code', header: 'Mã', width: 130, hideable: false, sortable: true, cell: (r) => <span className="font-mono font-medium text-primary">{r.code}</span> },
  { key: 'name', header: 'Tên', width: 290, hideable: false, wrap: true, cell: (r) => r.name },
  { key: 'item_group', header: 'Phân loại', width: 110, wrap: true, cell: (r) => r.item_group },
  {
    key: 'facts', header: 'Thuộc tính', width: 230, wrap: true,
    cell: (r) => (
      <div className="flex flex-wrap gap-1">
        {r.facts.map((f) => (
          <span key={f.id} className="rounded bg-muted px-1.5 py-0.5 text-xs">
            <span className="text-muted-foreground">{f.label}</span> {f.text}
          </span>
        ))}
      </div>
    ),
  },
  { key: 'brand', header: 'Thương hiệu', width: 130, defaultHidden: true, cell: (r) => r.brand_name },
  {
    key: 'biz_status', header: 'Trạng thái', width: 115,
    cell: (r) => <span className={cn('rounded-full px-2 py-0.5 text-xs font-medium', TONE_CLASS[getProductBizTone(r)])}>{r.biz_status_label}</span>,
  },
]
