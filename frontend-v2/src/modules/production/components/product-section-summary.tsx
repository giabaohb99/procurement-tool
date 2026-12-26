import { useProductSectionSummary } from '../hooks/use-product-section-summary'
import type { Product } from '../types/product'
import { describeLegalUsage } from '../utils/product-legal-usage'
import { describeSectionSummary, getTabCount, type SummarySectionKey, type SummaryTabKey } from '../utils/section-summary-text'

/** Số tóm tắt trên tiêu đề một thẻ gập. Mọi thẻ và tab dùng chung một truy vấn nên cả trang chỉ một lượt gọi. */
export function ProductSectionSummaryText({ productId, section }: { productId: number; section: SummarySectionKey }) {
  const { data, isError } = useProductSectionSummary(productId)
  return describeSectionSummary(section, isError ? undefined : data)
}

/** Con số nhỏ cạnh tên tab; không có gì hoặc không biết thì không vẽ. */
export function ProductTabCount({ productId, tab }: { productId: number; tab: SummaryTabKey }) {
  const { data, isError } = useProductSectionSummary(productId)
  const count = getTabCount(tab, isError ? undefined : data)
  if (count === null) return null
  return <span className="rounded-full bg-foreground/10 px-1.5 text-xs font-normal text-muted-foreground tabular-nums">{count}</span>
}

/** Pháp lý: tên đang gắn và cách loại hàng này dùng tên, có sẵn trên bản ghi. */
export function getLegalSummary(product: Product): string {
  return describeLegalUsage(product).summary
}
