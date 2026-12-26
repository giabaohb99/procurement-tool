import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'

/** Một nhánh của luồng duyệt nhiều nhánh, không gắn chặt với Sản xuất. */
export interface ApprovalBranchCell {
  key: string
  name: string
  stage: number
  /** 1 chưa tới lượt, 2 chờ duyệt, 3 đã duyệt, 4 trả lại, 5 từ chối, 6 giữ kết quả lần gửi trước, 7 kẹt. */
  state: number
  by_name: string
  at: string | null
  comment: string
}

const STATE: Record<number, { label: string; tone: StatusTone }> = {
  1: { label: 'Chưa tới lượt', tone: 'neutral' },
  2: { label: 'Chờ duyệt', tone: 'pending' },
  3: { label: 'Đã duyệt', tone: 'done' },
  4: { label: 'Trả lại', tone: 'returned' },
  5: { label: 'Từ chối', tone: 'danger' },
  6: { label: 'Giữ kết quả', tone: 'done' },
  7: { label: 'Kẹt, không ra người duyệt', tone: 'danger' },
}

interface ApprovalBranchesGridProps {
  branches: ApprovalBranchCell[]
  /** Dòng giải thích ở đầu lưới. */
  hint?: string
  /** Mở khung thông tin của bộ phận (M9); không truyền thì không có dòng chữ mở. */
  onOpenInfo?: (key: string) => void
}

/**
 * Lưới các nhánh duyệt (thiết kế màn hình mục 5.5): mỗi bộ phận một ô gồm tên, tình trạng, người và ngày ký
 * hoặc chặng đang chờ, ý kiến. Vẽ phía trên dòng thời gian duyệt.
 */
export function ApprovalBranchesGrid({ branches, hint, onOpenInfo }: ApprovalBranchesGridProps) {
  return (
    <div className="space-y-2">
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-4">
        {branches.map((branch) => {
          const state = STATE[branch.state] ?? STATE[1]
          const signed = (branch.state === 3 || branch.state === 6) && branch.at
          return (
            <li key={branch.key} className="min-w-0 rounded-md border bg-card px-3 py-2 text-sm" aria-label={branch.name}>
              <div className="flex items-start justify-between gap-2">
                <span className="font-medium">{branch.name}</span>
                <Badge variant="outline" className={cn('shrink-0 border-transparent', TONE_CLASS[state.tone])}>
                  {state.label}
                </Badge>
              </div>
              <p className="mt-1 text-xs text-muted-foreground">
                {signed
                  ? `${branch.by_name}, ${formatDate(branch.at)}`
                  : branch.stage === 1
                    ? 'Chặng 1'
                    : 'Chặng 2, cùng lúc'}
              </p>
              {branch.comment && <p className="mt-1 text-xs whitespace-pre-line">{branch.comment}</p>}
              {onOpenInfo && (
                <button
                  type="button"
                  className="mt-1 text-xs text-primary hover:underline"
                  onClick={() => onOpenInfo(branch.key)}
                >
                  Thông tin bộ phận đã ghi
                </button>
              )}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
