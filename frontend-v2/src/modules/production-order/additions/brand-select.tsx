import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'

/** Ô chọn thương hiệu của đơn lên trực tiếp. */
export function BrandSelect({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  const { data } = useQuery({ queryKey: ['production-additions', 'brands'], queryFn: () => apiGet<{ items: { id: number; name: string }[] }>('/api/product-brands', { params: { page_size: 200 } }), staleTime: 300_000 })
  const names = [...new Set([...(value ? [value] : []), ...(data?.items ?? []).map((item) => item.name)])]
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">Thương hiệu</Label>
      <SearchSelect clearable className="w-full" value={value} options={names.map((name) => ({ value: name, label: name }))} placeholder="Chọn thương hiệu" searchPlaceholder="Tìm thương hiệu…" ariaLabel="Thương hiệu" onChange={onChange} />
    </div>
  )
}
