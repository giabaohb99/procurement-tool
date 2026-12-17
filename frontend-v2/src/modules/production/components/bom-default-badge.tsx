import { Badge } from '@/shared/ui/badge'

/** Huy hiệu chữ "Mặc định" của bản định mức đang là bản dùng chính; một kiểu duy nhất ở mọi nơi (không biểu tượng). */
export function BomDefaultBadge() {
  return <Badge variant="secondary" className="text-[11px]">Mặc định</Badge>
}
