import { describe, expect, it } from 'vitest'

import { canAccessRoute, visibleNavItems } from '@/app/router/module-visibility'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from './routes'

/** Chỉ có đúng các quyền được liệt kê. */
function only(...allowed: `${PermissionEntity}.${PermissionAction}`[]) {
  return (entity: PermissionEntity, action: PermissionAction) =>
    allowed.includes(`${entity}.${action}` as (typeof allowed)[number])
}

const LABEL = 'Hạn giấy tờ nơi gia công'

function hasItem(can: ReturnType<typeof only>) {
  const flat = visibleNavItems(productionModule, can).flatMap((i) => [i, ...(i.children ?? [])])
  return flat.some((i) => i.label === LABEL)
}

//  bao-CR-818 (rà cụm 2, N8): phòng Sản xuất (giấy phép) hoặc Thu mua (hợp đồng) đều mở được màn hạn giấy tờ.
describe('mục menu Hạn giấy tờ nơi gia công', () => {
  it.each([['supplier_license.read' as const], ['contract.read' as const]])('hiện với riêng %s', (perm) => {
    expect(hasItem(only(perm))).toBe(true)
    expect(canAccessRoute(productionModule, appRoutes.production.processorDocuments, only(perm))).toBe(true)
  })

  it('ẩn khi chỉ đọc được nhà cung cấp', () => {
    expect(hasItem(only('supplier.read'))).toBe(false)
    expect(canAccessRoute(productionModule, appRoutes.production.processorDocuments, only('supplier.read'))).toBe(false)
  })
})
