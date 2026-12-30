import { Lock } from 'lucide-react'

import type { BomDetail } from '../types/bom'

/** Báo bản định mức còn phần người xem chưa được cấp quyền, nêu đúng tên phần, để không ai tưởng bản đang thiếu dòng (duoc-CR-933). */
export function BomContentHiddenNotice({ bom }: { bom: Pick<BomDetail, 'content_hidden' | 'hidden_parts'> }) {
  if (!bom.content_hidden) return null
  const parts = bom.hidden_parts ?? []
  return (
    <p className="flex items-center gap-2 rounded-md bg-muted/60 px-3 py-2 text-xs text-muted-foreground">
      <Lock className="size-3.5 shrink-0" aria-hidden />
      {parts.length > 0 ? `Bản này còn phần ${parts.join('; ')}, bạn chưa được cấp quyền xem.` : 'Bản này còn phần bạn chưa được cấp quyền xem.'}
    </p>
  )
}
