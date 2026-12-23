import { TriangleAlert } from 'lucide-react'
import { Link } from 'react-router-dom'

import { BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import type { BomLine } from '../types/bom'
import { getBomRoleStyle } from '../utils/bom-display'
import { componentHref } from '../utils/bom-links'

/** Các mảnh nhỏ của một dòng thành phần, dùng chung bảng dòng ruột (màn rộng) và thẻ dòng ruột (màn hẹp, duoc-CR-834). */

export function RoleBadge({ line, warned }: { line: BomLine; warned: boolean }) {
  const { icon: Icon, className } = getBomRoleStyle(line.line_role)
  return (
    <span className="inline-flex items-center gap-1.5">
      <span className={cn('inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 text-xs font-medium', className)}>
        <Icon className="size-3.5 shrink-0" aria-hidden />
        {line.line_role_label}
      </span>
      {warned && <TriangleAlert className="size-3.5 shrink-0 text-warning" aria-label={`Dòng ${line.line_no} có cảnh báo`} />}
    </span>
  )
}

export function ComponentCode({ line }: { line: BomLine }) {
  if (!line.component_code) {
    return (
      <span className="italic text-muted-foreground">
        {line.component_text || 'chưa có mã'}
        {line.component_text ? ' (chưa có mã)' : ''}
      </span>
    )
  }
  const href = componentHref(line)
  if (!href) return <span className="font-medium">{line.component_code}</span>
  return (
    <Link to={href} className="font-medium text-primary hover:underline" title={line.component_bom_id ? 'Mở bản định mức đang ghim' : 'Mở trang của mã này'} onClick={(e) => e.stopPropagation()}>
      {line.component_code}
    </Link>
  )
}

/** Bên lo: bên mình là mặc định nên chữ nhạt; khách / nơi gia công lo thì đậm lên để không bỏ sót. */
export function Supplier({ line }: { line: BomLine }) {
  const own = line.supplied_by === BOM_SUPPLIER_CODE.OWN || line.supplied_by === BOM_SUPPLIER_CODE.UNSET
  return <span className={own ? 'text-muted-foreground' : 'font-medium'}>{line.supplied_by_label}</span>
}
