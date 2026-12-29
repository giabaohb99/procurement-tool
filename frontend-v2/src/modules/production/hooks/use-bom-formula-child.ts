import type { BomDetail, BomLine } from '../types/bom'
import { pickChildBom } from '../utils/bom-formula-lines'
import { useBom, useProductBoms } from './use-boms'

/**
 * Công thức bên trong của một dòng ruột (duoc-CR-920). Chỉ gọi khi `open`: đọc chi tiết một bản có ghi dấu *ai đã xem*, nên không nạp sẵn.
 * `missing`: mã đó không có bản nào dùng được cho bản cha.
 */
export function useBomFormulaChild(line: BomLine, parent: BomDetail, open: boolean) {
  const boms = useProductBoms(line.component_id ?? 0, { enabled: open })
  const picked = boms.data ? pickChildBom(boms.data.items, line.component_bom_id, parent) : undefined
  const detail = useBom(picked?.id ?? null, { enabled: open })
  return {
    child: detail.data,
    missing: boms.data !== undefined && picked === undefined,
    isError: boms.isError || detail.isError,
  }
}
