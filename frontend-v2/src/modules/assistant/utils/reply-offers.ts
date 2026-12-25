import { appRoutes } from '@/shared/constants/app-routes'
import type { AssistantOffer, AssistantProposal, ChatReply, ConversationDetail } from '../types/assistant'
import { isRebuildableKind } from './proposal-results'

/** Loại phiếu trợ lý soạn nháp được — khớp bộ tool `draft_*` + `ticket_create` của backend. */
export type DraftTarget = 'survey' | 'purchase' | 'leave' | 'payment' | 'ticket'

/** Bản nháp trợ lý vừa soạn — chỉ sống trong lượt trả lời hiện tại, backend không lưu. */
export interface DraftOffer {
  conversationId: number
  args: Record<string, unknown>
  target: DraftTarget
}

/** File báo cáo trợ lý vừa xuất — file ĐÃ nằm trên máy chủ, nút chỉ tải về. */
export interface FileOffer {
  conversationId: number
  filename: string
  downloadUrl: string
}

/** Route đích cho từng loại bản nháp — nút "Tạo ..." dưới câu trả lời dẫn vào đây. */
export const DRAFT_ROUTES: Record<DraftTarget, string> = {
  survey: appRoutes.procurement.surveyRequestNew,
  purchase: appRoutes.procurement.purchaseRequestNew,
  //  ⚠️ Từng trỏ vào `appRoutes.document.documentNew` (form tạo VĂN BẢN, giấy GNP ở Văn
  //  thư) — sai phân hệ, sửa ở bao-CR-387. Giấy GNP do hệ tự sinh sau khi đơn được
  //  duyệt; chỗ nộp đơn là phân hệ Nghỉ phép.
  leave: appRoutes.hr.leaveRequestNew,
  payment: appRoutes.finance.paymentRequestNew,
  ticket: appRoutes.support.root,
}

/**
 * YCTT không truyền state: form tạo YCTT đọc `?payables=<ids>` rồi tự nạp lại các khoản
 * dưới quyền người đang đăng nhập (CR-025) — backend kiểm lại phạm vi, an toàn hơn tin
 * dữ liệu chat. Phiếu hỗ trợ truyền qua `state.assistantTicketDraft` (trang `/support`
 * mở sẵn dialog tạo phiếu). Các loại còn lại truyền nguyên bản nháp qua
 * `state.assistantDraft`.
 */
export function draftNavigation(draft: DraftOffer): {
  to: string
  state?: Record<string, unknown>
} {
  if (draft.target === 'payment') {
    const ids = Array.isArray(draft.args.payable_ids)
      ? draft.args.payable_ids.filter((v): v is number => typeof v === 'number')
      : []
    // CR-264 — tool chia sẵn phần cấn trừ tiền treo (FIFO): truyền tiếp qua
    // `&offsets=id:tiền,...` cho form điền sẵn cột "Cấn trừ trả trước". Form tự kẹp
    // lại theo nợ còn lại lúc mở nên số này chỉ là đề xuất, không phải nguồn sự thật.
    const offsets =
      draft.args.offsets != null && typeof draft.args.offsets === 'object'
        ? Object.entries(draft.args.offsets as Record<string, unknown>)
            .filter(([id, amount]) => Number(id) > 0 && typeof amount === 'number' && amount > 0)
            .map(([id, amount]) => `${Number(id)}:${amount as number}`)
        : []
    const offsetsParam = offsets.length ? `&offsets=${offsets.join(',')}` : ''
    return { to: `${DRAFT_ROUTES.payment}?payables=${ids.join(',')}${offsetsParam}` }
  }
  if (draft.target === 'ticket') {
    return { to: DRAFT_ROUTES.ticket, state: { assistantTicketDraft: draft.args } }
  }
  return { to: DRAFT_ROUTES[draft.target], state: { assistantDraft: draft.args } }
}

const DRAFT_TARGETS: Record<string, DraftTarget> = {
  draft_survey_request: 'survey',
  draft_purchase_request: 'purchase',
  draft_leave_request: 'leave',
  draft_payment_request: 'payment',
  ticket_create: 'ticket',
}

/**
 * Lấy bản nháp trợ lý vừa soạn từ lượt trả lời (`rows > 0` = tool chạy thành công,
 * không bị chặn quyền). Lượt không soạn gì trả null để GỠ nút của lượt trước.
 */
export function pickDraftOffer(reply: ChatReply): DraftOffer | null {
  const call = (reply.tool_calls ?? [])
    .filter((c) => DRAFT_TARGETS[c.name] != null && c.rows != null && c.rows > 0)
    .at(-1)
  if (!call) return null
  return {
    conversationId: reply.conversation_id,
    //  Ưu tiên bản draft ĐÃ CHUẨN HÓA từ kết quả tool (ĐVT/mã hàng khớp chính tả
    //  danh mục); args thô do model gõ chỉ là dự phòng.
    args: call.draft ?? call.args,
    target: DRAFT_TARGETS[call.name],
  }
}

/** Đề xuất có xác nhận (sửa phiếu CR-218 · lập bộ tài khoản bao-CR-435). Thẻ nào dựng thì rẽ theo `proposal.kind`. */
export interface UpdateOffer {
  conversationId: number
  proposal: AssistantProposal
  /** Tin trợ lý mang thẻ, để Bỏ qua gỡ thẻ ở máy chủ. Máy chủ cũ không trả id ở lượt sống. */
  messageId?: number
  /** Thẻ lấy lại từ tin đã lưu (sau khi tải trang): phải hỏi `proposal-status` trước khi hiện nút. */
  restored?: boolean
}

/** Chỗ lấy thẻ và tệp: lượt trả lời sống, hoặc tin cuối đã lưu (`{conversation_id, tool_calls: offers}`). */
interface OfferSource {
  conversation_id: number
  tool_calls?: AssistantOffer[]
  message_id?: number
}

/** Bộ tool tầng GHI có xác nhận — tool nào cũng trả khối `proposal` có `kind` + `confirm_token`. */
//  `propose_document_delete` (AI-0006) dùng chung thẻ sửa — từng thiếu ở đây nên đề xuất xóa không hiện thẻ.
const PROPOSAL_TOOLS = new Set([
  'propose_document_update',
  'propose_document_delete',
  'propose_account_setup',
  'propose_approval',
  //  bao-CR-810: phiếu kho Nháp và xác nhận phiếu kho vào sổ.
  'draft_stock_doc',
  'propose_stock_confirm',
  //  duoc-CR-902: tạo mã sản phẩm.
  'draft_product',
  //  duoc-CR-904: tạo nhiều mã một lượt.
  'draft_product_batch',
  //  duoc-CR-903: sửa mã; tạo nhà cung cấp, tên pháp lý, đơn vị tính, phân loại.
  'draft_product_update',
  'draft_supplier',
  'draft_legal_name',
  'draft_unit',
  'draft_item_group',
])

/**
 * Lấy đề xuất có xác nhận từ lượt trả lời — chỉ các tool trong `PROPOSAL_TOOLS` có khối
 * `proposal`. Lượt không đề xuất gì trả null để gỡ thẻ xác nhận của lượt trước
 * (token cũ vẫn tự hết hạn ở backend, nhưng thẻ hiện dai sẽ gây bấm nhầm).
 */
export function pickUpdateOffer(reply: OfferSource): UpdateOffer | null {
  const call = (reply.tool_calls ?? [])
    .filter((c) => PROPOSAL_TOOLS.has(c.name) && c.proposal != null)
    .at(-1)
  if (!call?.proposal) return null
  return {
    conversationId: reply.conversation_id,
    proposal: call.proposal,
    ...(reply.message_id ? { messageId: reply.message_id } : {}),
  }
}

/** Bộ tool xuất file của trợ lý — tool nào cũng trả khối `file` cùng hình dạng. */
//  `export_stock_report` (Trợ lý xuất Excel báo cáo Kho, máy chủ 8616449ca): khối `file` cùng hình dạng với `export_excel_file`.
const EXPORT_TOOLS = new Set(['export_report_file', 'export_excel_file', 'export_stock_report'])

/** Lấy file báo cáo trợ lý vừa xuất (Word hoặc Excel) từ lượt trả lời. */
export function pickFileOffer(reply: OfferSource): FileOffer | null {
  const call = (reply.tool_calls ?? [])
    .filter((c) => EXPORT_TOOLS.has(c.name) && c.file != null)
    .at(-1)
  if (!call?.file) return null
  return {
    conversationId: reply.conversation_id,
    filename: call.file.filename,
    downloadUrl: call.file.download_url,
  }
}

/**
 * Thẻ và tệp của TIN CUỐI trong hội thoại đã lưu (plan 261225 thẻ còn sau khi tải lại, mục 4.4). Dùng khi lượt trả lời sống không còn
 * (tải lại trang, mở hội thoại ở trang khác). Tin cuối là câu của người dùng, hay không có `offers`, thì không có gì.
 * Thẻ ngoài `REBUILDABLE_KINDS` bị bỏ: máy chủ chưa chặn bấm lại loại đó. Tệp thì luôn giữ.
 */
export function pickRestoredOffers(detail: ConversationDetail | undefined): {
  update: UpdateOffer | null
  file: FileOffer | null
} {
  const last = detail?.messages.at(-1)
  if (!detail || !last || last.role_name !== 'assistant' || !last.offers?.length) return { update: null, file: null }
  const source: OfferSource = { conversation_id: detail.id, tool_calls: last.offers, message_id: last.id }
  const update = pickUpdateOffer(source)
  return {
    update: update && isRebuildableKind(update.proposal.kind) ? { ...update, restored: true } : null,
    file: pickFileOffer(source),
  }
}
