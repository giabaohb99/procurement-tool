import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { Card } from '@/shared/ui/card'
import { CopyButton } from '@/shared/ui/copy-button'
import { cn } from '@/shared/utils/cn'

export interface VpnIdentityInfo {
  label: string
  value: string | undefined
  mono?: boolean
  /** Có nút chép bên cạnh (mặc định có). Tắt cho giá trị không ai cần dán đi đâu (trạng thái online…). */
  copyable?: boolean
}

export interface VpnIdentityStat {
  icon: LucideIcon
  label: string
  value: string
}

interface VpnIdentityCardProps {
  /** Ô hình đại diện: chữ viết tắt (người) hay biểu tượng (máy chủ). */
  media: ReactNode
  /** Huy hiệu cạnh hình đại diện (vai trò, trạng thái). */
  badges?: ReactNode
  /** Đúng BỐN mục — lưới 4 cột ở `lg`, 2 × 2 ở `2xl`. */
  infos: VpnIdentityInfo[]
  /** Đúng BA ô số. */
  stats: VpnIdentityStat[]
  /** Khuôn 4 cột ở `lg` (`lg:grid-cols-[...]`) — cột dài cột ngắn theo dữ liệu; mặc định chia đều. */
  infoColsClassName?: string
}

/** Một dòng thông tin "nhãn — giá trị + nút chép"; giá trị trống thì ghi "—" và không có nút chép. */
function InfoRow({ label, value, mono = false, copyable = true }: VpnIdentityInfo) {
  return (
    <div className="flex min-w-0 items-center justify-between gap-3 py-2 sm:flex-col sm:items-start sm:justify-start sm:gap-0.5 sm:py-0">
      <span className="shrink-0 text-xs text-muted-foreground">{label}</span>
      <span className="flex max-w-full min-w-0 items-center gap-1">
        <span className={cn('truncate text-sm', mono ? 'font-mono' : 'font-medium')} title={value}>
          {value || '—'}
        </span>
        {value && copyable && <CopyButton value={value} label={label.toLowerCase()} />}
      </span>
    </div>
  )
}

/**
 * Một ô số. Điện thoại bỏ biểu tượng: ô chỉ ~110px, giữ biểu tượng thì nhãn "Đang kết nối" / "Có quyền" bị cắt "…".
 */
function StatTile({ icon: Icon, label, value }: VpnIdentityStat) {
  return (
    <div className="flex min-w-0 items-center gap-2.5 rounded-lg bg-muted/50 px-3 py-2.5">
      <Icon className="size-4 shrink-0 text-muted-foreground max-sm:hidden" aria-hidden />
      <div className="min-w-0">
        <div className="text-base leading-tight font-semibold tabular-nums">{value}</div>
        <div className="truncate text-xs text-muted-foreground">{label}</div>
      </div>
    </div>
  )
}

/**
 * Khung thẻ danh tính dùng chung của hai trang chi tiết VPN — nhân sự (`VpnPersonIdentityCard`) và máy chủ
 * (`VpnServerIdentityCard`) — để hai trang cùng một dáng (duoc-CR-806, 10/12/2026).
 *
 * Ba tầng: hình đại diện + huy hiệu → bốn mục nhãn–giá trị có nút chép → dải ba ô số. Bản trước của cả hai trang dồn mọi
 * thứ thành một chùm chip: trên điện thoại thành một đống ô nhỏ so le, bị chê "không cân đối".
 *
 * - Điện thoại: mỗi mục một dòng "nhãn … giá trị" kẻ vạch; ba ô số một hàng.
 * - `sm`…`2xl`: xếp chồng, nhãn TRÊN giá trị (2 rồi 4 cột), ba ô số trải ĐỦ bề ngang. "Nhãn trái, giá trị mép phải" trên
 *   thẻ 1100px thì giữa hai thứ là một khoảng trống dài cả gang tay.
 * - Từ `2xl` (≥ 1536px): MỘT dải ngang ngăn bằng vạch dọc [hình + huy hiệu] | [thông tin 2 × 2] | [ba ô số]. Bản xếp
 *   chồng ở màn này bị chê "kì": ba ô số dồn góc trái, nửa phải trống. Dải ngang ở màn 1280px lại bóp thông tin còn
 *   2 cột × 140px nên chỉ bật từ `2xl`.
 */
export function VpnIdentityCard({
  media,
  badges,
  infos,
  stats,
  infoColsClassName,
}: VpnIdentityCardProps) {
  return (
    <Card className="gap-4 p-4 sm:p-5 2xl:flex-row 2xl:items-center 2xl:gap-0">
      <div className="flex items-center gap-3 2xl:w-48 2xl:shrink-0 2xl:flex-col 2xl:items-start 2xl:gap-2 2xl:pr-6">
        {media}
        {badges && <div className="flex flex-wrap items-center gap-1.5">{badges}</div>}
      </div>

      <div
        className={cn(
          'grid divide-y sm:grid-cols-2 sm:gap-x-8 sm:gap-y-3 sm:divide-y-0 lg:grid-cols-4',
          infoColsClassName,
          '2xl:min-w-0 2xl:flex-1 2xl:grid-cols-2 2xl:border-l 2xl:px-6',
        )}
      >
        {infos.map((info) => (
          <InfoRow key={info.label} {...info} />
        ))}
      </div>

      <div className="grid grid-cols-3 gap-2 2xl:w-[26rem] 2xl:shrink-0 2xl:border-l 2xl:pl-6">
        {stats.map((stat) => (
          <StatTile key={stat.label} {...stat} />
        ))}
      </div>
    </Card>
  )
}
