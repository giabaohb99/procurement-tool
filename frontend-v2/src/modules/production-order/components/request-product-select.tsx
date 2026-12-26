import { useMemo, useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { useRequestProducts } from '../hooks/use-production-requests'
import type { RequestProductOption } from '../types/production-request'

interface RequestProductSelectProps {
  productId: number | null
  productCode: string
  ariaLabel: string
  invalid?: boolean
  onPick: (product: RequestProductOption) => void
}

/** Ô chọn mã hàng của dòng yêu cầu: danh mục hàng nghìn mã nên tìm ở máy chủ theo mã hoặc tên. */
export function RequestProductSelect({
  productId,
  productCode,
  ariaLabel,
  invalid,
  onPick,
}: RequestProductSelectProps) {
  const [keyword, setKeyword] = useState('')
  const { data: products } = useRequestProducts(useDebouncedValue(keyword, 250))

  const options = useMemo(() => {
    const rows = (products ?? []).map((product) => ({
      value: String(product.id),
      label: product.code,
      hint: product.name,
    }))
    //  Mã đang chọn có thể không nằm trong kết quả tìm: phải giữ lại, kẻo ô hiện id thay cho mã.
    const current = String(productId ?? '')
    return !productId || rows.some((row) => row.value === current)
      ? rows
      : [{ value: current, label: productCode, hint: '' }, ...rows]
  }, [products, productId, productCode])

  return (
    <SearchSelect
      size="sm"
      value={productId ? String(productId) : ''}
      options={options}
      placeholder="Chọn mã hàng"
      searchPlaceholder="Gõ mã hoặc tên hàng…"
      emptyMessage="Không tìm thấy mã hàng."
      ariaLabel={ariaLabel}
      className={cn('w-full', invalid && 'border-destructive')}
      onSearchChange={setKeyword}
      onChange={(value) => {
        const picked = products?.find((product) => String(product.id) === value)
        if (picked) onPick(picked)
      }}
    />
  )
}
