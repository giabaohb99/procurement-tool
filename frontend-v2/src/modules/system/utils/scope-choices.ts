import type { PermissionOption } from '@/modules/hr/types/role'

/** Bậc có nghĩa với đối tượng chỉ lọc theo người lập: *Của tôi* và *Tất cả*. */
const OWNER_ONLY_SCOPES = new Set(['own', 'all'])

/** Các bậc phạm vi mời chọn ở một dòng. Bậc ĐANG LƯU luôn có mặt, kể cả khi không còn hợp, để ô chọn không trống. */
export function listScopeChoices(scopes: PermissionOption[], ownerOnly: boolean, current: string): PermissionOption[] {
  return ownerOnly ? scopes.filter((s) => OWNER_ONLY_SCOPES.has(s.key) || s.key === current) : scopes
}
