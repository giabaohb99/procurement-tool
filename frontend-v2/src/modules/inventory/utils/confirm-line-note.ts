import type { StockDocLine } from '../types/stock-doc'
import { lotPartLabel } from './receipt-lots'

type NotedLine = Pick<StockDocLine, 'id' | 'lot_id' | 'lot_no' | 'exp_date' | 'serial_nos'>

/**
 * Dòng nhỏ của từng dòng phiếu ở hộp *Xác nhận phiếu kho* (S-XN, A1 thử dev 22/12/2026): *Lô L01 · HSD 01/06/2027 · 3 seri*. Máy
 * tách một mã ra nhiều lô thì các dòng cùng mã, thiếu dòng này thủ kho không biết sửa *Thực xuất* ở dòng nào. Phiếu không dòng nào
 * có lô, có seri thì trả rỗng, hộp giữ như cũ.
 */
export function buildConfirmLineNotes(lines: readonly NotedLine[]): Map<number, string> {
  const serialCount = (line: NotedLine) => line.serial_nos?.length ?? 0
  if (!lines.some((line) => line.lot_id || serialCount(line) > 0)) return new Map()
  return new Map(
    lines.map((line) => {
      const lot = lotPartLabel({ lot_no: line.lot_id ? (line.lot_no ?? '') : '', mfg_date: null, exp_date: line.exp_date ?? null })
      return [line.id, serialCount(line) > 0 ? `${lot} · ${serialCount(line)} seri` : lot]
    }),
  )
}
