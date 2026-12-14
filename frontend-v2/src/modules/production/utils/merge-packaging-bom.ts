import type { FinishedBomLine } from '../types/finished-bom'
import type { PackagingPart, ProductCard, ProductPackaging } from '../types/product-related'

export interface PackagingSplit {
  /** Ảnh và thuộc tính của vật tư, tra theo mã. */
  cardByCode: Map<string, ProductCard>
  /** Chỉ các mã có số dùng ở Định mức bao bì LỆCH với dòng định mức thành phẩm. */
  partQtyByCode: Map<string, number>
  missingParts: PackagingPart[]
  missingLinked: ProductCard[]
}

/** Số dùng là phân số tròn 6 số lẻ (1/24 = 0,041667) nên hai nguồn chỉ coi là lệch khi chênh hơn sai số làm tròn. */
const QTY_TOLERANCE = 1e-5

/**
 * Ghép phần bao bì (màn Định mức bao bì + ô Mã HH liên kết) vào các dòng định mức thành phẩm: mã đã có trong định mức thì chỉ góp
 * ảnh / thuộc tính, mã chưa có thì trả về để liệt kê riêng. Một mã vừa ở định mức bao bì vừa ở ô liên kết chỉ kể một lần.
 */
export function splitPackagingByBom(
  lines: Pick<FinishedBomLine, 'material_code' | 'qty_per_unit'>[],
  packaging: ProductPackaging | undefined,
): PackagingSplit {
  const cardByCode = new Map<string, ProductCard>()
  const partQtyByCode = new Map<string, number>()
  const parts = packaging?.parts ?? []
  const linked = packaging?.linked ?? []
  for (const card of [...linked, ...parts]) cardByCode.set(card.code, card)

  const qtyInBom = new Map(lines.map((l) => [l.material_code, l.qty_per_unit]))
  for (const part of parts) {
    const inBom = qtyInBom.get(part.code)
    if (inBom == null || part.qty_per_unit == null) continue
    if (Math.abs(inBom - part.qty_per_unit) > QTY_TOLERANCE)
      partQtyByCode.set(part.code, part.qty_per_unit)
  }
  const missingParts = parts.filter((p) => !qtyInBom.has(p.code))
  const partCodes = new Set(parts.map((p) => p.code))
  return {
    cardByCode,
    partQtyByCode,
    missingParts,
    missingLinked: linked.filter((c) => !qtyInBom.has(c.code) && !partCodes.has(c.code)),
  }
}
