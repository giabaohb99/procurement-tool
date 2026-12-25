import { describe, expect, it } from 'vitest'

import {
  suggestionHint,
  emptyPackEntry,
  isPackOverridden,
  NO_PACK_FACTOR,
  overrideNote,
  packDiffText,
  packFactorOptions,
  parseFactorKeyword,
  poQtyOfPack,
  recalculated,
  resolvePack,
  withPackFactor,
  withPackQty,
  withPackUnit,
  withStockQty,
} from './pack-entry'

const CARTON = { id: 7, name: 'Thùng' }
const LAST_24_LIST = [
  { factor: 24, source: 'product' as const },
  { factor: 40, source: 'other' as const },
  { factor: 24, source: 'preset' as const },
]
const LAST_24 = 24

/** Quy đổi đơn vị đợt 2: plan 261223 mục 5.2 đến 5.5, 6 (ca nghiệm thu 2, 3, 4, 5, 11), 10. */
describe('pack entry', () => {
  it('multiplies packs by the last factor of the item, picked by default (cases 2 and 4)', () => {
    const entry = withPackQty(emptyPackEntry(CARTON), 10)
    expect(resolvePack(entry, LAST_24)).toEqual({ factor: 24, computed: 240, stockQty: 240, overridden: false })
    //  Mã chưa từng nhận theo Thùng: không chọn sẵn gì, số vào kho để trống.
    expect(resolvePack(entry, null).factor).toBeNull()
    //  Đơn vị đổi được bằng hệ số chung (Kg ra Gram): quy cách là hệ số đó, không hỏi (ca 1).
    expect(resolvePack(withPackQty(emptyPackEntry({ id: 4, name: 'Kg' }), 5), null, 1000).stockQty).toBe(5000)
  })

  it('keeps a hand-edited stock quantity and says how far it is from packs x factor (case 3)', () => {
    const edited = withStockQty(withPackQty(emptyPackEntry(CARTON), 10), 238)
    const resolved = resolvePack(edited, LAST_24)
    expect(resolved).toMatchObject({ stockQty: 238, computed: 240, overridden: true })
    //  Rà lượt 2 điểm nhỏ 2: cùng câu với phiếu và lần nhận, có tên đơn vị.
    expect(overrideNote(resolved, 10, 'Thùng', 'Cái')).toBe('Thiếu 2 Cái so với 10 Thùng × 24 = 240')
    expect(overrideNote(resolvePack(withStockQty(edited, 241), LAST_24), 10, 'Thùng', 'Cái')).toBe(
      'Thừa 1 Cái so với 10 Thùng × 24 = 240',
    )
    //  Gõ lại đúng số máy tính thì không còn là sửa tay.
    expect(resolvePack(withStockQty(edited, 240), LAST_24).overridden).toBe(false)
  })

  it('recalculates after changing packs, factor or unit, and on Tính lại', () => {
    const edited = withStockQty(withPackQty(emptyPackEntry(CARTON), 10), 238)
    expect(resolvePack(withPackQty(edited, 12), LAST_24).stockQty).toBe(288)
    expect(resolvePack(withPackFactor(edited, 36), LAST_24).stockQty).toBe(360)
    expect(resolvePack(recalculated(edited), LAST_24).stockQty).toBe(240)
    const roll = withPackUnit(edited, { id: 9, name: 'Cuộn' })
    expect(roll).toMatchObject({ unitName: 'Cuộn', factor: undefined, manualStockQty: null })
  })

  it('takes a typed total without a factor and does not multiply (case 11)', () => {
    const none = withStockQty(withPackFactor(withPackQty(emptyPackEntry({ id: 3, name: 'Kiện' }), 3), null), 2150)
    expect(resolvePack(none, LAST_24)).toEqual({ factor: null, computed: null, stockQty: 2150, overridden: false })
    //  Đổi số kiện khi không có quy cách: tổng người gõ giữ nguyên.
    expect(resolvePack(withPackQty(none, 4), LAST_24).stockQty).toBe(2150)
  })

  it('starts from the quantity already typed when opening the pack fields', () => {
    const entry = emptyPackEntry(CARTON, 480)
    expect(resolvePack(entry, LAST_24).stockQty).toBe(480)
    expect(resolvePack(withPackQty(entry, 10), LAST_24).stockQty).toBe(240)
    expect(emptyPackEntry(null, 0).manualStockQty).toBeNull()
  })

  it('reads typed factors the Vietnamese way and rejects the rest', () => {
    expect(parseFactorKeyword('36')).toBe(36)
    expect(parseFactorKeyword(' 12,5 ')).toBe(12.5)
    expect(parseFactorKeyword('1.000')).toBe(1000)
    expect(parseFactorKeyword('0')).toBeNull()
    expect(parseFactorKeyword('-4')).toBeNull()
    expect(parseFactorKeyword('Thùng')).toBeNull()
    expect(parseFactorKeyword('')).toBeNull()
  })

  it('lists suggestions once, offers a typed new factor and the no-factor choice (case 5)', () => {
    const options = packFactorOptions(LAST_24_LIST, '36', 'Thùng', 'Chai')
    expect(options.map((o) => o.label)).toEqual([
      '1 Thùng = 24 Chai',
      '1 Thùng = 40 Chai',
      'Dùng 1 Thùng = 36 Chai',
      'Không có quy cách',
    ])
    expect(options[0].hint).toBe('lần trước của mã này')
    expect(options.at(-1)?.value).toBe(NO_PACK_FACTOR)
    //  Gõ một số đã có: không thêm dòng Dùng.
    expect(packFactorOptions(LAST_24_LIST, '24', 'Thùng', 'Chai').filter((o) => o.label.startsWith('Dùng'))).toHaveLength(0)
    //  Quy cách đang chọn không có trong gợi ý vẫn hiện để ô có nhãn.
    expect(packFactorOptions([], '', 'Thùng', 'Chai', 36)[0].label).toBe('1 Thùng = 36 Chai')
  })

  it('names the supplier of a pack size and says this supplier when receiving by PO (c473d1f53)', () => {
    const list = [
      { factor: 24, source: 'product' as const },
      { factor: 12, source: 'supplier_other' as const, supplier_name: 'NCC A' },
      { factor: 6, source: 'supplier_other' as const, supplier_name: null },
      { factor: 10, source: 'supplier_other' as const, supplier_name: '  ' },
    ]
    expect(packFactorOptions(list, '', 'Thùng', 'Chai', null, true).slice(0, 4).map((o) => o.hint)).toEqual([
      'lần trước của nhà cung cấp này',
      'của NCC A',
      'của nhà cung cấp khác',
      'của nhà cung cấp khác',
    ])
    expect(suggestionHint({ factor: 24, source: 'product' })).toBe('lần trước của mã này')
    expect(suggestionHint({ factor: 24, source: 'other' })).toBeUndefined()
  })

  it('writes the short or extra line of a saved line, nothing when it matches', () => {
    expect(packDiffText(10, 'Thùng', 24, 238, 'Chai')).toBe('Thiếu 2 Chai so với 10 Thùng × 24')
    expect(packDiffText(10, 'Thùng', 24, 243, 'Chai')).toBe('Thừa 3 Chai so với 10 Thùng × 24')
    expect(packDiffText(10, 'Thùng', 24, 240, 'Chai')).toBe('')
    expect(packDiffText(3, 'Kiện', null, 2150, 'Cái')).toBe('')
    expect(packDiffText(null, '', 24, 238, 'Chai')).toBe('')
  })

  it('tells a hand-edited line from packs x factor', () => {
    expect(isPackOverridden(238, 10, 24)).toBe(true)
    expect(isPackOverridden(240, 10, 24)).toBe(false)
    expect(isPackOverridden(240.0000001, 10, 24)).toBe(false)
    expect(isPackOverridden(238, null, 24)).toBe(false)
  })

  it('writes back to the order in its own unit (plan 5.5, case 8)', () => {
    //  Đơn theo Chai: số vào kho.
    expect(poQtyOfPack({ packQty: 10, unitName: 'Thùng' }, 238, 'Chai', 'Chai')).toBe(238)
    //  Đơn theo Thùng: số kiện, dù kho chỉ vào 238.
    expect(poQtyOfPack({ packQty: 10, unitName: 'thùng' }, 238, 'Thùng', 'Chai')).toBe(10)
    //  Đơn theo Kg, tồn theo Gram, đếm theo Bao: đổi theo hệ số chung.
    expect(poQtyOfPack({ packQty: 20, unitName: 'Bao' }, 500_000, 'Kg', 'Gram', 1000)).toBe(500)
  })
})
