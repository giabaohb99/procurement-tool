import { LEGAL_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { expiryTone, productLegalTone } from '../utils/legal-display'
import { legalBizStatusTone, legalCategoryTone } from '../utils/legal-tone'

/** Nhãn tình trạng HẠN của giấy hoặc hồ sơ (`LEGAL_EXPIRY_STATE`). Nhãn do máy chủ trả; chưa có thì không vẽ. */
export function ExpiryStateBadge({ state, label }: { state: number | null | undefined; label: string | undefined }) {
  if (!label) return null
  return (
    <Badge variant="secondary" className={cn('border-0', TONE_CLASS[expiryTone(state)])}>
      {label}
    </Badge>
  )
}

/** Nhãn tình trạng pháp lý hiện trên mã (`PRODUCT_LEGAL_DISPLAY`, chín giá trị). */
export function ProductLegalBadge({
  display,
  label,
  wrap,
}: {
  display: number | null | undefined
  label: string | undefined
  /** Cột hẹp: nhãn dài xuống dòng thay vì bị cắt (duoc-CR-882). */
  wrap?: boolean
}) {
  if (!label) return null
  return (
    <Badge
      variant="secondary"
      className={cn('border-0', wrap && 'shrink whitespace-normal rounded-md text-left', TONE_CLASS[productLegalTone(display)])}
    >
      {label}
    </Badge>
  )
}

/** Nhãn LOẠI tên pháp lý (`LEGAL_CATEGORY`), cùng bảng màu ở danh sách và trang chi tiết. */
export function LegalCategoryBadge({ category, label }: { category: number | null | undefined; label: string | undefined }) {
  if (!label) return null
  return (
    <Badge variant="outline" className={cn('border-transparent font-normal', TONE_CLASS[legalCategoryTone(category)])}>
      {label}
    </Badge>
  )
}

/** Nhãn *Đang dùng* / *Ngưng dùng* của một tên pháp lý. */
export function LegalActiveBadge({ active }: { active: boolean }) {
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[active ? 'done' : 'neutral'])}>
      {active ? 'Đang dùng' : 'Ngưng dùng'}
    </Badge>
  )
}

/** Nhãn tình trạng KINH DOANH của hồ sơ (`LEGAL_BIZ_STATUS`); chữ do máy chủ trả, màu theo mã. */
export function LegalBizStatusBadge({ status, label }: { status: number | null | undefined; label: string | undefined }) {
  if (!label) return null
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[legalBizStatusTone(status)])}>
      {label}
    </Badge>
  )
}

/** Chỉ hiện khi hồ sơ đã NGƯNG (kinh doanh hoặc sử dụng): đứng cạnh nhãn hạn giấy để *Còn hạn* không bị hiểu là còn làm được. */
export function LegalStoppedBadge({ status, label }: { status: number; label: string }) {
  if (status !== LEGAL_BIZ_STATUS_CODE.BUSINESS_STOPPED && status !== LEGAL_BIZ_STATUS_CODE.USE_STOPPED) return null
  return <LegalBizStatusBadge status={status} label={label} />
}

/** Gạch mờ cho ô không có giá trị, thay cho việc lặp chữ *Chưa ghi* ở mọi ô. */
export function LegalBlank() {
  return <span className="text-muted-foreground/60">—</span>
}
