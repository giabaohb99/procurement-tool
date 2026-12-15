import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { expiryTone, productLegalTone } from '../utils/legal-display'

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
export function ProductLegalBadge({ display, label }: { display: number | null | undefined; label: string | undefined }) {
  if (!label) return null
  return (
    <Badge variant="secondary" className={cn('border-0', TONE_CLASS[productLegalTone(display)])}>
      {label}
    </Badge>
  )
}
