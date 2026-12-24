import { Loader2 } from 'lucide-react'
import { Navigate, useLocation } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { useStockLookup } from '../hooks/use-stock-matrix'
import { serialMatchTarget } from '../utils/serial-match'

/**
 * Màn *Số seri* `/inventory/serials` đã gỡ (chủ dự án chốt 24/12/2026): ô tìm Tồn kho và khối Số seri ở trang chi tiết mã đã đủ.
 * Link, dấu trang cũ không được ra trang trắng:
 * - có `q` mà Tồn kho ra đúng một mã nhờ số seri: mở thẳng chi tiết mã với `serial`, như khi quét ở ô tìm;
 * - có `q` mà không ra đúng một mã (seri lạ, mã đã hết tồn): sang Tồn kho với ô tìm điền sẵn, dòng báo seri đã ra hiện ở đó;
 * - không có `q`: sang Tồn kho.
 *
 * Chuyển bằng `replace` nên bấm Quay lại không về đường cũ rồi bị đẩy đi lần nữa.
 */
export function StockSerialsRedirect() {
  const { search } = useLocation()
  const keyword = new URLSearchParams(search).get('q')?.trim() ?? ''
  if (!keyword) return <Navigate to={appRoutes.inventory.stockLookup} replace />
  return <SerialKeywordRedirect keyword={keyword} />
}

function SerialKeywordRedirect({ keyword }: { keyword: string }) {
  const { data, isLoading, isError } = useStockLookup('item', { q: keyword, page: 1, page_size: 20 })
  if (isLoading) {
    return (
      <p className="flex items-center gap-2 p-6 text-sm text-muted-foreground">
        <Loader2 className="size-4 animate-spin" aria-hidden />
        Đang tìm seri {keyword}…
      </p>
    )
  }
  const target = isError ? null : serialMatchTarget(data, keyword)
  return (
    <Navigate to={target ?? `${appRoutes.inventory.stockLookup}?${new URLSearchParams({ q: keyword }).toString()}`} replace />
  )
}
