import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { useAssignAttributeGroups } from '../hooks/use-assign-attribute-groups'
import { useAttributeMutations, useAttributeUnits, useItemGroupRefs } from '../hooks/use-attributes'
import { CREATABLE_ATTRIBUTE_TYPES } from '../utils/attribute-display'
import { addOptionTags } from '../utils/option-tags'
import { getUnitCategoryLook } from '../utils/unit-category-look'
import { AttributeChoicePills } from './attribute-choice-pills'
import { AttributeInputPreview } from './attribute-input-preview'
import { AttributeOptionTagsInput } from './attribute-option-tags-input'
import { AttributeSectionSelect } from './attribute-section-select'

/** Hộp *Thêm thuộc tính* (duoc-CR-886): khai một lần đủ tên, kiểu, các giá trị và phân loại dùng nó, rồi mở trang của thuộc tính. */
export function AttributeCreateDialog({ onClose }: { onClose: () => void }) {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { create, addOption } = useAttributeMutations()
  const { can } = usePermission()
  const canPickGroups = can('item_group', 'read')
  const { data: groups = [] } = useItemGroupRefs(canPickGroups)
  const assign = useAssignAttributeGroups()
  const [saving, setSaving] = useState(false)
  const [tags, setTags] = useState<string[]>([])
  const [tagText, setTagText] = useState('')
  const [groupIds, setGroupIds] = useState<number[]>([])
  const [name, setName] = useState('')
  const [dataType, setDataType] = useState<number>(ATTRIBUTE_DATA_TYPE_CODE.CHOICE)
  const [unitId, setUnitId] = useState('')
  const [sectionId, setSectionId] = useState<number | null>(null)
  const isChoice = dataType === ATTRIBUTE_DATA_TYPE_CODE.CHOICE
  const shownTags = isChoice ? addOptionTags(tags, tagText) : []
  const isNumber = dataType === ATTRIBUTE_DATA_TYPE_CODE.NUMBER
  const { data: units = [] } = useAttributeUnits(isNumber)
  //  Máy chủ lưu số theo đơn vị GỐC của nhóm đo lường; lúc nhập vẫn chọn được đơn vị khác cùng nhóm.
  const baseUnits = units.filter((u) => u.is_base && u.is_active && u.factor_to_base != null)

  const submit = () =>
    once(async () => {
      if (!name.trim()) return
      setSaving(true)
      let id: number
      try {
        id = (await create.mutateAsync({ name: name.trim(), data_type: dataType, unit_id: isNumber && unitId ? Number(unitId) : null, section_id: sectionId })).id
      } catch {
        //  Câu lỗi của máy chủ (trùng tên...) đã hiện ở thông báo chung; giữ hộp mở để sửa.
        setSaving(false)
        return
      }
      try {
        for (const label of shownTags) await addOption.mutateAsync({ id, label })
        await assign(id, groupIds.map((groupId) => ({ groupId, assigned: true })))
      } catch {
        toast.warning('Đã tạo thuộc tính nhưng chưa lưu đủ lựa chọn hoặc phân loại, hãy bổ sung ở trang này.')
      }
      navigate(appRoutes.production.attributeDetail(id))
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !saving && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Thêm thuộc tính</DialogTitle>
          <DialogDescription>Ví dụ thuộc tính Màu sắc có các giá trị Đỏ, Xanh, Trắng.</DialogDescription>
        </DialogHeader>
        <form
          id="attribute-create-form"
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault()
            void submit()
          }}
        >
          <div className="space-y-1.5">
            <Label htmlFor="attribute-name">Tên thuộc tính<RequiredMark /></Label>
            <Input id="attribute-name" autoFocus maxLength={100} value={name} onChange={(e) => setName(e.target.value)} placeholder="Ví dụ: Kiểu nắp" />
          </div>
          <div className="space-y-1.5">
            <p className="text-sm font-medium">Cách nhập</p>
            <AttributeChoicePills id="attribute-type" label="Cách nhập" value={String(dataType)} onChange={(v) => v !== null && setDataType(Number(v))}
              options={CREATABLE_ATTRIBUTE_TYPES.map((type) => ({ value: String(type.value), label: type.label }))} />
            <p className="text-xs text-muted-foreground">{CREATABLE_ATTRIBUTE_TYPES.find((type) => type.value === dataType)?.hint}</p>
          </div>
          {isNumber && (
            <div className="space-y-1.5">
              <Label htmlFor="attribute-unit">Đơn vị</Label>
              <SearchSelect id="attribute-unit" clearable value={unitId} onChange={setUnitId} placeholder="Không có đơn vị (số đếm)" searchPlaceholder="Tìm đơn vị…"
                options={baseUnits.map((u) => ({ value: String(u.id), label: u.name, hint: getUnitCategoryLook(u.category ?? 0).label }))} />
              <p className="text-xs text-muted-foreground">Khi nhập vẫn chọn được đơn vị khác cùng nhóm, ví dụ gõ 0,5 lít thì máy tự hiểu là 500 ml.</p>
            </div>
          )}
          {isChoice && (
            <div className="space-y-1.5">
              <Label htmlFor="attribute-options">Các giá trị</Label>
              <AttributeOptionTagsInput id="attribute-options" tags={tags} onTagsChange={setTags} text={tagText} onTextChange={setTagText} />
            </div>
          )}
          <div className="space-y-1.5">
            <Label htmlFor="attribute-section">Nhóm</Label>
            <AttributeSectionSelect id="attribute-section" value={sectionId} onChange={setSectionId} />
          </div>
          {canPickGroups && (
            <div className="space-y-1.5">
              <p className="text-sm font-medium">Áp dụng cho phân loại</p>
              <MultiPicker clearInTrigger value={groupIds} onChange={setGroupIds} disabled={saving} options={groups.map((g) => ({ id: g.id, label: g.name }))}
                placeholder="Chọn phân loại, ví dụ Chai Pet" searchPlaceholder="Tìm phân loại…" />
              <p className="text-xs text-muted-foreground">Sản phẩm thuộc các phân loại này sẽ có sẵn ô để nhập.</p>
            </div>
          )}
          {name.trim() && <AttributeInputPreview name={name.trim()} dataType={dataType} tags={shownTags} unitId={isNumber && unitId ? Number(unitId) : null} units={units} />}
        </form>
        <DialogFooter>
          <Button type="button" variant="outline" disabled={saving} onClick={onClose}>Hủy</Button>
          <Button type="submit" form="attribute-create-form" disabled={!name.trim() || saving}>{saving ? 'Đang lưu…' : 'Thêm'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
