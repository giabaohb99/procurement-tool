import { describe, expect, it } from 'vitest'

import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { BOM_LINE_ROLE_CODE, ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import type { Product } from '../types/product'
import { listBomLineRoleOptions } from '../utils/bom-line-role-options'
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

  it('hides the whole bom tab of materials and semi-finished products without bom_formula', () => {
    for (const role of [ITEM_ROLE_CODE.MATERIAL, ITEM_ROLE_CODE.SEMI_FINISHED]) {
      expect(isVisible('bom', role, 'bom.read')).toBe(false)
      expect(isVisible('bom', role, 'bom.read', 'bom_formula.read')).toBe(true)
      expect(isVisible('bom', role, 'bom_formula.read')).toBe(false)
    }
    expect(isVisible('bom', ITEM_ROLE_CODE.FINISHED, 'bom.read')).toBe(true)
  })

  it('offers formula line roles only to people who may see them', () => {
    const formula = [BOM_LINE_ROLE_CODE.INTERMEDIATE, BOM_LINE_ROLE_CODE.RAW_MATERIAL, BOM_LINE_ROLE_CODE.ADDITIVE].map(String)
    const values = (allowed: boolean) => listBomLineRoleOptions(allowed).map((o) => String(o.value))
    expect(values(true)).toEqual(expect.arrayContaining(formula))
    expect(values(false).filter((v) => formula.includes(v))).toEqual([])
    expect(values(false)).toContain(String(BOM_LINE_ROLE_CODE.CONTAINER))
  })
})
