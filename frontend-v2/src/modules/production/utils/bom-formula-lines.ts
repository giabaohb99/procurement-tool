import { BOM_LINE_ROLE_CODE, BOM_STATUS_CODE, BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import type { BomLine, BomSummary } from '../types/bom'

const MAX_PIN_HOPS = 20

type FormulaParent = Pick<BomSummary, 'processor_id' | 'purpose' | 'company_id'>

/** Dòng mở được công thức bên trong: có mã, và là ruột hoặc đang ghim một bản. */
export function canOpenFormula(line: Pick<BomLine, 'component_id' | 'component_bom_id' | 'line_role'>): boolean {
  return Boolean(line.component_id) && (line.line_role === BOM_LINE_ROLE_CODE.INTERMEDIATE || Boolean(line.component_bom_id))
}

/** Bên lo chỉ nhắc khi khác bên mình; bên mình (hay chưa khai) trả chuỗi trống. */
export function describeOtherSupplier(line: Pick<BomLine, 'supplied_by' | 'supplied_by_label'>): string {
  const own = line.supplied_by === BOM_SUPPLIER_CODE.OWN || line.supplied_by === BOM_SUPPLIER_CODE.UNSET
  return own ? '' : line.supplied_by_label
}

/** Bản hiệu lực ở cuối chuỗi bản thay của bản ghim; chuỗi đứt thì trống. */
function followPin(boms: readonly BomSummary[], pinId: number): BomSummary | undefined {
  let current = boms.find((b) => b.id === pinId)
  for (let hop = 0; current && current.status !== BOM_STATUS_CODE.ACTIVE && hop < MAX_PIN_HOPS; hop += 1) {
    const replacedId: number = current.id
    current = boms.find((b) => b.replaces_bom_id === replacedId)
  }
  return current?.status === BOM_STATUS_CODE.ACTIVE ? current : undefined
}

/**
 * Chọn bản của mã ruột để mở, ĐÚNG luật `select_bom` ở `backend/app/modules/bom/pick.py` (kiểu `exact`) nên trùng với bản mà phần tính
 * vật tư lấy: bản ghim trước, rồi bản mặc định đang hiệu lực cùng nơi làm, rồi bản dùng chung. Không có thì trả trống, không đoán.
 */
export function pickChildBom(boms: readonly BomSummary[], pinId: number | null, parent: FormulaParent): BomSummary | undefined {
  const pinned = pinId ? followPin(boms, pinId) : undefined
  if (pinned) return pinned
  const defaults = boms.filter(
    (b) => b.status === BOM_STATUS_CODE.ACTIVE && b.is_default && b.purpose === parent.purpose && b.company_id === parent.company_id,
  )
  const sameProcessor = parent.processor_id ? defaults.find((b) => b.processor_id === parent.processor_id) : undefined
  return sameProcessor ?? defaults.find((b) => b.processor_id === null)
}
