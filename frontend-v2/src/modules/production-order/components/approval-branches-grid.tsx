import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDateTimeSeconds } from '@/shared/utils/format-date'
import { branchState, isSigned } from '../config/branch-state'

/** Một nhánh của luồng duyệt nhiều nhánh, không gắn chặt với Sản xuất. */
export interface ApprovalBranchCell {
  key: string
  name: string
  stage: number
  /** Mã tình trạng, xem `config/branch-state.ts`. */
  state: number
  by_name: string
  at: string | null
  comment: string
  /** Người xem đến lượt duyệt nhánh này. */
  can_act?: boolean
}

/**
 * Lưới các nhánh duyệt (plan điều 66): một dòng tóm tắt, bảy ô trên một hàng, bấm cả ô là mở khung thông tin của bộ phận.
 * Ô tới lượt người đang xem viền đậm và ghi *Cần bạn duyệt*; duyệt, trả lại, từ chối nằm trong khung.
 */
export function ApprovalBranchesGrid({ branches, onOpen }: { branches: ApprovalBranchCell[]; onOpen: (key: string) => void }) {
  const signed = branches.filter((branch) => isSigned(branch.state)).length
  const waiting = branches.filter((branch) => branch.state === 2).map((branch) => branch.name)
  return (
    <div className="space-y-2.5">
      <p className="text-sm">
        <b>
          Đã duyệt {signed}/{branches.length}
        </b>
        {waiting.length > 0 && <span className="text-muted-foreground">, đang chờ: {waiting.join(', ')}</span>}
      </p>
      <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
        {branches.map((branch) => {
          const state = branchState(branch.state)
          return (
            <li key={branch.key} aria-label={branch.name} className="min-w-0">
              <button
                type="button"
                title={`Mở thông tin bộ phận ${branch.name}`}
                className={cn(
                  'flex h-full w-full flex-col items-start rounded-md border bg-card px-3 py-2 text-left text-sm transition-colors hover:border-primary hover:bg-muted/40',
                  branch.can_act && 'border-2 border-primary',
                )}
                onClick={() => onOpen(branch.key)}
              >
                <span className="font-medium">{branch.name}</span>
                <Badge
                  variant="outline"
                  className={cn('mt-1 border-transparent whitespace-normal', TONE_CLASS[branch.can_act ? 'progress' : state.tone])}
                >
                  {branch.can_act ? 'Cần bạn duyệt' : state.label}
                </Badge>
                {branch.at && (
                  <span className="mt-1 text-xs text-muted-foreground">
                    {formatDateTimeSeconds(branch.at)}
                    <br />
                    {branch.by_name}
                  </span>
                )}
                {branch.comment && <span className="mt-1 text-xs whitespace-pre-line">{branch.comment}</span>}
              </button>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
