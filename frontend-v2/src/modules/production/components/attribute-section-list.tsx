import { ArrowDown, ArrowUp, Pencil, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { useAttributeSectionMutations, useAttributeSections } from '../hooks/use-attribute-sections'
import type { Attribute, AttributeSection } from '../types/attribute'
import { moveId, REST_SECTION_NAME } from '../utils/attribute-section'
import { AttributeSectionDialog } from './attribute-section-dialog'

/** Tên các thuộc tính của một nhóm, bấm một tên là mở trang của thuộc tính đó. */
function AttributeLinks({ attributes }: { attributes: Attribute[] }) {
  if (attributes.length === 0) return <p className="text-sm text-muted-foreground">Chưa có thuộc tính nào, nhóm này chưa hiện ở trang sản phẩm.</p>
  return (
    <ul className="flex flex-wrap gap-1.5">
      {attributes.map((a) => (
        <li key={a.id}>
          <Badge variant="outline" asChild className="bg-card px-2.5 py-1 text-sm font-normal hover:border-primary/40">
            <Link to={appRoutes.production.attributeDetail(a.id)}>{a.name}</Link>
          </Badge>
        </li>
      ))}
    </ul>
  )
}

/** Cách xem *Nhóm* của màn Thuộc tính sản phẩm (duoc-CR-895): nhóm đứng trên thì thẻ hiện trước ở trang sản phẩm. Sửa cần `product.approve`. */
export function AttributeSectionList({ attributes }: { attributes: Attribute[] | undefined }) {
  const canManage = usePermission().can('product', 'approve')
  const list = useAttributeSections()
  const { reorder, remove } = useAttributeSectionMutations()
  const once = useSingleFlight()
  const [editing, setEditing] = useState<AttributeSection | null>(null)

  if (list.isError) return <ErrorState title="Chưa tải được nhóm" description="Hãy tải lại trang." />
  if (!list.data || !attributes) return <Skeleton className="h-60 w-full" />

  const sections = list.data
  const rest = attributes.filter((a) => !a.section)
  const move = (id: number, step: -1 | 1) => once(() => reorder.mutateAsync(moveId(sections.map((s) => s.id), id, step)).then(() => undefined, () => undefined))
  const removeSection = (section: AttributeSection) =>
    once(async () => {
      const ok = await confirm({
        title: `Xóa nhóm "${section.name}"?`,
        message: `Các thuộc tính trong nhóm chuyển về ${REST_SECTION_NAME}. Giá trị đã nhập ở các mã giữ nguyên.`,
        confirmLabel: 'Xóa',
      })
      if (ok) await remove.mutateAsync(section.id).catch(() => undefined)
    })

  return (
    <>
      {/*  Máy bàn đã có câu này ở đầu trang. */}
      <p className="text-sm text-muted-foreground md:hidden">Mỗi nhóm là một thẻ ô nhập ở trang sản phẩm. Nhóm đứng trên hiện trước.</p>
      <ul className="divide-y rounded-lg border" aria-label="Nhóm thuộc tính">
        {sections.map((section, index) => (
          <li key={section.id} aria-label={section.name} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 p-3 md:grid-cols-[10rem_minmax(0,1fr)_auto]">
            <p className="font-medium break-words">{section.name}</p>
            <div className="max-md:order-last max-md:col-span-2"><AttributeLinks attributes={attributes.filter((a) => a.section?.id === section.id)} /></div>
            {canManage && (
              <div className="flex items-center justify-end">
                <Button type="button" variant="ghost" size="icon" aria-label={`Đưa ${section.name} lên`} disabled={index === 0 || reorder.isPending} onClick={() => void move(section.id, -1)}><ArrowUp /></Button>
                <Button type="button" variant="ghost" size="icon" aria-label={`Đưa ${section.name} xuống`} disabled={index === sections.length - 1 || reorder.isPending} onClick={() => void move(section.id, 1)}><ArrowDown /></Button>
                <Button type="button" variant="ghost" size="icon" aria-label={`Sửa ${section.name}`} onClick={() => setEditing(section)}><Pencil /></Button>
                <Button type="button" variant="ghost" size="icon" className="text-destructive hover:text-destructive" aria-label={`Xóa ${section.name}`} disabled={remove.isPending} onClick={() => void removeSection(section)}><Trash2 /></Button>
              </div>
            )}
          </li>
        ))}
        {rest.length > 0 && (
          <li aria-label={REST_SECTION_NAME} className="grid gap-x-4 gap-y-2 bg-muted/30 p-3 md:grid-cols-[10rem_minmax(0,1fr)] md:items-center">
            <div>
              <p className="font-medium">{REST_SECTION_NAME}</p>
              <p className="text-xs text-muted-foreground">Chưa xếp nhóm, hiện sau cùng</p>
            </div>
            <AttributeLinks attributes={rest} />
          </li>
        )}
        {sections.length === 0 && rest.length === 0 && <li className="p-6 text-center text-sm text-muted-foreground">Chưa có nhóm nào.</li>}
      </ul>
      {editing && <AttributeSectionDialog section={editing} attributes={attributes} onClose={() => setEditing(null)} />}
    </>
  )
}
