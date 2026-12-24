import { ArrowDown, ArrowUp, X } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { SearchSelect } from '@/shared/ui/search-select'
import { useAttributeMutations, useAttributes, useAttributeUsage, useGroupAttributes, useItemGroupRefs } from '../hooks/use-attributes'
import type { ItemGroup } from '../types/item-group'

/** Phân loại khác đang có ô, để chép sang; phân loại chưa có ô nào thì chép là xóa trắng nên không đưa vào danh sách. */
function CopySelect({ group, hasOwn }: { group: ItemGroup; hasOwn: boolean }) {
  const once = useSingleFlight()
  const { copyToGroup } = useAttributeMutations()
  const { data: usage = [] } = useAttributeUsage()
  const { data: groups = [] } = useItemGroupRefs()
  const withSet = new Set(usage.flatMap((u) => u.groups.map((g) => g.id)))
  const sources = groups.filter((g) => g.id !== group.id && withSet.has(g.id))

  const copy = (fromId: number) =>
    once(async () => {
      const from = sources.find((g) => g.id === fromId)
      if (!from) return
      const ok = !hasOwn || await confirm({
        title: 'Chép ô thuộc tính', message: `Các ô hiện có của "${group.name}" sẽ được thay bằng ô của "${from.name}". Giá trị đã nhập ở từng mã vẫn giữ.`,
        confirmLabel: 'Chép',
      })
      if (ok) await copyToGroup.mutateAsync({ groupId: group.id, fromGroupId: fromId }).catch(() => undefined)
    })

  return (
    <SearchSelect value="" onChange={(id) => id && void copy(Number(id))} ariaLabel="Chép từ phân loại khác" placeholder="Chép từ phân loại khác…"
      searchPlaceholder="Tìm phân loại…" disabled={copyToGroup.isPending} options={sources.map((g) => ({ value: String(g.id), label: g.name }))} />
  )
}

/**
 * *Ô thuộc tính* ở trang chi tiết phân loại hàng (duoc-CR-886): mã thuộc phân loại này có sẵn những ô nào, theo thứ tự hiện. Mỗi thao tác
 * ghi ngay, không chờ nút Lưu của biểu mẫu. Xem cần `product.read`, sửa cần `product.approve`.
 */
export function ItemGroupAttributeCard({ group }: { group: ItemGroup }) {
  const { can } = usePermission()
  const canManage = can('product', 'approve')
  const once = useSingleFlight()
  const { replaceOfGroup } = useAttributeMutations()
  const { data: rows, isLoading } = useGroupAttributes(group.id)
  const { data: all = [] } = useAttributes({ is_active: true }, canManage)
  const items = rows ?? []
  const ids = items.map((a) => a.attribute_id)
  const busy = replaceOfGroup.isPending || isLoading

  const requiredIds = items.filter((a) => a.is_required).map((a) => a.attribute_id)

  const save = (attributeIds: number[], required?: number[]) =>
    void once(async () => {
      await replaceOfGroup.mutateAsync({ groupId: group.id, attributeIds, requiredIds: required }).catch(() => undefined)
    })
  const move = (index: number, step: number) => {
    const next = [...ids]
    ;[next[index], next[index + step]] = [next[index + step], next[index]]
    save(next)
  }

  return (
    <Card className="gap-0 overflow-hidden p-0">
      <div className="px-3 pt-3 pb-3 sm:px-5 sm:pt-4">
        <h2 className="text-sm font-semibold">Ô thuộc tính</h2>
        <p className="text-xs text-muted-foreground">Mã thuộc phân loại này có sẵn các ô dưới đây. Tích Bắt buộc thì tạo mã mới phải nhập ô đó.</p>
      </div>
      {items.length > 0 ? (
        <ul className="divide-y border-t">
          {items.map((item, index) => (
            <li key={item.attribute_id} className="relative flex min-h-10 items-center gap-1 px-3 py-1 text-sm sm:px-5">
              <Link to={appRoutes.production.attributeDetail(item.attribute_id)} className="min-w-0 flex-1 break-words hover:text-primary hover:underline">
                {item.name}
                {!item.is_active && <span className="ml-2 text-xs text-muted-foreground">(đã ngưng)</span>}
              </Link>
              {canManage ? (
                <label className="flex shrink-0 cursor-pointer items-center gap-1.5 text-xs text-muted-foreground">
                  <Checkbox checked={item.is_required} disabled={busy} aria-label={`Bắt buộc nhập ${item.name}`}
                    onCheckedChange={(checked) => save(ids, checked ? [...requiredIds, item.attribute_id] : requiredIds.filter((id) => id !== item.attribute_id))} />
                  Bắt buộc
                </label>
              ) : (
                item.is_required && <span className="shrink-0 text-xs text-muted-foreground">Bắt buộc</span>
              )}
              {canManage && (
                <span className="-mr-2 flex shrink-0 text-muted-foreground">
                  <Button type="button" variant="ghost" size="icon-sm" aria-label={`Đưa ${item.name} lên`} disabled={busy || index === 0} onClick={() => move(index, -1)}><ArrowUp /></Button>
                  <Button type="button" variant="ghost" size="icon-sm" aria-label={`Đưa ${item.name} xuống`} disabled={busy || index === items.length - 1} onClick={() => move(index, 1)}><ArrowDown /></Button>
                  <Button type="button" variant="ghost" size="icon-sm" aria-label={`Bỏ ${item.name}`} title="Bỏ ô này, giá trị đã nhập vẫn giữ" disabled={busy}
                    onClick={() => save(ids.filter((id) => id !== item.attribute_id))}><X /></Button>
                </span>
              )}
            </li>
          ))}
        </ul>
      ) : (
        !isLoading && <p className="border-t px-3 py-3 text-sm text-muted-foreground sm:px-5">Chưa có ô nào.</p>
      )}
      {canManage && (
        <div className="space-y-2 border-t p-3 sm:px-5">
          <SearchSelect value="" onChange={(id) => id && save([...ids, Number(id)])} ariaLabel="Thêm ô thuộc tính" placeholder="Thêm ô thuộc tính…" searchPlaceholder="Tìm thuộc tính…"
            disabled={busy} options={all.filter((a) => !ids.includes(a.id)).map((a) => ({ value: String(a.id), label: a.name, hint: a.data_type_label }))} />
          <CopySelect group={group} hasOwn={items.length > 0} />
        </div>
      )}
    </Card>
  )
}
