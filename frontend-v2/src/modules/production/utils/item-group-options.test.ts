import { describe, expect, it } from 'vitest'

import { filterItemGroupOptions, isMaterialGroupName, isSupplierStockFlagName } from './item-group-options'

const options = ['Nắp Hdpe', 'NL', 'NL NK', 'NL Icare', 'NL Nhập khẩu', 'NLT bột', 'Hàng sẵn kho ncc', 'Hàng ko sẵn kho ncc'].map(
  (name) => ({ value: name, label: name }),
)
const names = (role: unknown) => filterItemGroupOptions(options, role).map((o) => o.value)

describe('item group options of the product form (bao-CR-810)', () => {
  it('treats NL and NL-space names as the material family, same as the server rule', () => {
    expect(isMaterialGroupName('NL')).toBe(true)
    expect(isMaterialGroupName('  nl   nhập khẩu ')).toBe(true)
    expect(isMaterialGroupName('NLT bột')).toBe(false)
    expect(isMaterialGroupName('')).toBe(false)
  })

  it('drops the two supplier-stock flags whatever the code type, with or without accents', () => {
    expect(isSupplierStockFlagName('Hàng ko sẵn kho ncc')).toBe(true)
    expect(isSupplierStockFlagName('hang san kho NCC')).toBe(true)
    for (const role of ['', '0', '1', '2', '4', undefined, null]) {
      expect(names(role)).not.toContain('Hàng sẵn kho ncc')
      expect(names(role)).not.toContain('Hàng ko sẵn kho ncc')
    }
  })

  it('shows only NL groups for raw materials and no NL group for packaging', () => {
    expect(names('2')).toEqual(['NL', 'NL NK', 'NL Icare', 'NL Nhập khẩu'])
    expect(names(1)).toEqual(['Nắp Hdpe', 'NLT bột'])
  })

  it('does not filter by family for other code types or when nothing is chosen', () => {
    expect(names('4')).toHaveLength(6)
    expect(names('')).toHaveLength(6)
    expect(filterItemGroupOptions([], '2')).toEqual([])
  })
})
