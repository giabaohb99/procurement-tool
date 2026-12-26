import type { BomExplodeLine, BomExplodeWarning, BomLine, BomSummary, BomWarning, Decimal } from './bom'

/** Phạm vi phiếu in: `1` chỉ dòng của bản, `all` bung mọi tầng theo `qty`. */
export type BomPrintLevels = '1' | 'all'

/** Dòng đã bung kèm tên thành phần (đường in tra thêm; đường bung chỉ trả mã). */
export type BomPrintExplodeLine = BomExplodeLine & { component_name: string }

/** Câu trả `GET /api/boms/{id}/print` (duoc-CR-816); `lines` là dòng thô của bản (`levels_1`) hoặc dòng đã bung (`all`). */
export type BomPrintData =
  | { mode: 'levels_1'; qty: null; bom: BomSummary & { updated_by_name?: string }; lines: BomLine[]; warnings: BomWarning[] }
  | { mode: 'all'; qty: Decimal; bom: BomSummary & { updated_by_name?: string }; lines: BomPrintExplodeLine[]; warnings: BomExplodeWarning[] }
