import type { StockDoc } from '../types/stock-doc'

/** Đầu câu máy chủ trả cho phiếu thuộc chuỗi do Đơn hàng sản xuất sinh (`stock/rules.py` PRODUCTION_CHAIN_MESSAGE). */
const PRODUCTION_CHAIN_PREFIX = 'Phiếu do Đơn hàng sản xuất'

/**
 * Câu chặn sửa của phiếu thuộc chuỗi Sản xuất, hoặc `null`. Máy chủ chặn mọi lượt sửa phiếu đã xác nhận thuộc chuỗi (400), nên
 * màn khóa luôn các ô ghi chú, người giao, tài xế... và hiện câu này. Ưu tiên cờ `edit_block` khi máy chủ trả; máy chủ hiện
 * tại chỉ trả câu đó qua `cancel_block` (trả cả khi người xem không có quyền hủy), nên dò theo đầu câu. Câu luật 4 mắt của
 * `cancel_block` không khớp nên phiếu Kho lập tay giữ nguyên.
 */
export function productionChainBlock(doc: Pick<StockDoc, 'edit_block' | 'cancel_block'> | null | undefined): string | null {
  if (!doc) return null
  if (doc.edit_block) return doc.edit_block
  return doc.cancel_block?.startsWith(PRODUCTION_CHAIN_PREFIX) ? doc.cancel_block : null
}
