import { useQueries } from '@tanstack/react-query'

import { usePermission } from '@/core/authorization/use-permission'
import { stockMatrixApi } from '@/modules/inventory/api/stock-matrix-api'

/** Hàng dùng được của một mã ở một kho, của một thương hiệu. `brand` trống là hàng dùng chung. */
export interface Source { code: string; site: string; brand: string; qty: number }
export interface Take extends Source { take: number; /** Đúng thương hiệu đang làm, hoặc hàng dùng chung. */ own: boolean }

export const isOwn = (source: Source, brand: string) => !brand || !source.brand || source.brand === brand
export const sumQty = (rows: { qty: number }[]) => rows.reduce((sum, row) => sum + row.qty, 0)

/**
 * Gợi ý lấy vật tư từ đâu: đúng thương hiệu trước, thiếu mới tới hàng của thương hiệu khác; trong mỗi nhóm lấy kho nhiều hàng
 * trước để ít phải đi nhiều nơi. Chỉ là gợi ý, không giữ hàng.
 */
export function suggestSources(need: number, sources: Source[], brand: string): { takes: Take[]; missing: number } {
  let left = need
  const takes = sources
    .map((source) => ({ ...source, own: isOwn(source, brand), take: 0 }))
    .sort((a, b) => Number(b.own) - Number(a.own) || b.qty - a.qty)
    .map((source) => {
      const take = Math.max(0, Math.min(left, source.qty))
      left -= take
      return { ...source, take }
    })
  return { takes, missing: Math.max(0, Math.round(left * 1000) / 1000) }
}

/** Số làm được với hàng của một thương hiệu, và vật tư hết trước nhất. `per` là lượng cần cho một sản phẩm. */
export function makeable(lines: { code: string; name: string; per: number }[], sourcesOf: (code: string) => Source[], brand: string): { qty: number; limit: string } | null {
  const rows = lines.filter((line) => line.per > 0).map((line) => ({ limit: line.name, qty: Math.floor(sumQty(sourcesOf(line.code).filter((source) => isOwn(source, brand))) / line.per) }))
  return rows.length ? rows.reduce((least, row) => (row.qty < least.qty ? row : least)) : null
}

const USABLE = 1
/** Hàng dùng được của các mã, theo từng kho và thương hiệu. Vai không có quyền xem kho thì `allowed` là false và không gọi. */
export function useSources(codes: string[]) {
  const { can } = usePermission()
  const allowed = can('stock', 'read')
  const results = useQueries({
    queries: codes.map((code) => ({
      queryKey: ['production-additions', 'sources', code],
      queryFn: () => stockMatrixApi.lookup('sub', { q: code, page: 1, page_size: 100 }),
      staleTime: 60_000,
      enabled: allowed,
    })),
  })
  const sourcesOf = (code: string): Source[] => {
    const merged = new Map<string, Source>()
    for (const row of results[codes.indexOf(code)]?.data?.items ?? []) {
      if (row.product_code !== code || row.sub_kind !== USABLE || !(Number(row.qty) > 0)) continue
      const source = { code, site: row.site_name ?? '', brand: row.brand_name ?? '', qty: Number(row.qty) }
      const key = `${source.site}|${source.brand}`
      merged.set(key, { ...source, qty: source.qty + (merged.get(key)?.qty ?? 0) })
    }
    return [...merged.values()].sort((a, b) => b.qty - a.qty)
  }
  return { allowed, loading: allowed && results.some((result) => result.isLoading), sourcesOf }
}
