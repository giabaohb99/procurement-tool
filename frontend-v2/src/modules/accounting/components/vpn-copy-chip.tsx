import type { LucideIcon } from 'lucide-react'

import { CopyButton } from '@/shared/ui/copy-button'
import { cn } from '@/shared/utils/cn'

interface VpnCopyChipProps {
  icon: LucideIcon
  value: string
  /** Đọc trong câu báo "Đã chép ...". */
  label: string
  /** Chữ mono cho mã / địa chỉ (tên miền, IP:cổng, mã NV); chữ thường cho tên công ty, email. */
  mono?: boolean
}

/**
 * Chip trên thẻ danh tính có nút CHÉP — người dùng hay cần dán tên miền / IP:cổng vào MISA, app VPN, hay mã NV / email
 * vào chỗ khác. Dùng ở trang chi tiết máy chủ và trang chi tiết nhân sự VPN (anh Được 07/12/2026: "có chức năng copy").
 */
export function VpnCopyChip({ icon: Icon, value, label, mono = false }: VpnCopyChipProps) {
  return (
    <span
      className={cn(
        'inline-flex h-6 max-w-full items-center gap-1 rounded-md border pr-0.5 pl-2 text-xs',
        mono && 'font-mono',
      )}
    >
      <Icon className="size-3 shrink-0 text-muted-foreground" aria-hidden />
      <span className="truncate">{value}</span>
      <CopyButton value={value} label={label} className="size-5 shrink-0 [&_svg]:size-3" />
    </span>
  )
}
