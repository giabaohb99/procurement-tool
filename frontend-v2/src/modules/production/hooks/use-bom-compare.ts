import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { diffBoms } from '../utils/bom-diff'
import { hasFormulaLines, useFormulaViewTiming } from './use-formula-view-timing'
import { useBom } from './use-boms'

/**
 * Nạp hai bản để so (duoc-CR-824, B08) bằng đúng đường chi tiết bản (`GET /api/boms/{id}`, cùng khóa truy vấn với trang bản nên mở lại
 * từ bộ nhớ đệm): mỗi lượt đọc ghi dấu *xem công thức* như mở bản thường, và mỗi bản có phiên đo thời lượng riêng (CR-818).
 * `a` là bản cũ, `b` là bản mới; id không hợp lệ (0) thì không gọi gì.
 */
export function useBomCompare(aId: number, bId: number) {
  const { can } = usePermission()
  const enabled = can('bom', 'read') && aId > 0 && bId > 0 && aId !== bId
  const a = useBom(enabled ? aId : null, { enabled })
  const b = useBom(enabled ? bId : null, { enabled })
  useFormulaViewTiming(enabled && a.data ? aId : 0, a.data ? hasFormulaLines(a.data.lines) : false)
  useFormulaViewTiming(enabled && b.data ? bId : 0, b.data ? hasFormulaLines(b.data.lines) : false)
  const diff = useMemo(() => (a.data && b.data ? diffBoms(a.data, b.data) : null), [a.data, b.data])
  return {
    a: a.data,
    b: b.data,
    diff,
    isLoading: enabled && (a.isLoading || b.isLoading),
    isError: a.isError || b.isError,
    refetch: () => { void a.refetch(); void b.refetch() },
  }
}
