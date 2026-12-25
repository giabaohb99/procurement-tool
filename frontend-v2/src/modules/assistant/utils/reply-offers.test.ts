import { describe, expect, it } from 'vitest'

import type {
  AccountSetupProposal,
  ApprovalProposal,
  AssistantMessage,
  AssistantOffer,
  ChatReply,
  ConversationDetail,
  StockConfirmProposal,
  StockDraftProposal,
  UpdateProposal,
} from '../types/assistant'
import type { DraftOffer } from './reply-offers'
import { draftNavigation, pickDraftOffer, pickFileOffer, pickRestoredOffers, pickUpdateOffer } from './reply-offers'

function reply(toolCalls: ChatReply['tool_calls']): ChatReply {
  return {
    text: 'ok',
    provider: 'gemini',
    model: 'x',
    kind: 'general',
    usage: {
      input_tokens: 0,
      output_tokens: 0,
      thinking_tokens: 0,
      cache_read_tokens: 0,
      cache_write_tokens: 0,
    },
    conversation_id: 7,
    title: 't',
    tool_calls: toolCalls,
  }
}

describe('pickDraftOffer', () => {
  it('tool soạn nháp chạy thành công thì trả bản nháp kèm loại phiếu', () => {
    const offer = pickDraftOffer(
      reply([{ name: 'draft_purchase_request', args: { purpose: 'x' }, rows: 1 }]),
    )
    expect(offer).toEqual({ conversationId: 7, args: { purpose: 'x' }, target: 'purchase' })
  })

  it('tool soạn nháp YCTT trả target payment kèm danh sách khoản nợ đã chuẩn hóa', () => {
    const offer = pickDraftOffer(
      reply([
        {
          name: 'draft_payment_request',
          args: { supplier: 'NCCA' },
          rows: 2,
          draft: { kind: 'payment_request', payable_ids: [3, 5] },
        },
      ]),
    )
    expect(offer?.target).toBe('payment')
    expect(offer?.args).toEqual({ kind: 'payment_request', payable_ids: [3, 5] })
  })

  it('ưu tiên bản draft đã chuẩn hóa từ kết quả tool thay vì args thô của model', () => {
    const offer = pickDraftOffer(
      reply([
        {
          name: 'draft_leave_request',
          args: { uom: 'cái' },
          rows: 1,
          draft: { uom: 'Cái' },
        },
      ]),
    )
    expect(offer?.args).toEqual({ uom: 'Cái' })
    expect(offer?.target).toBe('leave')
  })

  it('tool bị chặn quyền / lỗi (rows rỗng hoặc 0) thì KHÔNG chào nút', () => {
    //  Lỗi từng gặp: bot bảo "bấm nút bên dưới" trong khi tool trả denied — nút
    //  hiện ra sẽ mở form trống, người dùng tưởng mất dữ liệu.
    expect(pickDraftOffer(reply([{ name: 'draft_survey_request', args: {} }]))).toBeNull()
    expect(
      pickDraftOffer(reply([{ name: 'draft_survey_request', args: {}, rows: 0 }])),
    ).toBeNull()
  })

  it('lượt không gọi tool soạn nháp thì trả null để gỡ nút của lượt trước', () => {
    expect(pickDraftOffer(reply([{ name: 'my_approval_tasks', args: {}, rows: 3 }]))).toBeNull()
    expect(pickDraftOffer(reply(undefined))).toBeNull()
  })

  it('CR-218: tool ticket_create trả target ticket kèm bản nháp phiếu hỗ trợ', () => {
    const offer = pickDraftOffer(
      reply([
        {
          name: 'ticket_create',
          args: { subject: 'Lỗi tải báo cáo' },
          rows: 1,
          draft: { kind: 'ticket', subject: 'Lỗi tải báo cáo', priority: 'normal' },
        },
      ]),
    )
    expect(offer?.target).toBe('ticket')
    expect(offer?.args).toEqual({ kind: 'ticket', subject: 'Lỗi tải báo cáo', priority: 'normal' })
  })
})

describe('pickUpdateOffer', () => {
  const proposal: UpdateProposal = {
    kind: 'update_proposal',
    entity: 'purchase_request',
    entity_label: 'Yêu cầu mua hàng',
    code: 'YCMH010126-001',
    doc_status_label: 'Nháp',
    changes: [{ field: 'purpose', label: 'Mục đích mua hàng', old: 'cũ', new: 'mới' }],
    confirm_token: 'tk',
    url: '/procurement/purchase-requests/5',
  }

  it('tool đề xuất sửa có khối proposal thì trả offer kèm token xác nhận', () => {
    const offer = pickUpdateOffer(
      reply([{ name: 'propose_document_update', args: {}, rows: 1, proposal }]),
    )
    expect(offer).toEqual({ conversationId: 7, proposal })
  })

  it('tool bị chặn quyền / lỗi (không có proposal) thì KHÔNG dựng thẻ xác nhận', () => {
    expect(
      pickUpdateOffer(reply([{ name: 'propose_document_update', args: {}, rows: 0 }])),
    ).toBeNull()
  })

  it('lượt không đề xuất gì thì trả null để gỡ thẻ của lượt trước', () => {
    //  Thẻ cũ hiện dai sẽ gây bấm nhầm — token vẫn hết hạn ở backend nhưng đừng thử người dùng.
    expect(pickUpdateOffer(reply([{ name: 'my_approval_tasks', args: {}, rows: 3 }]))).toBeNull()
    expect(pickUpdateOffer(reply(undefined))).toBeNull()
  })

  //  bao-CR-810: hai thẻ phiếu kho. `draft_stock_doc` còn trả khối `draft` nhưng không phải form điền sẵn: không mở nút form.
  it('stock draft and stock confirm tools give a card, not a prefilled form', () => {
    const stockDraft: StockDraftProposal = {
      kind: 'stock_draft_proposal',
      entity: 'stock_doc',
      entity_label: 'phiếu kho',
      title: 'Phiếu xuất',
      summary: [],
      warnings: [],
      assumptions: [],
      confirm_token: 'sd',
    }
    const draftReply = reply([{ name: 'draft_stock_doc', args: {}, rows: 1, proposal: stockDraft, draft: { kind: 'out' } }])
    expect(pickUpdateOffer(draftReply)?.proposal).toBe(stockDraft)
    expect(pickDraftOffer(draftReply)).toBeNull()
    const stockConfirm: StockConfirmProposal = {
      kind: 'stock_confirm_proposal',
      entity: 'stock_doc',
      entity_label: 'phiếu kho',
      id: 9,
      code: 'PX-001',
      url: '/inventory/docs/9',
      summary: [],
      lines: [],
      warnings: [],
      note: '',
      confirm_token: 'sc',
    }
    expect(pickUpdateOffer(reply([{ name: 'propose_stock_confirm', args: {}, rows: 1, proposal: stockConfirm }]))?.proposal).toBe(
      stockConfirm,
    )
  })

  const accountSetup: AccountSetupProposal = {
    kind: 'account_setup_proposal',
    target_label: 'Trần Văn A (NV001)',
    employee: {
      code: 'NV001',
      full_name: 'Trần Văn A',
      department: 'Phòng Thu mua',
      position: 'Nhân viên',
      has_account: true,
      account_active: true,
    },
    lines: [
      { kind: 'role', role_code: 'pur_staff', label: 'Nhân viên thu mua', status: 'thêm' },
      { kind: 'scope', role_code: 'pur_staff', label: 'Loại trừ phòng: Dego Organic', status: 'thêm' },
    ],
    warnings: [],
    changed: 2,
    confirm_token: 'tk-acc',
    url: '/system/permissions/users/9',
  }

  it('bao-CR-435: propose_account_setup proposal is picked with its kind intact', () => {
    const offer = pickUpdateOffer(
      reply([{ name: 'propose_account_setup', args: {}, rows: 2, proposal: accountSetup }]),
    )
    expect(offer).toEqual({ conversationId: 7, proposal: accountSetup })
    expect(offer?.proposal.kind).toBe('account_setup_proposal')
  })

  it('bao-CR-435: the LAST proposal of a turn wins when both tools ran', () => {
    //  Hai thẻ cùng lượt thì thẻ sau đè thẻ trước — cùng luật với draft/file, tránh
    //  dựng hai thẻ xác nhận chồng nhau trong bong bóng chat.
    const offer = pickUpdateOffer(
      reply([
        { name: 'propose_document_update', args: {}, rows: 1, proposal },
        { name: 'propose_account_setup', args: {}, rows: 2, proposal: accountSetup },
      ]),
    )
    expect(offer?.proposal.kind).toBe('account_setup_proposal')
  })

  it('bao-CR-435: account tool blocked / denied (no proposal) does not build a card', () => {
    expect(
      pickUpdateOffer(reply([{ name: 'propose_account_setup', args: {}, rows: 0 }])),
    ).toBeNull()
  })

  it('kh-AI2-7: an approval proposal builds its own confirm card', () => {
    const approval: ApprovalProposal = {
      kind: 'approval_proposal', action: 'reject', entity: 'leave_request', entity_label: 'Đơn nghỉ phép',
      code: 'NP00012', summary: [{ label: 'Mã', value: 'NP00012' }], note: 'Thiếu người thay', step: 'duyệt một bước',
      confirm_token: 'tok-a', url: '/hr/leave-requests/12',
    }
    const offer = pickUpdateOffer(reply([{ name: 'propose_approval', args: {}, rows: 1, proposal: approval }]))
    expect(offer).toEqual({ conversationId: 7, proposal: approval })
  })

  it('a delete proposal also builds a card (it used to be dropped, so the AI asked for a click on nothing)', () => {
    //  AI-0006: `propose_document_delete` dùng chung thẻ sửa nhưng từng thiếu trong bộ tool đề xuất — trợ lý bảo
    //  bấm Xác nhận xóa mà dưới chat không có thẻ nào.
    const del: UpdateProposal = { ...proposal, action: 'delete', changes: [] }
    const offer = pickUpdateOffer(reply([{ name: 'propose_document_delete', args: {}, rows: 1, proposal: del }]))
    expect(offer).toEqual({ conversationId: 7, proposal: del })
  })
})

describe('pickFileOffer', () => {
  it('tool xuất báo cáo có file thì trả tên + đường tải', () => {
    const offer = pickFileOffer(
      reply([
        {
          name: 'export_report_file',
          args: {},
          file: { id: 1, filename: 'bao-cao.docx', size: 10, download_url: '/api/f/1' },
        },
      ]),
    )
    expect(offer).toEqual({
      conversationId: 7,
      filename: 'bao-cao.docx',
      downloadUrl: '/api/f/1',
    })
  })

  it('tool xuất Excel cũng dựng được nút tải — lỗi từng gặp: bộ lọc cứng theo tên tool docx', () => {
    const offer = pickFileOffer(
      reply([
        {
          name: 'export_excel_file',
          args: {},
          file: { id: 2, filename: 'tien-do.xlsx', size: 10, download_url: '/api/f/2' },
        },
      ]),
    )
    expect(offer).toEqual({
      conversationId: 7,
      filename: 'tien-do.xlsx',
      downloadUrl: '/api/f/2',
    })
  })

  it('tool xuất Excel báo cáo Kho cũng dựng nút tải (plan 261225 Trợ lý xuất báo cáo Kho)', () => {
    const offer = pickFileOffer(
      reply([
        {
          name: 'export_stock_report',
          args: { report: 'KB01' },
          file: { id: 3, filename: 'KB01-ton-kho.xlsx', size: 10, download_url: '/api/f/3' },
        },
      ]),
    )
    expect(offer).toEqual({ conversationId: 7, filename: 'KB01-ton-kho.xlsx', downloadUrl: '/api/f/3' })
    expect(pickFileOffer(reply([{ name: 'export_stock_report', args: {} }]))).toBeNull()
  })

  it('không có file thì trả null', () => {
    expect(pickFileOffer(reply([{ name: 'export_report_file', args: {} }]))).toBeNull()
  })
})

describe('draftNavigation — payment', () => {
  function paymentDraft(args: Record<string, unknown>): DraftOffer {
    return { conversationId: 1, target: 'payment', args }
  }

  it('builds ?payables= from payable_ids without passing router state', () => {
    //  YCTT cố ý KHÔNG truyền state: form tự nạp lại khoản nợ dưới quyền người đăng
    //  nhập (CR-025) — truyền state là tin dữ liệu chat, vòng qua hàng rào phạm vi.
    const nav = draftNavigation(paymentDraft({ payable_ids: [3, 7] }))
    expect(nav.to).toBe('/finance/payment-requests/new?payables=3,7')
    expect(nav.state).toBeUndefined()
  })

  it('appends &offsets= when the tool proposed FIFO offsets (CR-264)', () => {
    const nav = draftNavigation(
      paymentDraft({ payable_ids: [3, 7], offsets: { 3: 300, 7: 500 } }),
    )
    expect(nav.to).toBe('/finance/payment-requests/new?payables=3,7&offsets=3:300,7:500')
  })

  it('drops invalid offset entries and omits the param when nothing valid remains', () => {
    const nav = draftNavigation(
      paymentDraft({ payable_ids: [3], offsets: { 0: 100, '-1': 50, 3: 'abc', 4: 0 } }),
    )
    expect(nav.to).toBe('/finance/payment-requests/new?payables=3')
  })

  it('ignores a non-object offsets value from a raw model draft', () => {
    //  args thô do model gõ có thể sai kiểu bất kỳ — không được nổ, chỉ bỏ qua.
    const nav = draftNavigation(paymentDraft({ payable_ids: [3], offsets: '3:300' }))
    expect(nav.to).toBe('/finance/payment-requests/new?payables=3')
  })
})

describe('pickRestoredOffers (thẻ còn sau khi tải lại)', () => {
  const stockDraft = {
    kind: 'stock_draft_proposal',
    entity: 'stock_doc',
    entity_label: 'phiếu kho',
    title: 'Phiếu xuất',
    summary: [],
    warnings: [],
    assumptions: [],
    confirm_token: 'tok-sd',
  } as StockDraftProposal
  const file = { id: 3, filename: 'bao-cao.xlsx', size: 10, download_url: '/api/assistant/files/3' }

  function message(id: number, role: 'user' | 'assistant', offers?: AssistantOffer[]): AssistantMessage {
    return {
      id,
      role: role === 'user' ? 1 : 2,
      role_name: role,
      content: 'x',
      attachments: [],
      provider: null,
      model: null,
      usage: { input_tokens: 0, output_tokens: 0, thinking_tokens: 0, cache_read_tokens: 0, cache_write_tokens: 0 },
      created_at: null,
      ...(offers ? { offers } : {}),
    }
  }

  function detail(messages: AssistantMessage[]): ConversationDetail {
    return { id: 9, title: 't', provider: null, model: null, last_message_at: null, created_at: null, messages }
  }

  it('takes the card and the file of the last assistant message, marked as restored with its message id', () => {
    const got = pickRestoredOffers(
      detail([
        message(1, 'user'),
        message(2, 'assistant', [
          { name: 'draft_stock_doc', rows: 1, proposal: stockDraft },
          { name: 'export_excel_file', rows: 1, file },
        ]),
      ]),
    )
    expect(got.update).toEqual({ conversationId: 9, proposal: stockDraft, messageId: 2, restored: true })
    expect(got.file).toEqual({ conversationId: 9, filename: 'bao-cao.xlsx', downloadUrl: '/api/assistant/files/3' })
  })

  it('gives nothing when the last message is the user question, or has no offers, or the server is old', () => {
    expect(pickRestoredOffers(detail([message(2, 'assistant', [{ name: 'draft_stock_doc', rows: 1, proposal: stockDraft }]), message(3, 'user')]))).toEqual({ update: null, file: null })
    expect(pickRestoredOffers(detail([message(2, 'assistant', [])]))).toEqual({ update: null, file: null })
    expect(pickRestoredOffers(detail([message(2, 'assistant')]))).toEqual({ update: null, file: null })
    expect(pickRestoredOffers(detail([]))).toEqual({ update: null, file: null })
    expect(pickRestoredOffers(undefined)).toEqual({ update: null, file: null })
  })

  it('drops a card kind outside the rebuild list but keeps the file of the same message', () => {
    const odd = { ...stockDraft, kind: 'something_new' } as unknown as StockDraftProposal
    const got = pickRestoredOffers(
      detail([message(2, 'assistant', [{ name: 'draft_stock_doc', rows: 1, proposal: odd }, { name: 'export_report_file', rows: 1, file }])]),
    )
    expect(got.update).toBeNull()
    expect(got.file?.filename).toBe('bao-cao.xlsx')
  })

  it('carries the live message id for Skip', () => {
    const live = { ...reply([{ name: 'draft_stock_doc', args: {}, rows: 1, proposal: stockDraft }]), message_id: 44 }
    expect(pickUpdateOffer(live)?.messageId).toBe(44)
    expect(pickUpdateOffer(live)?.restored).toBeUndefined()
  })
})
