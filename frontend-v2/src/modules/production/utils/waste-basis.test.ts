import { describe, expect, it } from 'vitest'

import { BOM_WASTE_BASIS_CODE as BASIS } from '@/shared/constants/statuses'
import { describePackSizes } from './bom-packing'
import { CATALOG_UNIT, buildWasteBasisOptions, isPackMissing } from './waste-basis'

const packs = (carton: number | string, box: number | string) => describePackSizes({ carton_qty: carton, box_qty: box, base_unit_name: 'Chai' })
const texts = (options: ReturnType<typeof buildWasteBasisOptions>) => options.map((o) => [o.label, o.hint].filter(Boolean).join(' '))

describe('waste basis options (duoc-CR-924)', () => {
  it('follows the pack sizes of the version', () => {
    expect(texts(buildWasteBasisOptions({ unit: 'Chai', packs: packs(12, 6) }, BASIS.PER_RUN))).toEqual(['Cố định mỗi đợt', '% số lượng sản xuất', 'Mỗi Chai', 'Mỗi hộp 6 Chai', 'Mỗi thùng 12 Chai'])
    expect(texts(buildWasteBasisOptions({ unit: 'Chai', packs: packs('0', '') }, BASIS.PER_RUN))).toEqual(['Cố định mỗi đợt', '% số lượng sản xuất', 'Mỗi Chai'])
  })

  it('keeps the selected basis even when its pack is not declared', () => {
    expect(texts(buildWasteBasisOptions({ unit: 'Chai', packs: packs(12, 0) }, BASIS.PER_BOX))).toEqual(['Cố định mỗi đợt', '% số lượng sản xuất', 'Mỗi Chai', 'Mỗi hộp chưa khai quy cách', 'Mỗi thùng 12 Chai'])
    expect(isPackMissing(BASIS.PER_BOX, packs(12, 0))).toBe(true)
    expect(isPackMissing(BASIS.PER_CARTON, packs(12, 0))).toBe(false)
    expect(isPackMissing(BASIS.PER_UNIT, packs(0, 0))).toBe(false)
  })

  it('shows all five without pack hints in a waste set', () => {
    expect(texts(buildWasteBasisOptions({ unit: CATALOG_UNIT }, BASIS.PER_RUN))).toEqual(['Cố định mỗi đợt', '% số lượng sản xuất', 'Mỗi đơn vị thành phẩm', 'Mỗi hộp', 'Mỗi thùng'])
  })
})
