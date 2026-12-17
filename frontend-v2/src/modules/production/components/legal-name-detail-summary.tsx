import type { LegalNameDetail } from '../types/legal'
import { LegalActiveBadge, LegalCategoryBadge } from './legal-state-badge'

/** Hàng nhãn dưới tên ở đầu trang: loại (có màu, cùng bảng màu với danh sách), đang dùng / ngưng dùng, rồi mã chữ đơn cách mờ (mã do máy sinh, chỉ để đối chiếu). */
export function LegalNameHeaderBadges({ name }: { name: LegalNameDetail }) {
  return (
    <span className="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1">
      <LegalCategoryBadge category={name.category} label={name.category_label} />
      <LegalActiveBadge active={name.is_active} />
      <span className="font-mono text-xs text-muted-foreground [overflow-wrap:anywhere]">{name.code}</span>
    </span>
  )
}

/**
 * Dải thông tin gọn dưới đầu trang (thay thẻ trắng to hai ô trước đây): nhãn nhỏ đứng trước giá trị. Ghi chú trống thì không vẽ;
 * hoạt chất trống thì ghi mờ để người xem biết là CHƯA ghi chứ không phải chưa tải.
 */
export function LegalNameInfoStrip({ name }: { name: LegalNameDetail }) {
  return (
    <dl className="flex flex-wrap gap-x-10 gap-y-2 rounded-lg border bg-card px-4 py-2.5 text-sm">
      <div className="flex min-w-0 items-baseline gap-2">
        <dt className="shrink-0 text-xs text-muted-foreground">Hoạt chất</dt>
        <dd className="min-w-0 break-words font-medium">
          {name.active_ingredient || <span className="font-normal text-muted-foreground">Chưa ghi hoạt chất</span>}
        </dd>
      </div>
      {name.note && (
        <div className="flex min-w-0 items-baseline gap-2">
          <dt className="shrink-0 text-xs text-muted-foreground">Ghi chú</dt>
          <dd className="min-w-0 break-words">{name.note}</dd>
        </div>
      )}
    </dl>
  )
}
