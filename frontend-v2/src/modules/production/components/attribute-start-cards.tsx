import { SearchSelect } from '@/shared/ui/search-select'
import type { StartGroup } from '../utils/start-group-options'

/** Kèm một ô tìm là vừa một hàng năm cột ở laptop. */
const MAX_CARDS = 4
const TITLE = 'Hàng này thuộc loại nào?'
const CARD = 'flex w-full min-w-0 cursor-pointer flex-col gap-0.5 rounded-lg border bg-card px-3 py-2.5 text-left transition-colors hover:border-primary hover:bg-primary/5 focus-visible:border-primary focus-visible:outline-none'

function StartCard({ title, detail, onClick }: { title: string; detail: string; onClick: () => void }) {
  return (
    <button type="button" className={CARD} onClick={onClick}>
      <span className="text-sm font-medium break-words">{title}</span>
      <span className="line-clamp-1 text-xs text-muted-foreground">{detail}</span>
    </button>
  )
}

interface GroupStartCardsProps {
  groups: StartGroup[]
  onPick: (groupName: string) => void
  /** Hàng không thuộc loại nào: bày luôn các ô hay dùng. */
  onSkip: () => void
}

/** Chưa có phân loại (duoc-CR-892): bấm một thẻ là điền ô Phân loại hàng và hiện đủ ô cần khai. */
export function GroupStartCards({ groups, onPick, onSkip }: GroupStartCardsProps) {
  const rest = groups.slice(MAX_CARDS)
  return (
    <div role="group" aria-label={TITLE} className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
        <p className="text-sm text-muted-foreground">{TITLE}</p>
        <button type="button" className="cursor-pointer text-sm text-primary hover:underline" onClick={onSkip}>Không thuộc loại nào, tự điền</button>
      </div>
      <div className="grid grid-cols-2 gap-2 @2xl:grid-cols-3 @4xl:grid-cols-5">
        {groups.slice(0, MAX_CARDS).map((g) => <StartCard key={g.id} title={g.name} detail={g.attributeNames.join(', ')} onClick={() => onPick(g.name)} />)}
        {rest.length > 0 && (
          <SearchSelect className="h-full min-h-11" ariaLabel="Tìm loại khác" value="" placeholder="Loại khác…" searchPlaceholder="Gõ tên phân loại…" emptyMessage="Không có phân loại này."
            options={rest.map((g) => ({ value: g.name, label: g.name }))} onChange={(name) => { if (name) onPick(name) }} />
        )}
      </div>
    </div>
  )
}
