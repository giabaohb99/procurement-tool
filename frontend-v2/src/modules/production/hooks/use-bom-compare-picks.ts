import { useCallback, useMemo, useState } from 'react'

import type { BomSummary } from '../types/bom'

export interface BomPick {
  id: number
  code: string
  productId: number
  versionNo: number
}

const MAX_PICKS = 2

/**
 * Hai bản được tick để so (duoc-CR-824, B08) ở danh sách định mức. Tick bản thứ ba thì bản tick sớm nhất tự bỏ (luôn giữ hai bản gần nhất,
 * không bắt người dùng bỏ tay trước). Hai bản cùng mã sản phẩm thì bản số nhỏ là *bản cũ*; khác mã thì theo thứ tự tick. Lựa chọn giữ qua
 * các trang và bộ lọc của danh sách (chỉ lưu id, mã, số bản), mất khi rời màn.
 */
export function useBomComparePicks() {
  const [picks, setPicks] = useState<BomPick[]>([])

  const toggle = useCallback((bom: Pick<BomSummary, 'id' | 'code' | 'product_id' | 'version_no'>) => {
    setPicks((prev) => {
      if (prev.some((p) => p.id === bom.id)) return prev.filter((p) => p.id !== bom.id)
      const next = [...prev, { id: bom.id, code: bom.code, productId: bom.product_id, versionNo: bom.version_no }]
      return next.length > MAX_PICKS ? next.slice(next.length - MAX_PICKS) : next
    })
  }, [])
  const clear = useCallback(() => setPicks([]), [])

  /** `[bản cũ, bản mới]` khi đã đủ hai bản; ngược lại `null`. */
  const pair = useMemo<[BomPick, BomPick] | null>(() => {
    if (picks.length < MAX_PICKS) return null
    const [first, second] = picks
    return first.productId === second.productId && first.versionNo > second.versionNo ? [second, first] : [first, second]
  }, [picks])

  return { picks, pair, toggle, clear, isPicked: (id: number) => picks.some((p) => p.id === id) }
}
