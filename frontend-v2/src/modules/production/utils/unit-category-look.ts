import { Box, Droplets, Hash, Package, Ruler, Scale, Square, type LucideIcon } from 'lucide-react'

import { UNIT_CATEGORY, UNIT_CATEGORY_CODE as C } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'

/** Biểu tượng và màu của từng nhóm đơn vị, để lướt mắt là phân biệt được. */
const CATEGORY_LOOK: Record<number, { icon: LucideIcon; tone: StatusTone }> = {
  [C.UNCATEGORIZED]: { icon: Box, tone: 'neutral' },
  [C.COUNT]: { icon: Hash, tone: 'handoff' },
  [C.MASS]: { icon: Scale, tone: 'pending' },
  [C.VOLUME]: { icon: Droplets, tone: 'progress' },
  [C.LENGTH]: { icon: Ruler, tone: 'done' },
  [C.AREA]: { icon: Square, tone: 'done' },
  [C.PACKAGING]: { icon: Package, tone: 'active' },
}

/** Biểu tượng, màu và nhãn của một nhóm; mã lạ hoặc trống coi là *Chưa phân nhóm*. */
export function getUnitCategoryLook(category: number | undefined) {
  const code = category !== undefined && category in CATEGORY_LOOK ? category : C.UNCATEGORIZED
  return { ...CATEGORY_LOOK[code], label: UNIT_CATEGORY.find((o) => o.value === String(code))?.label ?? '' }
}
