import { ArrowRight } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import type { ProductHistoryChange } from '../types/product-history'
import { describeHistoryChange, type DescribedChange } from '../utils/history-change-text'

/** Số cặp nhãn - giá trị hiện sẵn ở dòng thêm / xóa; còn lại mở ra mới hiện đủ (bản chụp một dòng có thể rất dài). */
const PREVIEW_PAIRS = 4

function ChangeRow({ item }: { item: DescribedChange }) {
  const [expanded, setExpanded] = useState(false)
  const shownPairs = expanded ? item.pairs : item.pairs.slice(0, PREVIEW_PAIRS)
  const hiddenCount = item.pairs.length - shownPairs.length

  return (
    <li className="min-w-0 space-y-0.5 break-words text-sm">
      <div className="text-xs text-muted-foreground">
        {item.where}
        {item.field ? ` · ${item.field}` : ` · ${item.opLabel}`}
      </div>
      {item.maskNote && <p className="italic text-muted-foreground">{item.maskNote}</p>}
      {item.before !== null && item.after !== null && (
        <div className="flex flex-col gap-0.5 sm:flex-row sm:items-baseline sm:gap-2">
          <span className="text-muted-foreground">{item.before}</span>
          <ArrowRight className="hidden size-3 shrink-0 self-center text-muted-foreground sm:block" />
          <span className="font-medium">{item.after}</span>
        </div>
      )}
      {shownPairs.length > 0 && (
        <p>
          {shownPairs.map((pair, index) => (
            <span key={`${pair.label}-${index}`}>
              {index > 0 && ', '}
              <span className="text-muted-foreground">{pair.label}</span> {pair.value}
            </span>
          ))}
          {hiddenCount > 0 && (
            <Button
              type="button"
              variant="link"
              size="xs"
              className="ml-1 h-auto p-0"
              onClick={() => setExpanded(true)}
            >
              và {hiddenCount} ô khác
            </Button>
          )}
        </p>
      )}
    </li>
  )
}

/** Danh sách ô đổi của MỘT mục lịch sử; quy tắc hiện từng loại ô nằm ở `describeHistoryChange`. */
export function ProductHistoryChangeList({ changes }: { changes: ProductHistoryChange[] }) {
  return (
    <ul className="mt-1 space-y-2 border-l-2 border-muted pl-3">
      {changes.map((change) => (
        <ChangeRow key={change.id} item={describeHistoryChange(change)} />
      ))}
    </ul>
  )
}
