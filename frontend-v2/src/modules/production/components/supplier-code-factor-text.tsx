import { cn } from '@/shared/utils/cn'
import { factorSentence } from '../utils/decimal-format'

interface Props {
  theirUnit: string | null | undefined
  factor: string | number | null | undefined
  stockUnit: string | null | undefined
  className?: string
}

/**
 * Câu quy đổi của một cặp mã nhà cung cấp để HIỂN THỊ (duoc-CR-840): `1 Bao = 25 Cái` đậm, một khối liền (không bị cắt giữa
 * chừng, xuống dòng được khi đơn vị dài); chưa khai hệ số thì hiện nhẹ `Chưa khai quy đổi`. Dùng chung ở thẻ khổ hẹp và cột Quy đổi.
 */
export function SupplierCodeFactorText({ theirUnit, factor, stockUnit, className }: Props) {
  const sentence = factorSentence(theirUnit, factor, stockUnit)
  if (!sentence) return <span className={cn('text-sm text-muted-foreground', className)}>Chưa khai quy đổi</span>
  return <strong className={cn('font-semibold tabular-nums text-foreground [overflow-wrap:anywhere]', className)}>{sentence}</strong>
}
