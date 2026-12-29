import { ChevronRight } from 'lucide-react'
import { useId, useMemo, useState } from 'react'

import { BOM_LINE_ROLE, BOM_SUPPLIER_CODE, labelOf } from '@/shared/constants/statuses'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import type { MaterialNeedLine } from '../types/bom-waste'
import { supplierLabel } from '../utils/bom-explode-rows'
import { formatDecimal } from '../utils/decimal-format'
import { groupMaterialLines, readMainRole, type MaterialGroup } from '../utils/material-groups'

const CELL = 'px-2.5 py-1.5'
const lineName = (line: MaterialNeedLine) => line.component_name || line.component_text || line.component_code || 'Chưa có mã'

const isSuppliedByOthers = (line: MaterialNeedLine) => line.effective_supplied_by === BOM_SUPPLIER_CODE.CLIENT || line.effective_supplied_by === BOM_SUPPLIER_CODE.PROCESSOR

/** Lượng phải cấp kèm đơn vị; nhóm nhiều vật tư khác đơn vị nên chỉ đếm số vật tư. */
const describeQty = (lines: MaterialNeedLine[]) => (lines.length === 1 ? `${formatDecimal(lines[0].qty)} ${lines[0].unit_name}` : `${lines.length} vật tư`)

interface MaterialNeedGroupsProps {
  lines: MaterialNeedLine[]
  showInner: boolean
  onShowInnerChange: (show: boolean) => void
}

/** Vật tư bên trong một loại hàng: tên, ai lo nếu không phải bên mình, lượng phải cấp kèm phần hao. */
function GroupDetail({ lines }: { lines: MaterialNeedLine[] }) {
  return (
    <ul className="divide-y">
      {lines.map((line, index) => {
        const waste = Number(line.waste_qty)
        const otherRoles = line.line_roles.filter((role) => role !== readMainRole(line))
        return (
          <li key={index} className="flex items-start justify-between gap-3 py-1.5 pr-2.5 pl-8">
            <span className="min-w-0 [overflow-wrap:anywhere]" title={line.component_code || undefined}>
              {lineName(line)}
              {isSuppliedByOthers(line) && <span className="text-xs text-muted-foreground"> · {supplierLabel(line.effective_supplied_by)} lo</span>}
              {otherRoles.length > 0 && <span className="text-xs text-muted-foreground"> · gộp cả {otherRoles.map((role) => labelOf(BOM_LINE_ROLE, String(role))).join(', ')}</span>}
            </span>
            <span className="shrink-0 text-right tabular-nums">
              {formatDecimal(line.qty)} {line.unit_name}
              {waste > 0 && <span className="block text-xs text-muted-foreground">hao {formatDecimal(waste)}</span>}
            </span>
          </li>
        )
      })}
    </ul>
  )
}

/** Một loại hàng một dòng; bấm dòng để xổ vật tư bên trong. */
function GroupRows({ group }: { group: MaterialGroup }) {
  const detailId = useId()
  const [isOpen, setIsOpen] = useState(false)
  return (
    <>
      <TableRow className="cursor-pointer" onClick={() => setIsOpen((open) => !open)}>
        <TableCell className={cn(CELL, 'whitespace-normal')}>
          {/* Không gắn onClick riêng: bấm hay Enter ở nút đều nổi lên dòng, gắn thêm là mở rồi đóng ngay. */}
          <button type="button" aria-expanded={isOpen} aria-controls={detailId} className="flex w-full items-start gap-1.5 text-left">
            <ChevronRight className={cn('mt-0.5 size-4 shrink-0 text-muted-foreground transition-transform', isOpen && 'rotate-90')} aria-hidden />
            <span className="min-w-0">
              <span className="font-medium [overflow-wrap:anywhere]">{group.label}</span>
            </span>
          </button>
        </TableCell>
        <TableCell className={cn(CELL, 'text-right tabular-nums', group.lines.length > 1 && 'text-muted-foreground')}>{describeQty(group.lines)}</TableCell>
      </TableRow>
      {isOpen && (
        <TableRow id={detailId} className="bg-muted/30 hover:bg-muted/30">
          <TableCell colSpan={2} className="p-0 whitespace-normal"><GroupDetail lines={group.lines} /></TableCell>
        </TableRow>
      )}
    </>
  )
}

/**
 * Bảng vật tư: mỗi loại hàng một dòng, bấm vào mới hiện từng vật tư. Lượng phải cấp đã cộng *Hao hụt %* của dòng định mức và số làm thêm
 * từ các khoản hao hụt (duoc-CR-924).
 * Không dùng `LinesTable` vì cần dòng xổ và bỏ thanh công cụ cột.
 */
export function MaterialNeedGroups({ lines, showInner, onShowInnerChange }: MaterialNeedGroupsProps) {
  const id = useId()
  const groups = useMemo(() => groupMaterialLines(lines, showInner), [lines, showInner])
  return (
    <section className="space-y-2.5 rounded-lg border bg-card p-3 sm:p-4" aria-label="Vật tư">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold">Vật tư</h2>
        {lines.some((l) => l.level > 1) && (
          <span className="flex items-center gap-2 text-sm">
            <Checkbox id={`${id}-inner`} checked={showInner} onCheckedChange={(checked) => onShowInnerChange(checked === true)} />
            <Label htmlFor={`${id}-inner`} className="font-normal">Mở nguyên liệu trong ruột</Label>
          </span>
        )}
      </div>
      <Table className="table-fixed" containerClassName="rounded-md border">
        <TableHeader>
          <TableRow className="bg-row-head hover:bg-row-head">
            <TableHead className="h-8 px-2.5">Loại hàng</TableHead>
            <TableHead className="h-8 w-32 px-2.5 text-right sm:w-40">Phải cấp</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>{groups.map((group) => <GroupRows key={group.key} group={group} />)}</TableBody>
      </Table>
    </section>
  )
}
