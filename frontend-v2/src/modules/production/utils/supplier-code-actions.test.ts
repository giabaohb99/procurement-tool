import { describe, expect, it } from 'vitest'

import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { getSupplierCodeActions, isSupplierCodeSelectable } from './supplier-code-actions'

const can = (...grants: string[]) => (entity: PermissionEntity, action: PermissionAction) => grants.includes(`${entity}.${action}`)
const WRITE = can('product_supplier_code.write')
const ALL = can('product_supplier_code.write', 'product_supplier_code.approve')

describe('getSupplierCodeActions', () => {
  it('pending pair: edit, default (when not default), stop, delete; approve only with product_supplier_code.approve', () => {
    expect(getSupplierCodeActions({ status: 1, is_default: false }, WRITE)).toEqual(['edit', 'setDefault', 'stop', 'delete'])
    expect(getSupplierCodeActions({ status: 1, is_default: false }, ALL)).toEqual(['edit', 'setDefault', 'stop', 'approve', 'delete'])
  })
  it('approved pair has no approve entry even for approvers, and a default pair has no set-default', () => {
    expect(getSupplierCodeActions({ status: 2, is_default: true }, ALL)).toEqual(['edit', 'stop', 'delete'])
  })
  it('stopped pair: edit, reopen, delete only', () => {
    expect(getSupplierCodeActions({ status: 3, is_default: false }, ALL)).toEqual(['edit', 'reopen', 'delete'])
  })
  it('without product_supplier_code.write nothing but approve is offered', () => {
    expect(getSupplierCodeActions({ status: 1, is_default: false }, can('product_supplier_code.approve'))).toEqual(['approve'])
    expect(getSupplierCodeActions({ status: 2, is_default: false }, can('product_supplier_code.read'))).toEqual([])
  })
})

describe('isSupplierCodeSelectable', () => {
  it('only pending rows for approvers', () => {
    expect(isSupplierCodeSelectable({ status: 1 }, ALL)).toBe(true)
    expect(isSupplierCodeSelectable({ status: 2 }, ALL)).toBe(false)
    expect(isSupplierCodeSelectable({ status: 1 }, WRITE)).toBe(false)
  })
})
