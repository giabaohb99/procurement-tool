import type { StockDoc } from '../types/stock-doc'

/**
 * Câu chặn sửa của phiếu thuộc chuỗi do Đơn hàng sản xuất sinh, hoặc `null`. Máy chủ trả `edit_block` ở chi tiết phiếu (Agent 3,
 * 577195b3e): phiếu thuộc chuỗi có câu, phiếu thường là chuỗi rỗng. Có câu thì màn khóa các ô chữ sau xác nhận (máy chủ trả 400
 * khi lưu) và hiện câu này thay cho câu gợi ý sửa.
 */
export function productionChainBlock(doc: Pick<StockDoc, 'edit_block'> | null | undefined): string | null {
  return doc?.edit_block || null
}
