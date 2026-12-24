import { Check, FilePlus, Loader2, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { assistantApi } from '../api/assistant-api'
import type { ConfirmStockDraftResult, StockDraftProposal } from '../types/assistant'
import { recallProposalResult, rememberProposalResult } from '../utils/proposal-results'
import {
  ASK_AGAIN,
  ProposalError,
  ProposalSummary,
  ProposalWarnings,
  toStockCardError,
  type StockCardError,
} from './stock-proposal-parts'

interface StockDraftProposalCardProps {
  proposal: StockDraftProposal
  /** Người dùng bấm Bỏ qua: gỡ thẻ (mã ký tự hết hạn sau 15 phút ở máy chủ). */
  onDismiss: () => void
  /** Gọi trước khi mở phiếu: bong bóng chat dùng để tự thu gọn. */
  onNavigate?: () => void
}

/**
 * Thẻ *Lập phiếu nháp* của Trợ lý web (bao-CR-810, plan 261223 công cụ AI Kho mục 15.1). Trợ lý chỉ soạn; phiếu Nháp chỉ được
 * tạo khi người dùng bấm nút ở đây, tồn chưa đổi.
 *
 * Mã ký dùng một lần ở máy chủ: bấm lại trả phiếu đã lập kèm `already_done`, không lập thêm. Thẻ vẫn khóa nút ngay trong tick
 * (ref), nhớ kết quả theo mã ký (`proposal-results`) để đóng mở bong bóng không làm nút sáng lại. Máy chủ trả lỗi (400/403...)
 * thì gỡ nút, bảo hỏi lại Trợ lý; lỗi mạng thì giữ nút cho bấm lại (L4-4).
 */
export function StockDraftProposalCard({ proposal, onDismiss, onNavigate }: StockDraftProposalCardProps) {
  const navigate = useNavigate()
  const busy = useRef(false)
  const [saving, setSaving] = useState(false)
  const [done, setDone] = useState(() => recallProposalResult<ConfirmStockDraftResult>(proposal.confirm_token))
  const [error, setError] = useState<StockCardError | null>(null)
  //  Máy chủ đã trả lời lỗi: mã ký này không dùng được nữa. Lỗi mạng (status null) thì còn bấm lại.
  const dead = error?.status != null

  const handleConfirm = async () => {
    if (busy.current || done || dead) return
    busy.current = true
    setSaving(true)
    setError(null)
    try {
      const result = await assistantApi.confirmStockDraft(proposal.confirm_token)
      setDone(rememberProposalResult(proposal.confirm_token, result))
    } catch (err) {
      const cardError = toStockCardError(err)
      setError(cardError)
      if (cardError.status == null) busy.current = false
    } finally {
      setSaving(false)
    }
  }

  if (done) {
    return (
      <div className="border-t bg-muted/40 px-4 py-2.5">
        <div className="flex items-center justify-between gap-3">
          <p className="flex min-w-0 items-center gap-1.5 text-xs text-muted-foreground">
            <Check className="size-4 shrink-0 text-success" />
            <span className="break-words">{done.message}</span>
          </p>
          <Button
            size="sm"
            variant="outline"
            className="shrink-0"
            onClick={() => {
              onNavigate?.()
              navigate(done.url)
            }}
          >
            Mở phiếu
          </Button>
        </div>
        {done.confirm_block ? <p className="mt-1.5 text-xs text-muted-foreground">{done.confirm_block}</p> : null}
        <ProposalWarnings items={done.save_warnings ?? []} label="Cảnh báo khi lưu phiếu" />
      </div>
    )
  }

  return (
    <div className="border-t bg-muted/40 px-4 py-2.5">
      <div className="flex items-center gap-1.5 text-xs font-medium">
        <FilePlus className="size-3.5 text-primary" />
        <span>Đề xuất lập {proposal.title}</span>
      </div>

      <ProposalSummary rows={proposal.summary} />
      <ProposalWarnings items={proposal.warnings} label="Cảnh báo của phiếu" />
      {proposal.assumptions.length > 0 ? (
        <ul className="mt-1.5 space-y-0.5 text-[11px] text-muted-foreground">
          {proposal.assumptions.map((text, index) => (
            <li key={index}>{text}</li>
          ))}
        </ul>
      ) : null}

      {error ? (
        <ProposalError error={error} hint={dead ? ASK_AGAIN : undefined} />
      ) : (
        <p className="mt-1.5 text-xs text-muted-foreground">
          Phiếu chưa được lập. Bấm Lập phiếu nháp thì phiếu ở trạng thái Nháp, tồn chưa đổi.
        </p>
      )}

      <div className="mt-2 flex items-center justify-end gap-2">
        <Button type="button" size="sm" variant="ghost" disabled={saving} onClick={onDismiss}>
          <X />
          Bỏ qua
        </Button>
        {dead ? null : (
          <Button type="button" size="sm" disabled={saving} onClick={() => void handleConfirm()}>
            {saving ? <Loader2 className="animate-spin" /> : <FilePlus />}
            Lập phiếu nháp
          </Button>
        )}
      </div>
    </div>
  )
}
