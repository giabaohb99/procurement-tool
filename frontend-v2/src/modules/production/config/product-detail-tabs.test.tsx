import { describe, expect, it } from 'vitest'

import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import type { Product } from '../types/product'
import { PRODUCT_TABS } from './product-detail-tabs'

const isVisible = (key: string, itemRole: number, ...grants: string[]) => {
  const tab = PRODUCT_TABS.find((t) => t.key === key)!
  const can = (entity: PermissionEntity, action: PermissionAction) => grants.includes(`${entity}.${action}`)
  const product = { id: 1, item_role: itemRole } as Product
  return (!tab.permission || can(tab.permission.entity, tab.permission.action)) && (!tab.showWhen || tab.showWhen(product, can))
}

describe('PRODUCT_TABS (duoc-CR-927)', () => {
  it('gates every tab with its own key, so holding the other keys opens nothing', () => {
    const keys = PRODUCT_TABS.map((t) => t.permission?.entity)
    expect(keys).not.toContain(undefined)
    expect(new Set(keys).size).toBe(PRODUCT_TABS.length)
  })

  it('opens the bom tab only with the key of the content type of the item', () => {
    expect(isVisible('bom', ITEM_ROLE_CODE.FINISHED, 'bom.read')).toBe(true)
    for (const [role, key] of [[ITEM_ROLE_CODE.MATERIAL, 'bom_material'], [ITEM_ROLE_CODE.SEMI_FINISHED, 'bom_formula']] as const) {
      expect(isVisible('bom', role, 'bom.read')).toBe(false)
      expect(isVisible('bom', role, 'bom.read', `${key}.read`)).toBe(true)
      expect(isVisible('bom', role, `${key}.read`)).toBe(false)
    }
    expect(isVisible('bom', ITEM_ROLE_CODE.SEMI_FINISHED, 'bom.read', 'bom_material.read')).toBe(false)
  })
})
