import { Check, FilePlus, Loader2, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { assistantApi } from '../api/assistant-api'
import type { ConfirmStockDraftResult, StockDraftProposal } from '../types/assistant'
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
 * Mã ký của thẻ này KHÔNG tự hết hiệu lực sau lần dùng đầu: bấm lại là thêm một phiếu Nháp nữa. Vì vậy nút khóa ngay trong
 * tick (ref, không chỉ `disabled`), sau khi xong thì thẻ thay hẳn bằng kết quả, và lỗi nào cũng gỡ nút (không biết máy chủ đã
 * tạo phiếu hay chưa thì không cho bấm lại, người dùng hỏi lại Trợ lý).
 */
export function StockDraftProposalCard({ proposal, onDismiss, onNavigate }: StockDraftProposalCardProps) {
  const navigate = useNavigate()
  const busy = useRef(false)
  const [saving, setSaving] = useState(false)
  const [done, setDone] = useState<ConfirmStockDraftResult | null>(null)
  const [error, setError] = useState<StockCardError | null>(null)

  const handleConfirm = async () => {
    if (busy.current || done || error) return
    busy.current = true
    setSaving(true)
    try {
      setDone(await assistantApi.confirmStockDraft(proposal.confirm_token))
    } catch (err) {
      setError(toStockCardError(err))
    } finally {
      setSaving(false)
    }
  }

  if (done) {
    const saveWarnings = done.save_warnings.map((item) => item.message).filter(Boolean)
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
        <ProposalWarnings items={saveWarnings} label="Cảnh báo khi lưu phiếu" />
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
        <ProposalError error={error} hint={ASK_AGAIN} />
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
        {error ? null : (
          <Button type="button" size="sm" disabled={saving} onClick={() => void handleConfirm()}>
            {saving ? <Loader2 className="animate-spin" /> : <FilePlus />}
            Lập phiếu nháp
          </Button>
        )}
      </div>
    </div>
  )
}
