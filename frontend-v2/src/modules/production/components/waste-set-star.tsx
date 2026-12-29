import { Star } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { useWasteSetMutations } from '../hooks/use-waste-sets'
import type { WasteSet } from '../types/bom-waste'
import { toastOnError } from '../utils/toast-on-error'

/** Dấu sao bộ hay dùng: chung cả công ty, bộ có sao đứng đầu danh sách. */
export function WasteSetStar({ set, canWrite }: { set: WasteSet; canWrite: boolean }) {
  const { update } = useWasteSetMutations()
  const icon = <Star className={cn('size-4', set.is_favorite ? 'fill-current text-warning' : 'text-muted-foreground/60')} />
  if (!canWrite) return set.is_favorite ? <span role="img" aria-label="Hay dùng">{icon}</span> : null
  return (
    <Button
      type="button"
      variant="ghost"
      size="icon-sm"
      className="size-7 shrink-0"
      aria-pressed={set.is_favorite}
      aria-label={`Hay dùng ${set.name}`}
      title={set.is_favorite ? 'Bỏ hay dùng' : 'Hay dùng, đưa lên đầu'}
      onClick={(e) => {
        e.stopPropagation()
        void toastOnError(() => update.mutateAsync({ id: set.id, is_favorite: !set.is_favorite }))
      }}
      onKeyDown={(e) => e.stopPropagation()}
    >
      {icon}
    </Button>
  )
}
