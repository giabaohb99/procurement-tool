import { Progress } from '@/shared/ui/progress'

/** *Đã điền 3/8 ô* của khối Thuộc tính (duoc-CR-888). */
export function AttributeFillProgress({ filled, total }: { filled: number; total: number }) {
  return (
    <div className="flex items-center gap-2 text-xs text-muted-foreground">
      <span>Đã điền {filled}/{total} ô</span>
      <Progress value={total > 0 ? (filled / total) * 100 : 0} aria-label="Số ô thuộc tính đã điền" className="h-1.5 w-20" />
    </div>
  )
}
