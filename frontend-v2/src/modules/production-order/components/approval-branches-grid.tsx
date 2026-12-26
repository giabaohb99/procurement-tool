import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'

/** Một nhánh của luồng duyệt nhiều nhánh, không gắn chặt với Sản xuất. */
export interface ApprovalBranchCell {
  key: string
  name: string
  stage: number
  /** 1 chưa tới lượt, 2 chờ duyệt, 3 đã duyệt, 4 trả lại, 5 từ chối, 6 giữ kết quả lần gửi trước, 7 kẹt, 8 đã dừng (phiên hủy). */
  state: number
  by_name: string
  at: string | null
  comment: string
  /** Người xem đến lượt duyệt nhánh này: ô hiện ba nút Duyệt, Trả lại, Từ chối. */
  can_act?: boolean
}

const STATE: Record<number, { label: string; tone: StatusTone }> = {
  1: { label: 'Chưa tới lượt', tone: 'neutral' },
  2: { label: 'Chờ duyệt', tone: 'pending' },
  3: { label: 'Đã duyệt', tone: 'done' },
  4: { label: 'Trả lại', tone: 'returned' },
  5: { label: 'Từ chối', tone: 'danger' },
  6: { label: 'Giữ kết quả', tone: 'done' },
  7: { label: 'Kẹt, không ra người duyệt', tone: 'danger' },
  8: { label: 'Đã dừng', tone: 'neutral' },
}

interface ApprovalBranchesGridProps {
  branches: ApprovalBranchCell[]
  /** Tiêu đề nhỏ ở đầu lưới, ví dụ *Bảy bộ phận*. */
  title?: string
  /** Dòng giải thích ở đầu lưới. */
  hint?: string
  /** Mở khung thông tin của bộ phận (M9); `approving` khi mở từ nút Duyệt. Không truyền thì không có dòng chữ mở. */
  onOpenInfo?: (key: string, approving: boolean) => void
  /** Trả lại hoặc Từ chối ở ô của nhánh người xem đến lượt. */
  onDecide?: (key: string, kind: 'return' | 'reject') => void
}

/**
 * Lưới các nhánh duyệt (thiết kế màn hình mục 5.5): mỗi bộ phận một ô gồm tên, tình trạng, người và ngày ký
 * hoặc chặng đang chờ, ý kiến, dòng chữ mở khung ghi; ô của nhánh người xem đến lượt có Duyệt, Trả lại, Từ chối
 * (Duyệt mở khung ghi ở chế độ duyệt, không duyệt thẳng). Vẽ phía trên dòng thời gian duyệt.
 */
export function ApprovalBranchesGrid({ branches, title, hint, onOpenInfo, onDecide }: ApprovalBranchesGridProps) {
  return (
    <div className="space-y-2">
      {title && <h3 className="text-sm font-semibold">{title}</h3>}
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-6">
        {branches.map((branch) => {
          const state = STATE[branch.state] ?? STATE[1]
          const signed = (branch.state === 3 || branch.state === 6) && branch.at
          return (
            <li key={branch.key} className="min-w-0 rounded-md border bg-card px-3 py-2 text-sm" aria-label={branch.name}>
              <span className="block font-medium">{branch.name}</span>
              <Badge variant="outline" className={cn('mt-1 border-transparent', TONE_CLASS[state.tone])}>
                {state.label}
              </Badge>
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
                  onClick={() => onOpenInfo(branch.key, false)}
                >
                  {branch.can_act ? 'Ghi thông tin của bộ phận' : 'Xem thông tin bộ phận'}
                </button>
              )}
              {branch.can_act && (onOpenInfo || onDecide) && (
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {onOpenInfo && (
                    <Button type="button" size="sm" className="h-7" onClick={() => onOpenInfo(branch.key, true)}>
                      Duyệt
                    </Button>
                  )}
                  {onDecide && (
                    <>
                      <Button type="button" size="sm" variant="outline" className="h-7" onClick={() => onDecide(branch.key, 'return')}>
                        Trả lại
                      </Button>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        className="h-7 text-destructive"
                        onClick={() => onDecide(branch.key, 'reject')}
                      >
                        Từ chối
                      </Button>
                    </>
                  )}
                </div>
              )}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
