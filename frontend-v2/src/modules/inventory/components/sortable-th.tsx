import { ArrowDown, ArrowUp, ArrowUpDown } from 'lucide-react'

import { cn } from '@/shared/utils/cn'
import type { TableSort } from '../utils/table-sort'

interface SortableThProps {
  label: string
  sortKey: string
  sort: TableSort
  align?: 'left' | 'right'
  /** Bấm lần đầu xếp giảm (cột ngày, cột số lượng). */
  descFirst?: boolean
}

/** Tiêu đề xếp được của `MiniTable`, cùng ba nhịp với bảng dữ liệu chung: một chiều, chiều kia, rồi về mặc định. */
export function SortableTh({ label, sortKey, sort, align = 'left', descFirst = false }: SortableThProps) {
  const active = sort.sortBy === sortKey ? sort.sortDir : null
  const first = descFirst ? 'desc' : 'asc'
  const next = () => {
    if (!active) return sort.handleSortChange(sortKey, first)
    if (active === first) return sort.handleSortChange(sortKey, descFirst ? 'asc' : 'desc')
    sort.handleSortChange('', 'asc')
  }
  const Icon = active === 'asc' ? ArrowUp : active === 'desc' ? ArrowDown : ArrowUpDown
  return (
    <th
      className={cn(align === 'right' && '!text-right')}
      aria-sort={active === 'asc' ? 'ascending' : active === 'desc' ? 'descending' : 'none'}
    >
      <button type="button" className="inline-flex items-center gap-1 whitespace-nowrap hover:text-primary" onClick={next}>
        {label}
        <Icon className={cn('size-3.5', active ? 'text-primary' : 'opacity-40')} aria-hidden />
      </button>
    </th>
  )
}
