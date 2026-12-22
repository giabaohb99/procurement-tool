import { cn } from '@/shared/utils/cn'
import type { RoleSummary } from '../types/warehouse-site'
import { formatUnitTotals } from '../utils/item-role'
import { ItemRoleBadge } from './item-role-badge'

/** Chữ của Phân loại trống trong dòng gom: mã thuộc Loại mã đó nhưng chưa gắn Phân loại. */
export const NO_ITEM_GROUP_LABEL = 'Chưa có phân loại hàng'

interface RoleSummaryStripProps {
  summary: readonly RoleSummary[]
  /** Loại mã đang lọc (chuỗi số), `null` là không lọc. */
  activeRole: string | null
  /** Phân loại đang lọc, `null` là không lọc. */
  activeGroup: string | null
  /**
   * Bấm một mục: `group` vắng là lọc cả Loại mã (bấm lại mục đang chọn thì bỏ lọc, cả hai trả `null`). Trang gọi một lần ghi
   * đường dẫn cho cả hai ô (`useSetUrlParams`), không gọi hai hàm đặt liên tiếp.
   */
  onPick: (role: string | null, group: string | null) => void
}

/**
 * Dòng gom đầu bảng tồn của kho vật lý (bao-CR-810 rút gọn kho con, bản phác 16/12 khung 1): mỗi Loại mã một mục, cộng phần
 * **dùng được** theo đơn vị (khác đơn vị thì tách, không cộng lẫn), kèm các Phân loại bên trong. Số do máy chủ cộng
 * (`role_summary`) trên các dòng đã lọc; giao diện chỉ bày và cho bấm để lọc.
 */
export function RoleSummaryStrip({ summary, activeRole, activeGroup, onPick }: RoleSummaryStripProps) {
  const items = summary.filter((role) => role.item_count > 0 || formatUnitTotals(role.totals))
  if (items.length === 0) return null
  return (
    <div className="rounded-md border bg-muted/30 px-3 py-2 text-sm">
      <div className="mb-1 text-xs text-muted-foreground">Đang có (dùng được), bấm để lọc:</div>
      <div className="flex flex-wrap gap-x-4 gap-y-1.5">
        {items.map((role) => {
          const roleKey = String(role.item_role)
          const roleActive = activeRole === roleKey && !activeGroup
          const groups = role.groups.filter((group) => formatUnitTotals(group.totals))
          //  Một Phân loại duy nhất trùng cả Loại mã thì không lặp lại trong ngoặc.
          const showGroups = groups.length > 1 || (groups.length === 1 && groups[0].item_group.trim() !== '')
          return (
            <span key={roleKey} className="inline-flex flex-wrap items-center gap-1">
              <button
                type="button"
                aria-pressed={roleActive}
                title={roleActive ? 'Bấm lại để bỏ lọc' : `Lọc mã ${role.item_role_label || ''}`.trim()}
                className={cn('inline-flex items-center gap-1 rounded-md px-1 hover:bg-accent', roleActive && 'bg-accent')}
                onClick={() => (roleActive ? onPick(null, null) : onPick(roleKey, null))}
              >
                <ItemRoleBadge role={role.item_role} label={role.item_role_label} />
                <b className="tabular-nums">{formatUnitTotals(role.totals) || '0'}</b>
              </button>
              {showGroups && (
                <span className="text-muted-foreground">
                  (
                  {groups.map((group, index) => {
                    const groupActive = activeRole === roleKey && activeGroup === group.item_group
                    const name = group.item_group.trim() || NO_ITEM_GROUP_LABEL
                    return (
                      <span key={group.item_group || index}>
                        {index > 0 && ', '}
                        <button
                          type="button"
                          aria-pressed={groupActive}
                          disabled={!group.item_group.trim()}
                          className={cn(
                            'rounded px-0.5 text-foreground/80 enabled:hover:underline disabled:cursor-default',
                            groupActive && 'bg-accent font-medium',
                          )}
                          onClick={() => (groupActive ? onPick(roleKey, null) : onPick(roleKey, group.item_group))}
                        >
                          {name} {formatUnitTotals(group.totals)}
                        </button>
                      </span>
                    )
                  })}
                  )
                </span>
              )}
            </span>
          )
        })}
      </div>
    </div>
  )
}
