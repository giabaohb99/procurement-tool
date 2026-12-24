import { AlertTriangle } from 'lucide-react'

import { extractErrorMessage } from '@/core/api'

/** Lỗi bấm thẻ phiếu kho: câu hiện cho người dùng + máy chủ đã trả lời (có mã HTTP) hay chưa. */
export interface StockCardError {
  message: string
  status: number | null
}

export const ASK_AGAIN = 'Hỏi lại Trợ lý để có đề xuất mới.'

/** Không tới được máy chủ (L4-4 kiểm lượt 4): mã ký vẫn còn hạn, máy chủ chốt dùng một lần nên bấm lại không lập trùng. */
export const NETWORK_ERROR = 'Mất kết nối tới máy chủ. Kiểm tra mạng rồi bấm lại, phiếu không bị lập trùng.'

export function toStockCardError(error: unknown): StockCardError {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  if (typeof status !== 'number') return { message: NETWORK_ERROR, status: null }
  return { message: extractErrorMessage(error), status }
}

/** Bảng tóm tắt `[{label, value}]` do máy chủ dựng; dòng rỗng bỏ qua. */
export function ProposalSummary({ rows }: { rows: { label: string; value: string }[] }) {
  const shown = rows.filter((row) => row.value)
  if (shown.length === 0) return null
  return (
    <dl className="mt-1.5 grid grid-cols-[auto_1fr] gap-x-2 gap-y-0.5 text-xs">
      {shown.map((row, index) => (
        <div key={`${row.label}-${index}`} className="contents">
          <dt className="text-muted-foreground">{row.label}:</dt>
          <dd className="break-words">{row.value}</dd>
        </div>
      ))}
    </dl>
  )
}

/** Cảnh báo hiện nổi (màu cảnh báo). Không chặn nút: người dùng đọc rồi tự quyết. */
export function ProposalWarnings({ items, label }: { items: string[]; label: string }) {
  const shown = items.filter(Boolean)
  if (shown.length === 0) return null
  return (
    <ul
      aria-label={label}
      className="mt-1.5 space-y-0.5 rounded-md border border-warning/40 bg-warning/10 px-2 py-1.5 text-xs"
    >
      {shown.map((text, index) => (
        <li key={index} className="flex items-start gap-1.5">
          <AlertTriangle className="mt-px size-3.5 shrink-0 text-warning" />
          <span className="break-words">{text}</span>
        </li>
      ))}
    </ul>
  )
}

export function ProposalError({ error, hint }: { error: StockCardError; hint?: string }) {
  return (
    <p className="mt-1.5 flex items-start gap-1.5 text-xs text-destructive" role="alert">
      <AlertTriangle className="mt-px size-3.5 shrink-0" />
      <span>
        {error.message}
        {hint ? ` ${hint}` : null}
      </span>
    </p>
  )
}
