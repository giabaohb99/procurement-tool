import { useQueries } from '@tanstack/react-query'
import { Printer } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { getCrudDetailKey } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Input } from '@/shared/ui/input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { ProductLabel } from '../components/product-label'
import type { Product } from '../types/product'
import { canUseLinearBarcode, clampCopies, LABEL_SIZES, paginateLabels, parseLabelIds, type LabelKind } from '../utils/product-label'

/** Lề trang bằng 0 vì tem đã chừa mép; trình duyệt cũng không chen ngày giờ và đường dẫn vào tem. */
const printStyles = (page: string) => `
@page { size: ${page}; margin: 0; }
@media print {
  html, body { background: #fff !important; }
  .label-print-root { background: #fff !important; padding: 0 !important; min-height: 0 !important; }
  .label-page { box-shadow: none !important; margin: 0 !important; break-inside: avoid; }
  .label-page + .label-page { break-before: page; }
}`

/** Trang in tem sản phẩm (duoc-CR-889), `?ids=1,2`: chọn kiểu mã, khổ tem, số tem từng mã rồi in. Đứng ngoài khung phân hệ như các trang in khác. */
export function ProductLabelPrintPage() {
  const [params] = useSearchParams()
  const ids = parseLabelIds(params.get('ids'))
  const [kind, setKind] = useState<LabelKind>('qr')
  const [sizeValue, setSizeValue] = useState<string>(LABEL_SIZES[0].value)
  const [copies, setCopies] = useState<Record<number, number>>({})
  const results = useQueries({
    queries: ids.map((id) => ({ queryKey: getCrudDetailKey('/api/products', id), queryFn: () => apiGet<Product>(`/api/products/${id}`) })),
  })
  const products = results.flatMap((r) => (r.data ? [r.data] : []))
  const size = LABEL_SIZES.find((s) => s.value === sizeValue) ?? LABEL_SIZES[0]
  const pages = paginateLabels(products.map((item) => ({ item, copies: copies[item.id] ?? 1 })), size.perPage)
  const total = pages.reduce((sum, page) => sum + page.length, 0)
  const title = products.length === 1 ? `Tem ${products[0].code}` : 'Tem sản phẩm'

  //  Tên trang cũng là tên tệp khi người dùng lưu tem thành PDF.
  useEffect(() => {
    const previous = document.title
    document.title = title
    return () => {
      document.title = previous
    }
  }, [title])

  const qrOnly = kind === 'barcode' ? products.filter((p) => !canUseLinearBarcode(p.code)) : []

  if (results.some((r) => r.isLoading)) return <main className="min-h-dvh bg-slate-200 p-4"><Skeleton className="mx-auto h-40 max-w-3xl" /></main>
  if (products.length === 0) return <ErrorState title="Không có sản phẩm để in tem" description="Mã có thể đã bị xóa hoặc bạn không có quyền xem." />

  return (
    <main className="label-print-root min-h-dvh bg-slate-200 p-4">
      <style>{printStyles(size.page)}</style>
      <section aria-label="Tùy chọn in" className="mx-auto mb-4 max-w-3xl space-y-3 rounded-lg border bg-background p-4 print:hidden">
        <div className="flex flex-wrap items-center gap-2">
          <ToggleGroup type="single" variant="outline" value={kind} aria-label="Kiểu mã" onValueChange={(value) => value && setKind(value as LabelKind)}>
            <ToggleGroupItem value="qr" className="px-3">Mã QR</ToggleGroupItem>
            <ToggleGroupItem value="barcode" className="px-3">Mã vạch</ToggleGroupItem>
          </ToggleGroup>
          <SearchSelect className="w-60" ariaLabel="Khổ tem" value={sizeValue} onChange={(value) => value && setSizeValue(value)}
            options={LABEL_SIZES.map(({ value, label }) => ({ value, label }))} />
          <Button type="button" className="ml-auto" disabled={total === 0} onClick={() => window.print()}><Printer aria-hidden />In {total} tem</Button>
        </div>
        <ul className="divide-y border-t">
          {products.map((p) => (
            <li key={p.id} className="flex items-center gap-3 py-2 text-sm">
              <p className="min-w-0 flex-1"><span className="font-semibold">{p.code}</span> <span className="break-words text-muted-foreground">{p.name}</span></p>
              <Input type="number" inputMode="numeric" min={0} aria-label={`Số tem của ${p.code}`} className="w-20 text-right" value={copies[p.id] ?? 1}
                onChange={(event) => setCopies((current) => ({ ...current, [p.id]: clampCopies(event.target.value) }))} />
              <span className="text-muted-foreground">tem</span>
            </li>
          ))}
        </ul>
        {qrOnly.length > 0 && <p className="text-sm text-muted-foreground">In bằng mã QR vì mã quá dài hoặc có dấu: {qrOnly.map((p) => p.code).join(', ')}.</p>}
      </section>
      <div className="overflow-x-auto print:overflow-visible">
        {pages.map((page, index) => (
          <div key={index} className="label-page mx-auto mb-3 grid w-fit content-start bg-white shadow" style={{ gridTemplateColumns: `repeat(${size.columns}, ${size.width}mm)` }}>
            {page.map((p, at) => <ProductLabel key={at} product={p} kind={kind} size={size} />)}
          </div>
        ))}
      </div>
    </main>
  )
}
