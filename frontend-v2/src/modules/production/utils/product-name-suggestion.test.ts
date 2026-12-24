import { describe, expect, it } from 'vitest'

import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import { buildProductName } from './product-name-suggestion'

const option = (id: number, label: string) => ({ id, attribute_id: 0, code: '', label, sort_order: 0, is_active: true })
const attribute = (id: number, code: string, data_type: number, unit_id: number | null = null, options: ReturnType<typeof option>[] = []) =>
  ({ id, code, name: code, data_type, unit_id, unit_name: '', options }) as unknown as Attribute
const attributes = [
  attribute(1, 'chat_lieu', 4, null, [option(11, 'Chai HDPE'), option(12, 'Nhựa PET')]),
  attribute(2, 'hinh_dang', 4, null, [option(21, 'Tròn')]),
  attribute(3, 'co_chai', 4, null, [option(31, '43')]),
  attribute(4, 'dung_tich', 2, 1),
  attribute(5, 'trong_luong', 2, 2),
  attribute(6, 'mau_sac', 4, null, [option(61, 'Chai trắng')]),
  attribute(7, 'dai', 2, 3), attribute(8, 'rong', 2, 3), attribute(9, 'cao', 2, 3),
  attribute(10, 'so_chai_mot_thung', 2),
]
const unit = (id: number, name: string, factor: number) => ({ id, name, factor_to_base: String(factor) }) as unknown as Unit
const units = [unit(1, 'ML', 1), unit(2, 'Gram', 1), unit(3, 'mm', 1), unit(4, 'cm', 10), unit(5, 'Lít', 1000)]
const num = (number: number, unitId: number | null) => ({ number, unitId })
const build = (itemGroup: string, drafts: Parameters<typeof buildProductName>[0]['drafts'], brandName?: string) =>
  buildProductName({ itemGroup, attributes, drafts, units, brandName })

describe('buildProductName', () => {
  const bottle = { 1: { optionId: 11 }, 2: { optionId: 21 }, 3: { optionId: 31 }, 4: num(500, 1), 5: num(72, 2), 6: { optionId: 61 } }

  it('follows the bottle pattern and does not repeat the noun kept in old options', () => {
    expect(build('Chai Hdpe', bottle)).toBe('Chai HDPE tròn cổ 43 500ml (72g) trắng')
    expect(build('Chai', { ...bottle, 4: num(1, 5), 5: num(0, 2) })).toBe('Chai HDPE tròn cổ 43 1 lít trắng')
  })

  it('follows the cap pattern', () => {
    expect(build('Nắp Pet', { 1: { optionId: 12 }, 3: { optionId: 31 }, 5: num(4.3, 2) })).toBe('Nắp PET cổ 43 (4.3g)')
  })

  it('writes box sizes in cm whatever unit was typed, and only when all three are there', () => {
    const box = { 4: num(500, 1), 10: num(40, null), 7: num(600, 3), 8: num(33.5, 4), 9: num(195, 3) }
    expect(build('Thùng', box, 'IDA')).toBe('Thùng IDA chai 500ml x 40 chai (60x33.5x19.5cm)')
    expect(build('Thùng', { ...box, 9: num(0, 3) })).toBe('Thùng dùng chung chai 500ml x 40 chai')
  })

  it('stays silent with too little information or a group without a pattern', () => {
    expect(build('Chai', { 6: { optionId: 61 } })).toBe('')
    expect(build('Nhãn Decal', bottle)).toBe('')
    expect(build('', bottle)).toBe('')
    expect(build('Chai', { 1: { optionId: 999 }, 4: num(500, 1) })).toBe('')
  })
})
