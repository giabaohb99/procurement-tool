import { cn } from '@/shared/utils/cn'
import type { LegalNameDetail } from '../types/legal'
import { LegalActiveBadge, LegalCategoryBadge } from './legal-state-badge'

/**
 * Khối dưới tên ở đầu trang. Hàng 1: loại (có màu, cùng bảng màu với danh sách), đang dùng / ngưng dùng, mã chữ đơn cách mờ (mã do máy
 * sinh, chỉ để đối chiếu). Hàng 2: hoạt chất và ghi chú dạng chữ thường. 17/12/2026 (anh Được: "cụm header này nhìn cũng xấu"): bỏ dải
 * có viền chạy hết bề ngang chỉ để chứa một ô Hoạt chất; ghi chú trống thì không vẽ, hoạt chất trống thì ghi mờ là CHƯA ghi.
 * Điện thoại (duoc-CR-861): bỏ mã (chuỗi máy sinh, người đọc không dùng tới; màn rộng vẫn có) và bỏ hoạt chất chưa ghi, để đầu trang không ăn sáu hàng.
 */
export function LegalNameHeaderBadges({ name }: { name: LegalNameDetail }) {
  return (
    <span className="flex min-w-0 flex-col gap-1.5">
      <span className="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1">
        <LegalCategoryBadge category={name.category} label={name.category_label} />
        <LegalActiveBadge active={name.is_active} />
        <span className="font-mono text-xs text-muted-foreground [overflow-wrap:anywhere] max-md:hidden">{name.code}</span>
      </span>
      <span className="flex min-w-0 flex-wrap gap-x-6 gap-y-0.5 text-sm max-md:flex-col max-md:text-xs">
        <span className={cn('min-w-0 break-words', !name.active_ingredient && 'max-md:hidden')}>
          <span className="text-muted-foreground">Hoạt chất: </span>
          {name.active_ingredient ? <span className="font-medium text-foreground">{name.active_ingredient}</span> : <span className="text-muted-foreground">Chưa ghi hoạt chất</span>}
        </span>
        {name.note && (
          <span className="min-w-0 break-words">
            <span className="text-muted-foreground">Ghi chú: </span>
            <span className="text-foreground max-md:text-muted-foreground">{name.note}</span>
          </span>
        )}
      </span>
    </span>
  )
}
