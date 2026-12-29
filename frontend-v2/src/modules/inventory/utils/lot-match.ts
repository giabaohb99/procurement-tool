import type { LotMatch, LotMatchItem } from '../types/stock-lot'

/** Số lô để gửi máy chủ: bỏ khoảng trắng hai đầu, gộp khoảng trắng giữa. */
export function cleanLotNo(text: string): string {
  return text.trim().replace(/\s+/g, ' ').normalize('NFC')
}

/** Hai số lô là một khi giống nhau sau khi bỏ khoảng trắng thừa, không phân biệt hoa thường (plan 261229 mục 9 điểm 1). */
export function sameLotNo(a: string, b: string): boolean {
  return cleanLotNo(a).toLowerCase() === cleanLotNo(b).toLowerCase()
}

export type LotVerdict =
  /** Dùng đúng lô này. */
  | { kind: 'attach'; lot: LotMatchItem }
  /** Trùng số ở nơi làm ra khác hoặc nhiều nơi: người dùng chọn. `canCreate`: phiếu có nhà cung cấp nên tạo được lô mới cho nơi đó. */
  | { kind: 'ask'; lots: LotMatchItem[]; canCreate: boolean }
  /** Lô mới; `similar` là các lô gần giống để nhắc. */
  | { kind: 'new'; similar: LotMatchItem[] }

/**
 * Máy sẽ làm gì với số lô vừa gõ ở dòng nhập, cùng luật máy chủ dùng lúc lưu (plan 261229 mục 9 điểm 3): phiếu có nhà cung cấp thì
 * chỉ tự gắn lô của đúng nơi đó; phiếu không có nhà cung cấp thì đúng một lô mới tự gắn.
 */
export function judgeLot(match: LotMatch, supplierId: number | null, createNew: boolean): LotVerdict {
  if (createNew) return { kind: 'new', similar: [] }
  const mine = supplierId ? match.exact.filter((lot) => lot.supplier?.id === supplierId) : match.exact
  if (mine.length === 1) return { kind: 'attach', lot: mine[0] }
  if (match.exact.length > 0) return { kind: 'ask', lots: match.exact, canCreate: Boolean(supplierId) }
  return { kind: 'new', similar: match.similar }
}
