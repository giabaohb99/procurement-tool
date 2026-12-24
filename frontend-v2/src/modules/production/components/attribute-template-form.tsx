import { ArrowLeft, Copy, Save } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DeleteConfirmButton } from '@/shared/ui/delete-confirm-button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import type { AttributeTemplate } from '../api/attribute-template-api'
import { useAttributeTemplateMutations, useAttributeTemplates } from '../hooks/use-attribute-templates'
import { useItemGroupRefs } from '../hooks/use-attributes'
import { useProductAttributeFields } from '../hooks/use-product-attribute-fields'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import type { Attribute } from '../types/attribute'
import { MAX_TEMPLATE_NAME, toTemplateDrafts, toTemplateItems, toTemplateNameKey } from '../utils/attribute-template'
import { filterItemGroupOptions, getItemRoleOfGroup, ITEM_GROUP_LABEL } from '../utils/item-group-options'
import { AttributeTemplateValueGrid } from './attribute-template-value-grid'

const LIST = appRoutes.production.attributeTemplates

/** Mẫu đang mở; `id` trống là mẫu mới (thêm hoặc nhân bản). */
export type TemplateDraft = Pick<AttributeTemplate, 'name' | 'item_role' | 'item_group' | 'items'> & { id?: number }

interface AttributeTemplateFormProps {
  template: TemplateDraft
  attributes: Attribute[]
}

/** Biểu mẫu thêm, sửa, xóa một mẫu (duoc-CR-894). Sửa hay xóa mẫu không động tới mã đã tạo. Lưu xong về danh sách mẫu. */
export function AttributeTemplateForm({ template, attributes }: AttributeTemplateFormProps) {
  const once = useSingleFlight()
  const navigate = useNavigate()
  const { data: templates = [] } = useAttributeTemplates()
  const { data: groups = [] } = useItemGroupRefs()
  const { save, remove } = useAttributeTemplateMutations()
  const [initial] = useState(() => toTemplateDrafts(template, attributes))
  const [name, setName] = useState(template.name)
  const [groupName, setGroupName] = useState(template.item_group)
  const [drafts, setDrafts] = useState(initial)
  const [isDone, setDone] = useState(false)
  const { fields, others, isLoading } = useProductAttributeFields(0, groupName, drafts, true)

  const items = toTemplateItems(fields, drafts)
  const isTaken = !isDone && templates.some((t) => t.id !== template.id && toTemplateNameKey(t.name) === toTemplateNameKey(name))
  const isBusy = save.isPending || remove.isPending || isDone
  const isDirty = name !== template.name || groupName !== template.item_group || drafts !== initial
  //  Ô nào chưa nạp xong thì chưa cho lưu, kẻo lưu thiếu.
  const isReady = !isLoading && items.length === Object.keys(drafts).length
  const canSave = name.trim() !== '' && !isTaken && items.length > 0 && isReady && !isBusy && (isDirty || template.id === undefined)
  const groupOptions = filterItemGroupOptions(groups.map((g) => ({ value: g.name, label: g.name })), '')

  useUnsavedGuard(isDirty && !isDone)
  //  Rời trang ở lượt vẽ SAU khi đã lưu, lúc chốt chặn *chưa lưu* đã mở.
  useEffect(() => {
    if (isDone) navigate(LIST, { replace: true })
  }, [isDone, navigate])

  const submit = () =>
    once(async () => {
      if (!canSave) return
      const itemRole = groupName === template.item_group ? template.item_role : getItemRoleOfGroup(groupName)
      try {
        await save.mutateAsync({ id: template.id, input: { name: name.trim(), item_role: itemRole, item_group: groupName, items } })
        toast.success(`Đã lưu mẫu ${name.trim()}`)
        setDone(true)
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung; giữ nguyên trang để sửa.
      }
    })
  const removeTemplate = (id: number) =>
    once(async () => {
      try {
        await remove.mutateAsync(id)
        toast.success(`Đã xóa mẫu ${template.name}`)
        setDone(true)
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung.
      }
    })

  return (
    <>
      <div className="sticky top-0 z-20 -mx-4 -mt-4 mb-4 flex flex-wrap items-center justify-between gap-3 border-b bg-canvas px-4 py-3 max-md:mb-3 max-md:py-2 lg:-mx-6 lg:-mt-6 lg:px-6">
        <Button variant="ghost" size="sm" className="-ml-2 min-w-0" asChild>
          <Link to={LIST}><ArrowLeft /><span>Danh sách<span className="max-sm:sr-only"> mẫu</span></span></Link>
        </Button>
        <div className="flex shrink-0 items-center gap-2 max-md:[&_a]:h-8 max-md:[&_a]:px-2.5 max-md:[&_button]:h-8 max-md:[&_button]:px-2.5">
          {template.id !== undefined && (
            <Button variant="outline" asChild><Link to={`${appRoutes.production.attributeTemplateNew}?from=${template.id}`}><Copy />Nhân bản</Link></Button>
          )}
          <Button type="button" disabled={!canSave} onClick={() => void submit()}><Save />{save.isPending ? 'Đang lưu…' : 'Lưu mẫu'}</Button>
          {template.id !== undefined && <DeleteConfirmButton recordName={template.name} pending={remove.isPending} onConfirm={() => removeTemplate(Number(template.id))} />}
        </div>
      </div>
      <div className="space-y-4">
        <Card className="gap-5 p-5 max-md:p-3">
          <div>
            <h1 className="text-lg font-semibold">{template.id === undefined ? 'Thêm mẫu' : 'Sửa mẫu'}</h1>
            <p className="text-sm text-muted-foreground">Chọn mẫu này khi thêm sản phẩm là điền sẵn các ô bên dưới. Ô hay thay đổi thì để trống.</p>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="template-name">Tên mẫu</Label>
              <Input id="template-name" autoFocus={template.id === undefined} maxLength={MAX_TEMPLATE_NAME} value={name} placeholder="Ví dụ Chai HDPE tròn 500ml" autoComplete="off" onChange={(e) => setName(e.target.value)} />
              {isTaken && <p role="alert" className="text-xs text-destructive">Đã có mẫu tên này, hãy đặt tên khác.</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="template-group">{ITEM_GROUP_LABEL}</Label>
              <SearchSelect id="template-group" value={groupName} onChange={setGroupName} options={groupOptions.map((o) => ({ value: String(o.value), label: o.label }))} clearable
                placeholder="Chọn phân loại để hiện các ô" searchPlaceholder="Tìm phân loại hàng…" emptyMessage="Không có phân loại này." />
            </div>
          </div>
          <section aria-label="Điền sẵn" className="space-y-3 border-t pt-4">
            <h2 className="text-sm font-semibold">Điền sẵn</h2>
            <AttributeTemplateValueGrid groupName={groupName} fields={fields} others={others} drafts={drafts} onChange={setDrafts} />
          </section>
        </Card>
        {template.id !== undefined && <AuditTimeline entity="attribute_template" entityId={template.id} />}
      </div>
    </>
  )
}
