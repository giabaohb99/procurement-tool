import { TriangleAlert } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useSimilarProducts } from '../hooks/use-attributes'
import { toAttributePatch, type AttributeDraftMap } from '../utils/product-attribute-draft'

/** Dưới ngần này thuộc tính thì máy chủ không kết luận trùng, khỏi hỏi (`similar_service.MIN_ATTRIBUTES`). */
const MIN_ATTRIBUTES = 3

interface ProductSimilarWarningProps {
  itemGroup: string
  brandId: number | null
  hhCode: string
  drafts: AttributeDraftMap
}

/** Nhắc khi đã có mã cùng phân loại và giống hệt thuộc tính vừa nhập (SX-SP-12, duoc-CR-887). Chỉ nhắc, không chặn tạo. */
export function ProductSimilarWarning({ itemGroup, brandId, hhCode, drafts }: ProductSimilarWarningProps) {
  const items = toAttributePatch(drafts).filter((item) => !item.clear)
  //  Hoãn theo CHUỖI: mảng dựng mới mỗi lượt vẽ nên hoãn thẳng mảng thì không bao giờ yên.
  const key = useDebouncedValue(JSON.stringify({ item_group: itemGroup, brand_id: brandId, hh_code: hhCode, items }))
  const { data: found = [] } = useSimilarProducts(key, itemGroup !== '' && items.length >= MIN_ATTRIBUTES)
  if (found.length === 0) return null
  return (
    <div role="status" className="flex gap-2 rounded-lg border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200">
      <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div className="min-w-0 space-y-1">
        <p>Đã có mã giống hệt các thuộc tính này. Kiểm tra trước khi tạo để khỏi trùng:</p>
        <ul className="space-y-0.5">
          {found.map((p) => (
            <li key={p.id} className="break-words">
              <Link to={appRoutes.production.productDetail(p.id)} target="_blank" rel="noreferrer" className="font-semibold underline">{p.code}</Link> {p.name}
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
