import type { ProductSectionSummary } from '../types/product-section-summary'

const formatCount = (value: number) => value.toLocaleString('vi-VN')

export type SummarySectionKey = 'supplier-codes' | 'files'
export type SummaryTabKey = 'boms' | 'where_used' | 'purchases'

/** Con số cạnh tên tab. `null` khi bằng 0 hoặc KHÔNG BIẾT (đang tải, lỗi, thiếu quyền): tab chỉ còn tên. */
export function getTabCount(key: SummaryTabKey, data: ProductSectionSummary | undefined): string | null {
  const value = key === 'boms' ? data?.boms?.total : data?.[key]
  return value ? formatCount(value) : null
}

/**
 * Chữ tóm tắt trên tiêu đề một thẻ gập của trang mã. Trả `null` khi không biết để thẻ chỉ còn tên: hiện số 0 lúc đó là nói sai.
 * *Chưa có* chỉ dùng khi máy chủ thật sự đếm ra 0.
 */
export function describeSectionSummary(key: SummarySectionKey, data: ProductSectionSummary | undefined): string | null {
  if (!data) return null
  switch (key) {
    case 'supplier-codes': {
      if (!data.supplier_codes) return null
      const { total, pending } = data.supplier_codes
      if (total === 0) return 'Chưa có'
      return `${formatCount(total)} cặp mã${pending > 0 ? `, ${formatCount(pending)} chờ duyệt` : ''}`
    }
    case 'files':
      return data.files > 0 ? `${formatCount(data.files)} tệp` : 'Chưa có'
  }
}
