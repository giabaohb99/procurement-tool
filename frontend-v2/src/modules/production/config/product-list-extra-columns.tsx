import { Check } from 'lucide-react'

import type { DataTableColumn } from '@/shared/data-table'
import { ProductLegalBadge } from '../components/legal-state-badge'
import type { Product } from '../types/product'

/**
 * Hai cột của danh sách mã thêm ở duoc-CR-824 (đợt 3b), tách khỏi `product-crud.tsx` cho gọn. Cả hai đọc trường máy chủ trả
 * khi gọi `include=bom,legal`; KHÔNG bật `sortable` vì máy chủ không nhận khóa xếp theo hai giá trị tính này.
 * - *Có định mức*: dấu tích khi mã có bản định mức đang hiệu lực, trống khi chưa có (không lộ công thức).
 * - *Pháp lý*: nhãn tình trạng tính từ giấy tờ (chín giá trị); trống khi máy chủ trả `null` vì người xem thiếu `legal_name.read`.
 *   Khác cột *Trạng thái pháp lý (người phụ trách đặt)* ở bộ lọc nâng cao: đó là ô tay, đây là kết quả tính.
 */
export const PRODUCT_LIST_EXTRA_COLUMNS: DataTableColumn<Product>[] = [
  {
    key: 'has_active_bom',
    header: 'Định mức',
    width: 90,
    align: 'center',
    cell: (p) =>
      p.has_active_bom ? (
        <Check className="mx-auto size-4 text-emerald-600" aria-label="Có định mức" />
      ) : (
        <span className="text-muted-foreground">—</span>
      ),
  },
  {
    key: 'legal_display',
    header: 'Pháp lý',
    width: 132,
    wrap: true,
    cell: (p) =>
      p.legal_display_label ? (
        <ProductLegalBadge display={p.legal_display} label={p.legal_display_label} wrap />
      ) : (
        <span className="text-muted-foreground">—</span>
      ),
  },
]
