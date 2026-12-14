import { Info } from 'lucide-react'

import { buildScopeNotice } from '../utils/stock-scope'

/** Dòng báo *Chưa được giao kho nào* (chữ của máy chủ), dạng thông tin, không phải lỗi. Không có `message` thì không vẽ gì. */
export function StockScopeNotice({ message }: { message: string | null | undefined }) {
  const text = buildScopeNotice(message)
  if (!text) return null
  return (
    <p
      role="status"
      className="flex items-center gap-2 rounded-md border bg-muted/40 px-3 py-2 text-sm text-muted-foreground"
    >
      <Info className="size-4 shrink-0" />
      {text}
    </p>
  )
}
