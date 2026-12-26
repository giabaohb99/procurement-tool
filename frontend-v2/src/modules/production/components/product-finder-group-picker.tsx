import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Skeleton } from '@/shared/ui/skeleton'
import { useProductFinderGroups } from '../hooks/use-product-finder'
import type { ProductFinderGroup } from '../types/product-finder'

/** Số tên thuộc tính ghi trên thẻ, còn lại gom thành số đếm. */
const SHOWN_ATTRIBUTES = 3
const formatCount = (n: number) => n.toLocaleString('vi-VN')

function GroupCard({ group, onPick }: { group: ProductFinderGroup; onPick: (id: string) => void }) {
  const shown = group.attribute_names.slice(0, SHOWN_ATTRIBUTES).join(', ')
  const rest = group.attribute_names.length - SHOWN_ATTRIBUTES
  return (
    <button type="button" onClick={() => onPick(String(group.id))}
      className="flex min-w-0 flex-col gap-1 rounded-lg border bg-card p-3 text-left transition-colors hover:border-primary hover:bg-accent/40 focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
      <span className="text-sm font-semibold break-words text-foreground">{group.name}</span>
      <span className="text-sm text-foreground tabular-nums">{formatCount(group.product_count)} mã</span>
      {shown && <span className="text-xs text-muted-foreground">{rest > 0 ? `${shown} và ${rest} thuộc tính khác` : shown}</span>}
      {shown && group.product_count > 0 && (
        <span className="mt-auto pt-1 text-xs text-muted-foreground">
          {group.filled_count > 0 ? `Đã khai ${formatCount(group.filled_count)} mã` : 'Chưa khai mã nào'}
        </span>
      )}
    </button>
  )
}

function GroupSection({ title, groups, onPick }: { title: string; groups: ProductFinderGroup[]; onPick: (id: string) => void }) {
  if (groups.length === 0) return null
  return (
    <section aria-label={title} className="space-y-2">
      <h2 className="text-sm font-medium text-muted-foreground">{title}</h2>
      <div className="grid grid-cols-2 gap-2 md:grid-cols-3 lg:grid-cols-4 2xl:grid-cols-6">
        {groups.map((g) => <GroupCard key={g.id} group={g} onPick={onPick} />)}
      </div>
    </section>
  )
}

/**
 * Phần dưới ô gõ của màn *Tra theo thuộc tính* (duoc-CR-915): các phân loại dạng thẻ, cho người muốn lọc từng thuộc tính. Phân loại chưa có
 * mã nào nằm sau nút ở cuối.
 */
export function ProductFinderGroupPicker({ onPick }: { onPick: (id: string) => void }) {
  const { data = [], isLoading, isError, refetch } = useProductFinderGroups()
  const [showEmpty, setShowEmpty] = useState(false)

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải phân loại hàng" className="grid grid-cols-2 gap-2 md:grid-cols-3 lg:grid-cols-4">
        {Array.from({ length: 8 }, (_, i) => <Skeleton key={i} className="h-24" />)}
      </div>
    )
  }
  if (isError) {
    return (
      <div role="alert" className="flex flex-wrap items-center gap-2 text-sm text-destructive">
        Không tải được danh sách phân loại hàng.
        <Button type="button" variant="outline" size="sm" onClick={() => void refetch()}>Tải lại</Button>
      </div>
    )
  }

  const withProducts = data.filter((g) => g.product_count > 0)
  const empty = data.filter((g) => g.product_count === 0)

  return (
    <div className="space-y-4">
      {data.length === 0 && <p className="py-6 text-center text-sm text-muted-foreground">Chưa có phân loại hàng nào.</p>}
      <GroupSection title="Hoặc chọn phân loại để lọc từng thuộc tính" groups={withProducts.filter((g) => g.attribute_names.length > 0)} onPick={onPick} />
      <GroupSection title="Phân loại chưa có thuộc tính" groups={withProducts.filter((g) => g.attribute_names.length === 0)} onPick={onPick} />
      {showEmpty && <GroupSection title="Chưa có mã nào" groups={empty} onPick={onPick} />}
      {empty.length > 0 && (
        <Button type="button" variant="ghost" size="sm" aria-expanded={showEmpty} onClick={() => setShowEmpty((v) => !v)}>
          {showEmpty ? 'Ẩn phân loại chưa có mã' : `Xem ${empty.length} phân loại chưa có mã`}
        </Button>
      )}
    </div>
  )
}
