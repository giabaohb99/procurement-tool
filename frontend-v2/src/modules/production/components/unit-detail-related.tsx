import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { AuditTimeline } from '@/shared/audit'
import { useAuditLogs } from '@/shared/audit/use-audit-logs'
import { appRoutes } from '@/shared/constants/app-routes'
import { UNIT_CATEGORY_CODE } from '@/shared/constants/statuses'
import { useCrudList } from '@/shared/crud/use-crud'
import { Card } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import type { Unit } from '../types/unit'
import { getUnitCategoryLook } from '../utils/unit-category-look'
import { getUnitConversionText } from '../utils/unit-display'

/** Đơn vị cùng nhóm, lớn trước. */
function sortSiblings(units: Unit[]) {
  return [...units].sort(
    (a, b) => Number(b.factor_to_base ?? 0) - Number(a.factor_to_base ?? 0) || a.name.localeCompare(b.name, 'vi') || a.id - b.id,
  )
}

/**
 * Cột phải (điện thoại: phần dưới) trang chi tiết đơn vị tính (duoc-CR-868): thông tin chung, câu quy đổi của các đơn vị cùng nhóm, rồi lịch sử thao tác khi đã có thao tác.
 * Nhóm không quy đổi (đếm, đóng gói) không hiện khối này: chỉ còn tên suông, không cho biết thêm gì.
 */
export function UnitDetailRelated({ unit }: { unit: Unit }) {
  const category = unit.category ?? UNIT_CATEGORY_CODE.UNCATEGORIZED
  const { data } = useCrudList<Unit>('/api/units', { category, page_size: 100 })
  const { data: logs } = useAuditLogs('unit', unit.id)
  const siblings = sortSiblings((data?.items ?? []).filter((u) => u.id !== unit.id && (u.category ?? 0) === category))
  const convertible = siblings.some((u) => getUnitConversionText(u))
  const facts = [
    ['Nhóm', getUnitCategoryLook(category).label],
    ['Quy đổi', getUnitConversionText(unit) || 'Không quy đổi'],
    ['Số lượng', unit.must_be_whole ? 'Chỉ số nguyên' : 'Cho phép số lẻ'],
    ['Ngày tạo', formatDateTime(unit.created_at)],
    ['Cập nhật', formatDateTime(unit.updated_at)],
  ].filter(([, value]) => value)
  return (
    <div className="space-y-4">
      {/*  Màn hẹp không hiện: phần đầu khung bên trên đã nói nhóm và quy đổi. */}
      <Card className="gap-0 p-0 max-lg:hidden">
        <h2 className="px-5 pt-4 pb-2 text-sm font-semibold">Thông tin</h2>
        <dl className="divide-y border-t text-sm">
          {facts.map(([label, value]) => (
            <div key={label} className="flex justify-between gap-4 px-5 py-2.5">
              <dt className="shrink-0 text-muted-foreground">{label}</dt>
              <dd className="min-w-0 text-right font-medium break-words">{value}</dd>
            </div>
          ))}
        </dl>
      </Card>
      {convertible && (
        <Card className="gap-0 overflow-hidden p-0">
          <h2 className="px-3 pt-3 pb-2 text-sm font-semibold sm:px-5 sm:pt-4">
            Quy đổi cùng nhóm {getUnitCategoryLook(category).label.toLowerCase()}
          </h2>
          <ul className="divide-y border-t">
            {siblings.map((u) => (
              <li key={u.id}>
                <Link to={appRoutes.production.unitDetail(u.id)} className="flex min-h-11 items-center gap-3 px-3 py-2 text-sm hover:bg-muted/50 sm:px-5">
                  <span className="min-w-0 flex-1 font-medium break-words">{u.name}</span>
                  <span className="text-right text-muted-foreground tabular-nums">{getUnitConversionText(u)}</span>
                  <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      )}
      {(logs?.length ?? 0) > 0 && <AuditTimeline dense entity="unit" entityId={unit.id} />}
    </div>
  )
}
