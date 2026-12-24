import { Info } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'

/**
 * Nhắc khi sửa thuộc tính đã có giá trị (duoc-CR-887; tài liệu 11 mục 4.1 luật 7: đổi chất liệu, kích thước, màu, hình dạng là mã mới). Chỉ nhắc
 * vì dữ liệu cũ còn sai, phải sửa lại được. Nút nhân bản mang theo phần vừa đổi sang mã mới, mã đang mở giữ nguyên.
 */
export function ProductNewCodeReminder({ productId, names, drafts }: { productId: number; names: string[]; drafts: AttributeDraftMap }) {
  if (names.length === 0) return null
  return (
    <div role="status" className="flex gap-2 rounded-lg border bg-muted/50 p-3 text-sm">
      <Info className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
      <p className="min-w-0">
        Bạn đang đổi <strong>{names.join(', ')}</strong>. Nếu mã này ghi sai thì cứ sửa rồi Lưu. Nếu là hàng khác thì cần mã mới:{' '}
        <Link to={appRoutes.production.productCopy(productId)} state={{ attributeDrafts: drafts }} className="font-medium text-primary hover:underline">Nhân bản thành mã mới</Link>
      </p>
    </div>
  )
}
