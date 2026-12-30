import { describe, expect, it } from 'vitest'

import { ENTITIES } from '@/core/authorization/permission-types'
import { BOM_CONTENT_TYPES, BOM_LINE_ROLE, BOM_LINE_ROLE_CODE, ITEM_ROLE } from '@/shared/constants/statuses'
import { canReadProductBom, isBomHeaderFieldLocked, listBomLineRoleOptions, listEditableBomTypes } from './bom-content-access'

const only = (...keys: string[]) => (entity: string, action: string) => keys.includes(`${entity}.${action}`)
const values = (editable: string[]) => listBomLineRoleOptions(editable).map((o) => Number(o.value))

describe('bom content types (duoc-CR-933)', () => {
  it('declares a permission key for every type and puts every role in exactly one type', () => {
    expect(BOM_CONTENT_TYPES.filter((t) => !(ENTITIES as readonly string[]).includes(t.entity))).toEqual([])
    const sorted = (list: readonly number[]) => [...list].sort((a, b) => a - b)
    expect(sorted(BOM_CONTENT_TYPES.flatMap((t) => [...t.line_roles]))).toEqual(sorted(BOM_LINE_ROLE.map((o) => Number(o.value))))
    expect(sorted(BOM_CONTENT_TYPES.flatMap((t) => [...t.item_roles]))).toEqual(sorted(ITEM_ROLE.map((o) => Number(o.value))))
  })

  it('offers only the line roles of the types one may edit', () => {
    expect(values([])).toEqual([])
    expect(values(['bom'])).toContain(BOM_LINE_ROLE_CODE.CONTAINER)
    expect(values(['bom'])).not.toContain(BOM_LINE_ROLE_CODE.RAW_MATERIAL)
    expect(values(['bom', 'bom_material'])).toContain(BOM_LINE_ROLE_CODE.RAW_MATERIAL)
    expect(values(['bom', 'bom_material'])).not.toContain(BOM_LINE_ROLE_CODE.INTERMEDIATE)
    expect(values(BOM_CONTENT_TYPES.map((t) => t.entity))).toHaveLength(BOM_LINE_ROLE.length)
  })

  it('closes an item role nobody declared until every type is held', () => {
    expect(canReadProductBom(99, only('bom.read', 'bom_formula.read'))).toBe(false)
    expect(canReadProductBom(99, () => true)).toBe(true)
    expect(canReadProductBom(undefined, only('bom.read'))).toBe(true)
  })

  it('locks density without the semi-finished key and leaves other header fields open', () => {
    expect(isBomHeaderFieldLocked('density', ['bom', 'bom_material'])).toBe(true)
    expect(isBomHeaderFieldLocked('density', ['bom', 'bom_formula'])).toBe(false)
    expect(isBomHeaderFieldLocked('base_qty', [])).toBe(false)
  })

  it('trusts the server list, even an empty one, over the role matrix', () => {
    expect(listEditableBomTypes([], () => true)).toEqual([])
    expect(listEditableBomTypes(undefined, only('bom.write', 'bom_formula.read'))).toEqual(['bom'])
  })
})
