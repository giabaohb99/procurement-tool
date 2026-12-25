/**
 * Kiểu dữ liệu của phân hệ Trợ lý AI (khớp serializer backend
 * `app/modules/assistant/conversation.py` + endpoint `/chat`, `/providers`).
 */

/** Vai trò tin nhắn — số khớp `MessageRole` (IntEnum) của backend. */
export type MessageRoleName = 'user' | 'assistant'

/** Token đã dùng của một lượt trả lời — để soi chi phí, gồm cả token cache. */
export interface AssistantUsage {
  input_tokens: number
  output_tokens: number
  thinking_tokens: number
  cache_read_tokens: number
  cache_write_tokens: number
}

/** Một nhà cung cấp model (Claude / Gemini) và trạng thái đã có key hay chưa. */
export interface AssistantProvider {
  name: string
  default_model: string
  configured: boolean
}

/** Kết quả `/providers` — dựng ô chọn nhà + biết nhà mặc định. */
export interface ProvidersInfo {
  providers: AssistantProvider[]
  default_provider: string
}

/** Dòng tóm tắt một hội thoại trong danh sách bên trái. */
export interface ConversationSummary {
  id: number
  title: string
  provider: string | null
  model: string | null
  last_message_at: string | null
  created_at: string | null
}

/** Tệp đính kèm chat (CR-204) — kết quả `POST /uploads`, cũng là chip trên tin đã lưu. */
export interface AssistantAttachment {
  id: number
  filename: string
  content_type: string
  size: number
}

/** Một tin trong hội thoại (câu hỏi hoặc câu trả lời). */
export interface AssistantMessage {
  id: number
  role: number
  role_name: MessageRoleName
  content: string
  /** Tệp người dùng gửi kèm lượt hỏi — chỉ tin của user có, trợ lý luôn rỗng. */
  attachments: AssistantAttachment[]
  provider: string | null
  model: string | null
  usage: AssistantUsage
  created_at: string | null
  /**
   * Thẻ đề xuất và tệp báo cáo của tin (plan 261225 thẻ còn sau khi tải lại). Máy chủ chỉ gửi ở TIN CUỐI của hội thoại, tin
   * khác là mảng rỗng; máy chủ cũ không gửi trường này.
   */
  offers?: AssistantOffer[]
}

/** Chi tiết một hội thoại kèm toàn bộ tin. */
export interface ConversationDetail extends ConversationSummary {
  messages: AssistantMessage[]
}

/** Thân yêu cầu gửi một câu hỏi. `conversation_id` rỗng = mở hội thoại mới. */
export interface ChatRequest {
  message: string
  provider?: string
  /** lookup (loại A) | advice (loại B) | general. */
  kind?: 'lookup' | 'advice' | 'general'
  conversation_id?: number
  /** Id tệp đã tải qua `POST /uploads` gắn vào lượt hỏi này (tối đa 3). */
  attachment_ids?: number[]
}

/** Một dòng thay đổi trong đề xuất sửa phiếu (CR-218) — nhãn + giá trị cũ/mới. */
export interface UpdateProposalChange {
  field: string
  label: string
  old: string
  new: string
}

/**
 * Đề xuất sửa phiếu do tool `propose_document_update` sinh (CR-218) — CHỈ là đề xuất,
 * backend chưa ghi gì. `confirm_token` (Fernet, hạn 15 phút, buộc vào người hỏi) gửi lên
 * `POST /api/assistant/confirm-update` khi người dùng bấm 'Xác nhận sửa'; backend kiểm
 * lại toàn bộ quyền/phạm vi/trạng thái tại thời điểm bấm.
 */
export interface UpdateProposal {
  kind: 'update_proposal'
  /** AI-0006: `delete` = đề xuất XÓA (tool `propose_document_delete`), cùng nút + endpoint. */
  action?: 'delete'
  entity: string
  entity_label: string
  code: string
  doc_status_label: string
  changes: UpdateProposalChange[]
  confirm_token: string
  url: string
}

/** Kết quả bấm 'Xác nhận sửa' — backend đã ghi xong qua service của form. */
export interface ConfirmUpdateResult {
  entity: string
  entity_label: string
  code: string
  updated_fields: string[]
  /** AI-0006: phiếu đã bị xóa — không còn gì để mở, `url` rỗng. */
  deleted?: boolean
  url: string
}

/** Một dòng của đề xuất lập bộ tài khoản (bao-CR-435): vai trò hoặc ô phạm vi + kết cục. */
export interface AccountSetupLine {
  kind: 'role' | 'scope'
  role_code: string
  label: string
  /** Chữ do backend dựng — cùng từ với nhật ký của màn Phân quyền, đừng dịch lại ở TS. */
  status: 'thêm' | 'bỏ' | 'không đổi'
}

/** Hồ sơ nhân sự đã dò được — hiện đầu thẻ để người bấm biết mình đang gán cho AI. */
export interface AccountSetupEmployee {
  code: string
  full_name: string
  department: string
  position: string
  has_account: boolean
  account_active: boolean
}

/**
 * Đề xuất lập / chỉnh BỘ TÀI KHOẢN thu mua do tool `propose_account_setup` sinh
 * (bao-CR-435) — cùng khuôn với `UpdateProposal`: chỉ là đề xuất, `confirm_token` gửi
 * lên `POST /api/assistant/confirm-account-setup` khi người dùng bấm 'Xác nhận'.
 * `changed = 0` nghĩa là tài khoản đã đúng bộ, thẻ không hiện nút xác nhận.
 */
export interface AccountSetupProposal {
  kind: 'account_setup_proposal'
  target_label: string
  employee: AccountSetupEmployee
  lines: AccountSetupLine[]
  warnings: string[]
  changed: number
  confirm_token: string
  /** Trang Phân quyền tài khoản của người đó — nút 'Mở phân quyền'. */
  url: string
}

/** Kết quả bấm 'Xác nhận' lập bộ tài khoản — `updated` rỗng = không có gì đổi. */
export interface ConfirmAccountSetupResult {
  target_label: string
  roles: string[]
  updated: string[]
  url: string
  /** BM-037: tài khoản đã đúng như đề xuất (bấm lần hai, mở lại thẻ cũ), máy không ghi thêm; `updated` rỗng. */
  already_done?: boolean
}

/**
 * Đề xuất DUYỆT / TỪ CHỐI một phiếu đang chờ chính người hỏi duyệt, do tool `propose_approval` sinh (kh-AI2-7) — chỉ
 * là đề xuất, chưa ghi gì. `confirm_token` gửi lên `POST /api/assistant/confirm-update` (cùng đường với thẻ sửa);
 * backend kiểm lại người duyệt + chặng tại lúc bấm, phiếu đã đổi thì trả 409.
 */
export interface ApprovalProposal {
  kind: 'approval_proposal'
  action: 'approve' | 'reject'
  entity: string
  entity_label: string
  code: string
  /** Tóm tắt phiếu (Mã, Người đặt / Người nghỉ, Mục đích, Thời gian…) — chữ do backend dựng. */
  summary: { label: string; value: string }[]
  /** Lý do từ chối (bắt buộc khi từ chối) hoặc ghi chú khi duyệt; rỗng = không có. */
  note: string
  /** `chặng 2` hoặc `duyệt một bước`. */
  step: string
  confirm_token: string
  url: string
}

/** Kết quả bấm xác nhận duyệt / từ chối. */
export interface ConfirmApprovalResult {
  entity: string
  entity_label: string
  code: string
  approved: boolean
  updated_fields: string[]
  url: string
}

/**
 * Đề xuất LẬP PHIẾU KHO NHÁP do tool `draft_stock_doc` sinh (bao-CR-810, plan 261223 công cụ AI Kho mục 15.1). Bấm nút
 * thì gửi `confirm_token` lên `confirm-update`: máy soạn lại phiếu từ đầu rồi tạo phiếu Nháp, tồn chưa đổi. Mã ký KHÔNG
 * tự hết hiệu lực sau lần dùng đầu (bấm lại trong 15 phút là thêm một phiếu nữa), nên thẻ phải khóa nút sau khi xong.
 */
export interface StockDraftProposal {
  kind: 'stock_draft_proposal'
  entity: 'stock_doc'
  entity_label: string
  /** Loại phiếu: Phiếu nhập khác, Phiếu xuất, Phiếu chuyển kho, Phiếu điều chỉnh kiểm kê. */
  title: string
  summary: { label: string; value: string }[]
  /** Cảnh báo: hiện nổi, không chặn nút. */
  warnings: string[]
  /** Máy tự giả định (công ty của người hỏi...): chữ nhỏ dưới tóm tắt. */
  assumptions: string[]
  confirm_token: string
}

/** Kết quả bấm Lập phiếu nháp. */
export interface ConfirmStockDraftResult {
  entity: string
  id: number
  code: string
  url: string
  /** Người lập không tự xác nhận được phiếu này thì có câu giải thích. */
  confirm_block: string | null
  /** Câu nhắc lúc lưu phiếu (máy chủ trả mảng chuỗi, cùng dạng `inventory/types/stock-doc.ts`). */
  save_warnings: string[]
  /** Mã ký này đã lập phiếu trước đó: máy chủ trả lại phiếu cũ, không lập thêm (chốt dùng một lần, R1 rà 24/12). */
  already_done?: boolean
  note?: string
  message: string
}

/** Đề xuất tạo mã sản phẩm (`draft_product`, duoc-CR-902): thẻ có nút Tạo mã, mã ký dùng một lần. */
export interface ProductDraftProposal {
  kind: 'product_draft_proposal'
  entity: 'product'
  entity_label: string
  /** Mã hàng sắp tạo. */
  title: string
  summary: { label: string; value: string }[]
  /** Trùng tên, trùng bộ thuộc tính...: hiện nổi, không chặn nút. */
  warnings: string[]
  /** Điều máy tự suy (đơn vị, loại mã, số kế tiếp) và điều người dùng chưa nói. */
  assumptions: string[]
  confirm_token: string
}

/**
 * Đề xuất ghi dữ liệu gốc còn lại của phần Sản xuất (duoc-CR-903): sửa mã sản phẩm, tạo nhà cung cấp, tên pháp lý, đơn vị tính,
 * phân loại. Cùng thẻ với tạo mã, chữ trên thẻ do máy chủ gửi.
 */
export interface MasterDataProposal extends Omit<ProductDraftProposal, 'kind' | 'entity'> {
  kind: 'master_data_proposal'
  entity: string
  heading: string
  confirm_label: string
  open_label: string
  pending_note: string
}

/** Một dòng của bảng nhiều mã; dòng chưa đủ thông tin có `problem` và không có mã ký. */
export interface ProductBatchRow {
  line: number
  code: string
  name: string
  item_group: string
  unit: string
  details: string[]
  warnings: string[]
  problem: string
  confirm_token: string
}

/** Đề xuất tạo nhiều mã một lượt (`draft_product_batch`, duoc-CR-904): bảng tick chọn, mỗi dòng một mã ký riêng. */
export interface ProductBatchProposal {
  kind: 'product_batch_proposal'
  entity: 'product'
  entity_label: string
  title: string
  rows: ProductBatchRow[]
  notes: string[]
  /** Chỉ để nhận diện thẻ; nút Tạo gửi mã ký của từng dòng. */
  confirm_token: string
}

/** Kết quả bấm Tạo mã. */
export interface ConfirmProductDraftResult {
  entity: string
  id: number
  code: string
  url: string
  /** Mã đã tạo nhưng còn phần chưa lưu được (thuộc tính). */
  save_warnings: string[]
  already_done?: boolean
  note?: string
  message: string
}

/** Một dòng tồn trước / thay đổi / sau của bước xem trước. Số là chuỗi thập phân. */
export interface StockConfirmLine {
  line_no: number
  product_code: string
  warehouse: string
  qty_before: string | null
  qty_change: string | null
  qty_after: string | null
}

/**
 * Đề xuất XÁC NHẬN VÀO SỔ một phiếu kho Nháp do tool `propose_stock_confirm` sinh (bao-CR-810). Máy chủ kiểm lại phiếu, tồn,
 * cảnh báo lúc bấm; đã đổi thì trả 409 và phiếu vẫn Nháp.
 */
export interface StockConfirmProposal {
  kind: 'stock_confirm_proposal'
  entity: 'stock_doc'
  entity_label: string
  id: number
  code: string
  url: string
  summary: { label: string; value: string }[]
  lines: StockConfirmLine[]
  /** Cảnh báo của bước xem trước: hiện trên nút, người dùng phải thấy trước khi bấm. */
  warnings: string[]
  note: string
  confirm_token: string
}

/** Kết quả bấm Xác nhận vào sổ. */
export interface ConfirmStockPostResult {
  entity: string
  entity_label: string
  id: number
  code: string
  posted: boolean
  url: string
  message: string
  /** Phiếu nhập bị tách theo kho con. */
  group_doc_ids?: number[]
  /** Câu thêm: tách phiếu, hoặc phiếu gửi còn chờ kho đến nhận. */
  note?: string
  /** Mã ký này đã đưa phiếu vào sổ trước đó: máy chủ trả lại kết quả lần đầu (N1 rà 24/12). */
  already_done?: boolean
}

/** Mọi loại đề xuất có xác nhận mà backend gắn vào `tool_calls[].proposal`. */
export type AssistantProposal =
  | UpdateProposal
  | AccountSetupProposal
  | ApprovalProposal
  | StockDraftProposal
  | ProductDraftProposal
  | ProductBatchProposal
  | MasterDataProposal
  | StockConfirmProposal

/** Một lần trợ lý gọi công cụ trong lượt trả lời (backend chỉ trả tên + tham số). */
export interface AssistantToolCall {
  name: string
  args: Record<string, unknown>
  rows?: number | null
  /** Bản nháp ĐÃ CHUẨN HÓA từ kết quả tool soạn nháp (vd ĐVT khớp chính tả danh mục) —
   *  có thì dùng thay `args` thô do model gõ vào. */
  draft?: Record<string, unknown>
  /** File báo cáo tool `export_report_file` vừa sinh — dựng nút Tải báo cáo từ đây.
   *  `download_url` là endpoint cần Bearer, phải tải qua `downloadFile` chứ đừng gắn href. */
  file?: {
    id: number
    filename: string
    size: number
    download_url: string
  }
  /** Đề xuất có xác nhận: sửa phiếu (`propose_document_update`, CR-218) hoặc lập bộ tài
   *  khoản (`propose_account_setup`, bao-CR-435) — phân biệt bằng `kind`. */
  proposal?: AssistantProposal
}

/**
 * Phần của một lượt gọi công cụ được lưu cùng tin trợ lý: chỉ thẻ đề xuất và tệp, không có `args` hay `draft`. `file` không còn
 * đường tải một lần.
 */
export type AssistantOffer = Pick<AssistantToolCall, 'name' | 'rows' | 'proposal' | 'file'>

/**
 * Tình trạng một thẻ đề xuất lấy lại từ máy chủ (`POST /proposal-status`, chỉ đọc).
 * `used`: `result` cùng dạng kết quả lần bấm, có `already_done`; thẻ Tạo mã và sửa danh mục gốc chỉ có `{already_done, message}`.
 * `changed`, `expired`: `result` null, `message` là câu hiện cho người dùng.
 */
export interface ProposalStatus {
  state: 'open' | 'used' | 'changed' | 'expired'
  message: string
  result: Record<string, unknown> | null
}

/** Kết quả một lượt `/chat`. */
export interface ChatReply {
  text: string
  provider: string
  model: string
  kind: string
  usage: AssistantUsage
  conversation_id: number
  title: string
  /** Đủ các lượt gọi công cụ của lượt trả lời sống. Thẻ và tệp còn được lưu cùng tin (`AssistantMessage.offers`). */
  tool_calls?: AssistantToolCall[]
  /** Id tin trợ lý vừa lưu, để Bỏ qua thẻ của lượt này. Máy chủ cũ không trả. */
  message_id?: number
}
