import type { ReactNode } from 'react'

/** Một dòng nhãn / giá trị trong khung chi tiết bên phải (giấy phép, hợp đồng, giấy pháp lý). */
export function DetailSheetRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="grid grid-cols-[9rem_1fr] gap-2 py-1.5 text-sm">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="min-w-0 break-words">{children || <span className="text-muted-foreground">Chưa ghi</span>}</dd>
    </div>
  )
}
