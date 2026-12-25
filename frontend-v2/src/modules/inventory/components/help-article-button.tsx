import { CircleHelp } from 'lucide-react'

import { helpArticleUrl, type HelpArticleKey } from '@/modules/inventory/config/help-articles'
import { Button } from '@/shared/ui/button'
import type { HeaderAction } from '@/shared/ui/detail-page-header'

interface HelpArticleButtonProps {
  article: HelpArticleKey
  /** Theo cỡ các nút khác cùng hàng (Tồn kho, Kho tổng dùng `sm`). */
  size?: 'default' | 'sm'
}

/**
 * Nút **Hướng dẫn**: mở bài HDSD của màn ở Trung tâm trợ giúp trong tab mới.
 * Môi trường không khai `VITE_HELP_URL` thì không vẽ gì.
 */
export function HelpArticleButton({ article, size = 'default' }: HelpArticleButtonProps) {
  const href = helpArticleUrl(article)
  if (!href) return null
  return (
    <Button type="button" variant="outline" size={size} asChild>
      <a href={href} target="_blank" rel="noreferrer" title="Mở bài hướng dẫn sử dụng của màn này trong tab mới">
        <CircleHelp className="size-4" />
        <span className="max-md:sr-only">Hướng dẫn</span>
      </a>
    </Button>
  )
}

/**
 * Nút Hướng dẫn cho dải nút của `DetailPageHeader`. Trả `null` (bị bỏ khỏi mảng) khi không có
 * Trung tâm trợ giúp: khai một mục rỗng thì khổ rộng vẫn vẽ vạch ngăn, khổ hẹp vẫn hiện nút ⋯.
 */
export function helpHeaderAction(article: HelpArticleKey): HeaderAction | null {
  if (!helpArticleUrl(article)) return null
  return { key: 'help', group: 'utility', node: <HelpArticleButton article={article} /> }
}
