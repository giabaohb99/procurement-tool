import { Lock } from 'lucide-react'

/** Báo bản định mức còn phần bán thành phẩm mà người xem chưa được cấp quyền (duoc-CR-927), để không ai tưởng bản đang thiếu dòng. */
export function BomFormulaHiddenNotice() {
  return (
    <p className="flex items-center gap-2 rounded-md bg-muted/60 px-3 py-2 text-xs text-muted-foreground">
      <Lock className="size-3.5 shrink-0" aria-hidden />
      Bản này còn phần bán thành phẩm, bạn chưa được cấp quyền xem.
    </p>
  )
}
