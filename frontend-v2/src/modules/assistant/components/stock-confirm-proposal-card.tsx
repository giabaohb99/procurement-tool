import { BookCheck, Check, Loader2, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { formatQuantity } from '@/shared/utils/format-money'
import { Button } from '@/shared/ui/button'
import { assistantApi } from '../api/assistant-api'
import type { ConfirmStockPostResult, StockConfirmProposal } from '../types/assistant'
import { recallProposalResult, rememberProposalResult } from '../utils/proposal-results'
import {
  ASK_AGAIN,
  ProposalError,
  ProposalSummary,
  ProposalWarnings,
  toStockCardError,
  type StockCardError,
} from './stock-proposal-parts'

interface StockConfirmProposalCardProps {
  proposal: StockConfirmProposal
  /** Người dùng bấm Bỏ qua: gỡ thẻ (mã ký tự hết hạn sau 15 phút ở máy chủ). */
  onDismiss: () => void
  /** Gọi trước khi mở phiếu: bong bóng chat dùng để tự thu gọn. */
  onNavigate?: () => void
}

const STALE_HINT = 'Phiếu vẫn ở trạng thái Nháp. ' + ASK_AGAIN

/** Số thay đổi có dấu: +10 khi nhập, -5 khi xuất. */
function signedQty(value: string | null): string {
  const text = formatQuantity(value)
  if (!text || text.startsWith('-') || Number(value) === 0) return text
  return `+${text}`
}

/**
 * Thẻ *Xác nhận vào sổ* một phiếu kho Nháp qua Trợ lý web (bao-CR-810, plan 261223 công cụ AI Kho mục 15.1). Trợ lý chỉ đề
 * xuất; tồn chỉ đổi khi người dùng bấm nút ở đây. Cảnh báo của bước xem trước hiện NGAY TRÊN nút để người dùng thấy trước khi
 * bấm. Máy chủ kiểm lại phiếu, tồn, cảnh báo lúc bấm: đã đổi thì trả 409, phiếu vẫn Nháp, thẻ gỡ nút và bảo hỏi lại Trợ lý.
 */
export function StockConfirmProposalCard({ proposal, onDismiss, onNavigate }: StockConfirmProposalCardProps) {
  const navigate = useNavigate()
  const busy = useRef(false)
  const [saving, setSaving] = useState(false)
  const [done, setDone] = useState(() => recallProposalResult<ConfirmStockPostResult>(proposal.confirm_token))
  const [error, setError] = useState<StockCardError | null>(null)
  //  Máy chủ đã trả lời lỗi (409/400/403/404): mã ký này không dùng lại được. Lỗi mạng thì còn bấm lại được: máy chủ kiểm
  //  phiếu đã hết Nháp nên không ghi đôi.
  const dead = error?.status != null

  const handleConfirm = async () => {
    if (busy.current) return
    busy.current = true
    setSaving(true)
    setError(null)
    try {
      const result = await assistantApi.confirmStockPost(proposal.confirm_token)
      setDone(rememberProposalResult(proposal.confirm_token, result))
    } catch (err) {
      setError(toStockCardError(err))
      busy.current = false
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
        {done.note ? <p className="mt-1.5 text-xs text-muted-foreground">{done.note}</p> : null}
      </div>
    )
  }

  return (
    <div className="border-t bg-muted/40 px-4 py-2.5">
      <div className="flex items-center gap-1.5 text-xs font-medium">
        <BookCheck className="size-3.5 text-primary" />
        <span>
          Đề xuất xác nhận {proposal.entity_label} {proposal.code} vào sổ
        </span>
      </div>

      <ProposalSummary rows={proposal.summary} />
      {proposal.note ? (
        <p className="mt-1 text-xs">
          <span className="text-muted-foreground">Ghi chú: </span>
          <span className="font-medium">{proposal.note}</span>
        </p>
      ) : null}

      {proposal.lines.length > 0 ? (
        <div className="mt-1.5 overflow-x-auto">
          <table className="w-full text-xs" aria-label="Tồn trước và sau khi xác nhận">
            <thead className="text-muted-foreground">
              <tr className="border-b">
                <th className="py-1 pr-2 text-left font-normal">Dòng</th>
                <th className="py-1 pr-2 text-left font-normal">Mã hàng</th>
                <th className="py-1 pr-2 text-left font-normal">Kho</th>
                <th className="py-1 pr-2 text-right font-normal">Tồn trước</th>
                <th className="py-1 pr-2 text-right font-normal">Thay đổi</th>
                <th className="py-1 text-right font-normal">Tồn sau</th>
              </tr>
            </thead>
            <tbody>
              {proposal.lines.map((line, index) => (
                <tr key={`${line.line_no}-${index}`} className="border-b last:border-0">
                  <td className="py-1 pr-2 tabular-nums">{line.line_no}</td>
                  <td className="py-1 pr-2">{line.product_code}</td>
                  <td className="py-1 pr-2">{line.warehouse}</td>
                  <td className="py-1 pr-2 text-right tabular-nums">{formatQuantity(line.qty_before)}</td>
                  <td className="py-1 pr-2 text-right tabular-nums">{signedQty(line.qty_change)}</td>
                  <td className="py-1 text-right font-medium tabular-nums">{formatQuantity(line.qty_after)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <ProposalWarnings items={proposal.warnings} label="Cảnh báo trước khi xác nhận" />

      {error ? (
        <ProposalError error={error} hint={error.status === 409 ? STALE_HINT : dead ? ASK_AGAIN : undefined} />
      ) : (
        <p className="mt-1.5 text-xs text-muted-foreground">
          Phiếu chưa vào sổ, tồn chưa đổi. Chỉ ghi khi bạn bấm Xác nhận vào sổ.
        </p>
      )}

      <div className="mt-2 flex items-center justify-end gap-2">
        <Button type="button" size="sm" variant="ghost" disabled={saving} onClick={onDismiss}>
          <X />
          Bỏ qua
        </Button>
        {dead ? null : (
          <Button type="button" size="sm" disabled={saving} onClick={() => void handleConfirm()}>
            {saving ? <Loader2 className="animate-spin" /> : <BookCheck />}
            Xác nhận vào sổ
          </Button>
        )}
      </div>
    </div>
  )
}
