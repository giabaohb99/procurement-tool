import { Check, Info, Loader2, X } from 'lucide-react'
import type { ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'

import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { Button } from '@/shared/ui/button'
import { assistantApi } from '../api/assistant-api'
import type { AssistantProposal } from '../types/assistant'
import { rememberProposalResult } from '../utils/proposal-results'
import type { UpdateOffer } from '../utils/reply-offers'
import { ProposalSummary } from './stock-proposal-parts'

export const STATUS_UNCHECKED = 'Chưa kiểm được đề xuất này còn dùng được không. Tải lại trang để thử lại.'

interface RestoredProposalGateProps {
  offer: UpdateOffer
  /** Thẻ thật (có nút); chỉ dựng khi máy chủ trả `open`, hoặc `used` có kết quả đủ để thẻ tự vẽ trạng thái đã xong. */
  children: ReactNode
  onDismiss: () => void
  onNavigate?: () => void
}

/**
 * Cửa của thẻ lấy lại từ tin đã lưu (plan 261225 thẻ còn sau khi tải lại, mục 4.4): hỏi `proposal-status` một lần rồi mới hiện nút.
 *
 * - đang hỏi: tóm tắt, chưa có nút bấm;
 * - `open`: thẻ bình thường;
 * - `used`: ghi kết quả theo mã ký rồi dựng thẻ, thẻ đọc lại kết quả và vẽ trạng thái đã xong. Kết quả không có đường mở phiếu (thẻ
 *   Tạo mã, sửa danh mục gốc) thì chỉ hiện câu của máy chủ;
 * - `changed`, `expired`: tóm tắt, câu của máy chủ, Mở phiếu nếu thẻ có đường, Bỏ qua; không có nút chính;
 * - hỏi lỗi (mạng, 5xx...): thẻ phiếu dựng bình thường, máy chủ vẫn kiểm lại khi bấm. Thẻ lập bộ tài khoản thì không hiện nút.
 *
 * Đường này chỉ để hiện cho đúng; nút bấm vẫn đi đường cũ và máy chủ kiểm lại từ đầu.
 */
export function RestoredProposalGate({ offer, children, onDismiss, onNavigate }: RestoredProposalGateProps) {
  const token = offer.proposal.confirm_token
  const status = useQuery({
    queryKey: queryKeys.assistant.proposalStatus(token),
    queryFn: () => assistantApi.proposalStatus(token),
    retry: false,
    staleTime: Infinity,
  })

  if (status.isPending) return <RestoredNotice proposal={offer.proposal} loading onDismiss={onDismiss} />

  if (status.isError) {
    if (offer.proposal.kind === 'account_setup_proposal') {
      return (
        <RestoredNotice
          proposal={offer.proposal}
          message={STATUS_UNCHECKED}
          onDismiss={onDismiss}
          onNavigate={onNavigate}
        />
      )
    }
    return <>{children}</>
  }

  const { state, message, result } = status.data
  if (state === 'open') return <>{children}</>
  if (state === 'used' && result && typeof result.url === 'string' && result.url) {
    //  Ghi trước khi dựng thẻ: thẻ đọc kết quả theo mã ký ngay lúc tạo state. Ghi lại cùng một giá trị nên gọi nhiều lần vô hại.
    rememberProposalResult(token, result)
    return <>{children}</>
  }
  return (
    <RestoredNotice
      proposal={offer.proposal}
      message={message}
      done={state === 'used'}
      onDismiss={onDismiss}
      onNavigate={onNavigate}
    />
  )
}

/** Tiêu đề ngắn của thẻ, chung cho mọi loại. */
function proposalHeading(proposal: AssistantProposal): string {
  switch (proposal.kind) {
    case 'update_proposal':
      return `Đề xuất ${proposal.action === 'delete' ? 'xóa' : 'sửa'} ${proposal.entity_label} ${proposal.code}`
    case 'approval_proposal':
      return `Đề xuất ${proposal.action === 'approve' ? 'duyệt' : 'từ chối'} ${proposal.entity_label} ${proposal.code}`
    case 'stock_draft_proposal':
      return `Đề xuất lập ${proposal.title}`
    case 'stock_confirm_proposal':
      return `Đề xuất xác nhận vào sổ ${proposal.code}`
    case 'product_draft_proposal':
      return `Đề xuất tạo mã ${proposal.title}`
    case 'master_data_proposal':
      return proposal.heading
    case 'account_setup_proposal':
      return `Đề xuất bộ tài khoản cho ${proposal.target_label}`
    default:
      return `Đề xuất ${proposal.title}`
  }
}

/** Tóm tắt còn đọc được khi không có nút: bảng tóm tắt của thẻ, hoặc các dòng đổi của thẻ sửa, thẻ tài khoản. */
function proposalRows(proposal: AssistantProposal): { label: string; value: string }[] {
  if ('summary' in proposal) return proposal.summary
  if (proposal.kind === 'update_proposal') {
    return proposal.changes.map((c) => ({ label: c.label, value: `${c.old || '(trống)'} → ${c.new || '(trống)'}` }))
  }
  if (proposal.kind === 'account_setup_proposal') {
    return proposal.lines.map((line) => ({ label: line.label, value: line.status }))
  }
  return []
}

function proposalUrl(proposal: AssistantProposal): string {
  return 'url' in proposal && typeof proposal.url === 'string' ? proposal.url : ''
}

function RestoredNotice({
  proposal,
  message,
  loading,
  done,
  onDismiss,
  onNavigate,
}: {
  proposal: AssistantProposal
  message?: string
  loading?: boolean
  done?: boolean
  onDismiss: () => void
  onNavigate?: () => void
}) {
  const navigate = useNavigate()
  const url = loading ? '' : proposalUrl(proposal)
  return (
    <div className="border-t bg-muted/40 px-4 py-2.5">
      <div className="text-xs font-medium break-words">{proposalHeading(proposal)}</div>
      <div className="max-h-40 overflow-y-auto">
        <ProposalSummary rows={proposalRows(proposal)} />
      </div>
      <p className="mt-1.5 flex items-start gap-1.5 text-xs text-muted-foreground" role="status">
        {loading ? (
          <Loader2 className="mt-0.5 size-3.5 shrink-0 animate-spin" />
        ) : done ? (
          <Check className="mt-0.5 size-3.5 shrink-0 text-success" />
        ) : (
          <Info className="mt-0.5 size-3.5 shrink-0" />
        )}
        <span className="break-words">{loading ? 'Đang kiểm đề xuất này còn dùng được không…' : message}</span>
      </p>
      <div className="mt-2 flex items-center justify-end gap-2">
        <Button type="button" size="sm" variant="ghost" onClick={onDismiss}>
          <X />
          Bỏ qua
        </Button>
        {url ? (
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={() => {
              onNavigate?.()
              navigate(url)
            }}
          >
            {proposal.kind === 'account_setup_proposal' ? 'Mở phân quyền' : 'Mở phiếu'}
          </Button>
        ) : null}
      </div>
    </div>
  )
}
