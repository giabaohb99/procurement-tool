import { Loader2, PackagePlus, X } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { useProductBatchConfirm } from '../hooks/use-product-batch-confirm'
import type { ProductBatchProposal } from '../types/assistant'
import { ProductBatchRowItem } from './product-batch-row-item'
import { ProposalWarnings } from './stock-proposal-parts'

interface ProductBatchProposalCardProps {
  proposal: ProductBatchProposal
  onDismiss: () => void
  /** Gọi trước khi mở trang của mã: bong bóng chat dùng để tự thu gọn. */
  onNavigate?: () => void
}

/**
 * Bảng nhiều mã đọc từ tệp hoặc lời nhắn (duoc-CR-904): tick mã cần rồi bấm một lần.
 *
 * Dòng sẵn sàng được tick sẵn, trừ dòng có cảnh báo trùng: người dùng phải tự tick, khỏi tạo trùng cả loạt. Dòng thiếu thông tin
 * vẫn nằm trong bảng kèm câu hỏi, không tick được.
 */
export function ProductBatchProposalCard({ proposal, onDismiss, onNavigate }: ProductBatchProposalCardProps) {
  const navigate = useNavigate()
  const { rows } = proposal
  const { created, errors, progress, createRows } = useProductBatchConfirm(rows)
  const [picked, setPicked] = useState(
    () => new Set(rows.filter((row) => row.confirm_token && row.warnings.length === 0).map((row) => row.line)),
  )

  const open = rows.filter((row) => row.confirm_token && !created[row.line] && !errors[row.line]?.dead)
  const chosen = open.filter((row) => picked.has(row.line))
  const createdCount = Object.keys(created).length
  const saving = progress != null

  const toggleRow = (line: number, checked: boolean) =>
    setPicked((old) => {
      const next = new Set(old)
      if (checked) next.add(line)
      else next.delete(line)
      return next
    })

  return (
    <div className="border-t bg-muted/40 px-4 py-2.5">
      <div className="flex items-center gap-2 text-xs font-medium">
        {open.length > 0 ? (
          <Checkbox
            aria-label="Chọn tất cả"
            disabled={saving}
            checked={chosen.length === 0 ? false : chosen.length === open.length ? true : 'indeterminate'}
            onCheckedChange={(value) => setPicked(new Set(value === true ? open.map((row) => row.line) : []))}
          />
        ) : null}
        <span className="min-w-0 break-words">
          {createdCount > 0 ? `Đã tạo ${createdCount}/${rows.length} mã` : `Đề xuất tạo ${rows.length} mã`}
        </span>
      </div>
      <ProposalWarnings items={proposal.notes} label="Lưu ý của danh sách" />

      {/* Danh sách dài cuộn trong thẻ, không đẩy ô chat ra khỏi màn 13 inch. */}
      <ul aria-label="Các mã sắp tạo" className="mt-2 max-h-64 divide-y overflow-y-auto rounded-md border bg-background">
        {rows.map((row) => (
          <ProductBatchRowItem
            key={row.line}
            row={row}
            checked={picked.has(row.line) && !row.problem}
            selectable={!saving && open.includes(row)}
            created={created[row.line]}
            error={errors[row.line]}
            onToggle={(checked) => toggleRow(row.line, checked)}
            onOpen={(url) => {
              onNavigate?.()
              navigate(url)
            }}
          />
        ))}
      </ul>

      <div className="mt-2 flex flex-wrap items-center justify-end gap-2">
        {open.length > 0 ? (
          <p className="w-full text-xs text-muted-foreground sm:mr-auto sm:w-auto">Mã hàng không đổi được sau khi tạo.</p>
        ) : null}
        <Button type="button" size="sm" variant="ghost" disabled={saving} onClick={onDismiss}>
          <X />
          {open.length > 0 ? 'Bỏ qua' : 'Đóng'}
        </Button>
        {open.length > 0 ? (
          <Button type="button" size="sm" disabled={saving || chosen.length === 0} onClick={() => void createRows(chosen)}>
            {saving ? <Loader2 className="animate-spin" /> : <PackagePlus />}
            {progress ? `Đang tạo ${progress.done + 1}/${progress.total}` : `Tạo ${chosen.length} mã`}
          </Button>
        ) : null}
      </div>
    </div>
  )
}
