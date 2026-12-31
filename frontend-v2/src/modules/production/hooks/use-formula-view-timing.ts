import { useEffect } from 'react'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import { formulaViewSessionApi } from '../api/formula-view-session-api'
import type { BomLine } from '../types/bom'
import { createFormulaViewTimer } from '../utils/formula-view-timer'

const FORMULA_ROLES: readonly number[] = [BOM_LINE_ROLE_CODE.INTERMEDIATE, BOM_LINE_ROLE_CODE.RAW_MATERIAL, BOM_LINE_ROLE_CODE.ADDITIVE]

export const isFormulaRole = (role: number): boolean => FORMULA_ROLES.includes(role)

/** Bản có dòng bán thành phẩm, nguyên liệu hoặc phụ gia thì mới có công thức (khớp `FORMULA_ROLES` của backend). */
export function hasFormulaLines(lines: readonly Pick<BomLine, 'line_role'>[]): boolean {
  return lines.some((l) => isFormulaRole(l.line_role))
}

/**
 * Đo thời lượng xem công thức của một bản (duoc-CR-818). Chỉ chạy khi hồ sơ không khai `formula_view_timing === false`,
 * người dùng có `bom.read` và bản có công thức. Phụ thuộc là `bomId` và cờ bật, KHÔNG phải đối tượng bản: tải lại bản
 * sau khi sửa dòng không mở phiên thứ hai. Trả `true` khi đang đo (để hiện dòng thông báo).
 */
export function useFormulaViewTiming(bomId: number, hasFormula: boolean): boolean {
  const { can } = usePermission()
  const flagOff = useAuthStore((s) => s.user?.formula_view_timing === false)
  const enabled = !flagOff && can('bom', 'read') && hasFormula && bomId > 0

  useEffect(() => {
    if (!enabled) return
    const timer = createFormulaViewTimer(bomId, formulaViewSessionApi)
    timer.start()
    return () => timer.stop()
  }, [bomId, enabled])

  return enabled
}
