import { ScanLine } from 'lucide-react'

interface ScanStartButtonProps {
  onClick: () => void
}

/** Nút lớn duy nhất khi vừa vào màn *Quét mã*: bấm chỗ nào trong khung cũng bật camera. */
export function ScanStartButton({ onClick }: ScanStartButtonProps) {
  return (
    <button type="button" onClick={onClick}
      className="flex min-h-72 w-full flex-col items-center justify-center gap-4 rounded-xl border bg-card p-6 text-center shadow-xs transition-colors hover:bg-muted/50 focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-none active:bg-muted max-md:min-h-[55svh]">
      <span className="flex size-28 items-center justify-center rounded-full bg-primary text-primary-foreground"><ScanLine aria-hidden className="size-14" /></span>
      <span>
        <span className="block text-lg font-semibold">Bấm để quét</span>
        <span className="mt-1 block text-sm text-muted-foreground">QR, mã vạch hoặc số seri</span>
      </span>
    </button>
  )
}
