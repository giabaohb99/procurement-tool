import { TriangleAlert } from 'lucide-react'

export interface BomWarningItem {
  key: string
  text: string
}

/** Khối cảnh báo của bản hoặc của kết quả bung. Chỉ để đọc, không bao giờ chặn nút nào. */
export function BomWarningList({ title, items }: { title: string; items: BomWarningItem[] }) {
  if (items.length === 0) return null
  return (
    <div
      role="alert"
      className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950 dark:text-amber-100"
    >
      <p className="flex items-center gap-2 font-medium">
        <TriangleAlert className="size-4 shrink-0" aria-hidden />
        {title} ({items.length})
      </p>
      <ul className="mt-1 list-disc space-y-0.5 pl-6">
        {items.map((item) => (
          <li key={item.key} className="break-words">
            {item.text}
          </li>
        ))}
      </ul>
    </div>
  )
}
