/**
 * Kết quả bấm thẻ phiếu kho, thẻ duyệt, thẻ sửa / xóa phiếu theo `confirm_token`, giữ trong suốt phiên của tab (R1 biên bản rà 24/12).
 *
 * Thẻ bị dựng lại khi đóng rồi mở bong bóng chat hoặc đổi trang; trạng thái nằm trong thẻ thì mất và nút sáng lại. Giữ kết quả ở
 * đây để thẻ dựng lại hiện ngay kết quả. Chốt thật vẫn ở máy chủ: mã ký dùng lại thì máy chủ trả phiếu cũ kèm `already_done`.
 */
import type { UpdateOffer } from './reply-offers'

const results = new Map<string, unknown>()

/**
 * Thẻ đề xuất mới nhất của từng hội thoại (L4-6 kiểm lượt 4). `tool_calls` chỉ có ở lượt trả lời sống, không lưu DB: lập phiếu ở
 * bong bóng rồi mở hội thoại đó ở trang /assistant thì trang không còn gì để dựng thẻ. Bong bóng và trang cùng ghi, cùng đọc ở
 * đây trong phiên của tab; thẻ dựng lại đọc `results` nên hiện trạng thái đã dùng kèm Mở phiếu. Tải lại trang thì mất (giới hạn đã biết).
 */
const offers = new Map<number, UpdateOffer>()

/**
 * Chỉ thẻ phiếu kho và thẻ dữ liệu gốc sản phẩm được dựng lại: các thẻ này nhớ kết quả theo mã ký, máy chủ chốt dùng một lần. Thẻ duyệt, sửa phiếu nhớ
 * kết quả trong bong bóng (đóng mở lại không sáng nút) nhưng không dựng lại ở trang /assistant; thẻ lập bộ tài khoản chưa nhớ (sổ BM-037). R1 rà gộp 25/12.
 */
const REBUILDABLE_KINDS = new Set([
  'stock_draft_proposal',
  'stock_confirm_proposal',
  //  duoc-CR-902, 903, 904: cùng khuôn, nhớ kết quả theo mã ký và máy chủ chốt dùng một lần.
  'product_draft_proposal',
  'master_data_proposal',
  'product_batch_proposal',
])

/**
 * Ghi thẻ của lượt vừa trả lời; `null` (lượt không có đề xuất, hoặc người dùng Bỏ qua) hay thẻ không dựng lại được thì gỡ. Trả lại
 * đúng `offer` để thẻ của lượt sống vẫn hiện.
 */
export function rememberConversationOffer(conversationId: number, offer: UpdateOffer | null): UpdateOffer | null {
  if (offer && REBUILDABLE_KINDS.has(offer.proposal.kind)) offers.set(conversationId, offer)
  else offers.delete(conversationId)
  return offer
}

export function recallConversationOffer(conversationId: number): UpdateOffer | null {
  return conversationId > 0 ? (offers.get(conversationId) ?? null) : null
}

export function rememberProposalResult<T>(token: string, result: T): T {
  results.set(token, result)
  return result
}

export function recallProposalResult<T>(token: string): T | null {
  return (results.get(token) as T | undefined) ?? null
}

/** Chỉ cho bài kiểm: mỗi bài bắt đầu với bộ nhớ trống. */
export function clearProposalResults(): void {
  results.clear()
  offers.clear()
}
