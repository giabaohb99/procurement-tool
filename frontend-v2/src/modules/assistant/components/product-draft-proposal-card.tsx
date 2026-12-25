import { Check, Loader2, PackagePlus, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { assistantApi } from '../api/assistant-api'
import type { ConfirmProductDraftResult, MasterDataProposal, ProductDraftProposal } from '../types/assistant'
import { recallProposalResult, rememberProposalResult } from '../utils/proposal-results'
import {
  ASK_AGAIN,
  ProposalError,
  ProposalSummary,
  ProposalWarnings,
  toStockCardError,
  type StockCardError,
} from './stock-proposal-parts'

const NETWORK_ERROR = 'Mất kết nối tới máy chủ. Kiểm tra mạng rồi bấm lại, không bị ghi hai lần.'

interface ProductDraftProposalCardProps {
  proposal: ProductDraftProposal | MasterDataProposal
  onDismiss: () => void
  /** Gọi trước khi mở trang của mã: bong bóng chat dùng để tự thu gọn. */
  onNavigate?: () => void
}

/** Chữ trên thẻ: tạo mã sản phẩm viết sẵn ở đây, các loại dữ liệu gốc khác lấy theo máy chủ. */
function getCardTexts(proposal: ProductDraftProposal | MasterDataProposal) {
  if (proposal.kind === 'master_data_proposal') {
    return {
      heading: proposal.heading,
      confirm: proposal.confirm_label,
      open: proposal.open_label,
      pending: proposal.pending_note,
      warnings: 'Cảnh báo',
    }
  }
  return {
    heading: `Đề xuất tạo mã ${proposal.title}`,
    confirm: 'Tạo mã',
    open: 'Mở mã',
    pending: 'Chưa tạo gì. Mã hàng không đổi được sau khi tạo.',
    warnings: 'Cảnh báo của mã',
  }
}

/**
 * Thẻ *Tạo mã* của Trợ lý web (duoc-CR-902), dùng chung cho các loại dữ liệu gốc khác (duoc-CR-903). Trợ lý chỉ soạn; mã chỉ được tạo khi người dùng bấm nút ở đây.
 *
 * Mã ký dùng một lần ở máy chủ, thẻ khóa nút ngay trong tick (ref) và nhớ kết quả theo mã ký. Máy chủ trả lỗi (mã vừa bị người
 * khác lấy, mất quyền...) thì gỡ nút, bảo hỏi lại Trợ lý; lỗi mạng thì giữ nút cho bấm lại.
 */
export function ProductDraftProposalCard({ proposal, onDismiss, onNavigate }: ProductDraftProposalCardProps) {
  const navigate = useNavigate()
  const texts = getCardTexts(proposal)
  const busy = useRef(false)
  const [saving, setSaving] = useState(false)
  const [done, setDone] = useState(() => recallProposalResult<ConfirmProductDraftResult>(proposal.confirm_token))
  const [error, setError] = useState<StockCardError | null>(null)
  const dead = error?.status != null

  const handleConfirm = async () => {
    if (busy.current || done || dead) return
    busy.current = true
    setSaving(true)
    setError(null)
    try {
      const result = await assistantApi.confirmProductDraft(proposal.confirm_token)
      setDone(rememberProposalResult(proposal.confirm_token, result))
    } catch (err) {
      const cardError = toStockCardError(err)
      setError(cardError.status == null ? { ...cardError, message: NETWORK_ERROR } : cardError)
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
            type="button"
            size="sm"
            variant="outline"
            className="shrink-0"
            onClick={() => {
              onNavigate?.()
              navigate(done.url)
            }}
          >
            {texts.open}
          </Button>
        </div>
        <ProposalWarnings items={done.save_warnings} label="Phần chưa lưu được" />
      </div>
    )
  }

  return (
    <div className="border-t bg-muted/40 px-4 py-2.5">
      <div className="flex items-center gap-1.5 text-xs font-medium">
        <PackagePlus className="size-3.5 text-primary" />
        <span className="min-w-0 break-words">{texts.heading}</span>
      </div>

      {/* Nhiều thuộc tính thì cuộn trong thẻ, không đẩy ô chat ra khỏi màn 13 inch. */}
      <div className="max-h-56 overflow-y-auto">
        <ProposalSummary rows={proposal.summary} />
        <ProposalWarnings items={proposal.warnings} label={texts.warnings} />
        {proposal.assumptions.length > 0 ? (
          <ul className="mt-1.5 space-y-0.5 text-[11px] text-muted-foreground">
            {proposal.assumptions.map((text) => (
              <li key={text}>{text}</li>
            ))}
          </ul>
        ) : null}
      </div>

      {error ? (
        <ProposalError error={error} hint={dead ? ASK_AGAIN : undefined} />
      ) : (
        <p className="mt-1.5 text-xs text-muted-foreground">{texts.pending}</p>
      )}

      <div className="mt-2 flex items-center justify-end gap-2">
        <Button type="button" size="sm" variant="ghost" disabled={saving} onClick={onDismiss}>
          <X />
          Bỏ qua
        </Button>
        {dead ? null : (
          <Button type="button" size="sm" disabled={saving} onClick={() => void handleConfirm()}>
            {saving ? <Loader2 className="animate-spin" /> : <PackagePlus />}
            {texts.confirm}
          </Button>
        )}
      </div>
    </div>
  )
}
