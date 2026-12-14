import { describe, expect, it } from 'vitest'

import type { PackagingPart, ProductCard, ProductPackaging } from '../types/product-related'
import { splitPackagingByBom } from './merge-packaging-bom'

const card = (code: string): ProductCard => ({
  product_id: 1,
  code,
  name: code,
  unit: 'Cái',
  code_type_name: 'Nhãn',
  thumbnail_url: '',
  specs: ['Cao 20 cm'],
})
const part = (code: string, qty: number | null): PackagingPart => ({
  ...card(code),
  role: 3,
  role_label: 'Nhãn',
  qty_per_unit: qty,
})
const packaging = (parts: PackagingPart[], linked: ProductCard[] = []): ProductPackaging => ({
  has_bom: parts.length > 0,
  bom_id: 1,
  carton_qty: 24,
  parts,
  linked,
  used_in: [],
})

describe('splitPackagingByBom', () => {
  it('mã đã có trong định mức chỉ góp ảnh / thuộc tính, mã chưa có được liệt kê riêng', () => {
    const out = splitPackagingByBom(
      [{ material_code: 'NTN1', qty_per_unit: 1 }],
      packaging([part('NTN1', 1), part('NDT1', 0.5)], [card('HOP1')]),
    )
    expect(out.cardByCode.get('NTN1')?.specs).toEqual(['Cao 20 cm'])
    expect(out.missingParts.map((p) => p.code)).toEqual(['NDT1'])
    expect(out.missingLinked.map((c) => c.code)).toEqual(['HOP1'])
    expect(out.partQtyByCode.size).toBe(0)
  })

  it('báo số dùng lệch, bỏ qua sai số làm tròn và dòng chưa tính được', () => {
    const lines = [
      { material_code: 'THC1', qty_per_unit: 0.041667 },
      { material_code: 'THC2', qty_per_unit: 0.05 },
      { material_code: 'THC3', qty_per_unit: null },
    ]
    const out = splitPackagingByBom(
      lines,
      packaging([part('THC1', 1 / 24), part('THC2', 1 / 24), part('THC3', 1)]),
    )
    expect([...out.partQtyByCode.keys()]).toEqual(['THC2'])
    expect(out.missingParts).toEqual([])
  })

  it('mã ở cả định mức bao bì lẫn ô liên kết chỉ kể một lần; chưa tải được bao bì thì mọi thứ rỗng', () => {
    const out = splitPackagingByBom([], packaging([part('NTN1', 1)], [card('NTN1')]))
    expect(out.missingParts).toHaveLength(1)
    expect(out.missingLinked).toHaveLength(0)
    expect(
      splitPackagingByBom([{ material_code: 'A', qty_per_unit: 1 }], undefined).missingParts,
    ).toEqual([])
  })
})
