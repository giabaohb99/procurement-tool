import { useMemo } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'
import { useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import type { CrudRecord } from '@/shared/crud'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { cn } from '@/shared/utils/cn'
import { useAttributeMutations, useAttributes, useAttributeUnits, useAttributeUsage } from '../hooks/use-attributes'
import { useAttributeStart } from '../hooks/use-attribute-start'
import { useHiddenAttributeFields } from '../hooks/use-hidden-attribute-fields'
import { useProductAttributeFields, type ProductAttributeField } from '../hooks/use-product-attribute-fields'
import { useTemplateFill } from '../hooks/use-template-fill'
import type { Attribute, ProductAttributeValue } from '../types/attribute'
import { getAttributeValueText } from '../utils/attribute-display'
import { isEmptyDraft, toAttributeDraft, type AttributeDraft, type AttributeDraftMap } from '../utils/product-attribute-draft'
import { AttributeAddChips } from './attribute-add-chips'
import { AttributeFieldCards, AttributeFieldLine } from './attribute-form-row'
import { AttributeFillProgress } from './attribute-fill-progress'
import { GroupStartCards } from './attribute-start-cards'
import { AttributeTemplateBar } from './attribute-template-bar'
import { AttributeTemplatePicker } from './attribute-template-picker'
import { ProductAttributeInput } from './product-attribute-input'
import { ProductNewCodeReminder } from './product-new-code-reminder'
import { ProductSimilarWarning } from './product-similar-warning'

/** Hộp *Tìm thuộc tính khác* trả con trỏ về nút mở của nó khi đóng, nên chờ nó đóng xong mới đưa con trỏ vào ô mới. */
const FOCUS_DELAY_MS = 200

/** *Dòng sản phẩm* chỉ để xếp nhóm, đổi nó không thành hàng khác. */
const PRODUCT_LINE_CODE = 'dong_san_pham'

interface ProductAttributeFieldsProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/**
 * Khối *Thuộc tính* trong biểu mẫu Sản phẩm (duoc-CR-886), dùng chung cho trang Thêm và trang mã. Biểu mẫu chỉ giữ phần VỪA ĐỔI, nút Lưu
 * chung gửi đi (`saveProductAttributes`). Ghi cần `product.write`: người chỉ có quyền tạo mã thì không thấy khối này lúc tạo.
 */
export function ProductAttributeFields({ control, name, disabled }: ProductAttributeFieldsProps) {
  const productId = Number(useParams().id) || 0
  const { can } = usePermission()
  const canEdit = !disabled && can('product', 'write')
  const once = useSingleFlight()
  const { addOption } = useAttributeMutations()
  const groupName = String(useWatch({ control, name: 'item_group' }) ?? '')
  const brandId = Number(useWatch({ control, name: 'brand_id' })) || null
  const hhCode = String(useWatch({ control, name: 'hh_code' }) ?? '')
  const drafts = (useWatch({ control, name }) ?? {}) as AttributeDraftMap
  const loaded = useProductAttributeFields(productId, groupName, drafts, canEdit)
  const { hasSavedValue, isError } = loaded
  const { data: usage, isLoading: isUsageLoading } = useAttributeUsage(canEdit)
  const isLoading = loaded.isLoading || (canEdit && isUsageLoading)
  const isBare = canEdit && !isLoading && !isError && !hasSavedValue && !loaded.hasGroupSet
  const { fields, startGroups, skipGroups, ...start } = useAttributeStart({ control, isBare, fields: loaded.fields, others: loaded.others, usage: usage ?? [] })
  const { field: group } = useController({ control, name: 'item_group' })
  const hasValue = (f: ProductAttributeField, values: AttributeDraftMap) => {
    const draft = values[f.attribute.id]
    return draft ? !isEmptyDraft(draft) : f.value !== null
  }
  const { shown, hidden, others, hide, unhide } = useHiddenAttributeFields({ fields, others: start.others, scope: groupName, hasValue: (f) => hasValue(f, drafts) })
  const findMissing = (values: AttributeDraftMap) => fields.filter((f) => f.required && f.attribute.is_active && !hasValue(f, values)).map((f) => f.attribute.name)
  //  Chỉ chặn lúc TẠO: mã cũ còn thiếu ô vẫn phải lưu được những chỗ khác.
  const { field, fieldState } = useController({
    control, name,
    rules: { validate: (value) => productId > 0 || !canEdit || findMissing((value ?? {}) as AttributeDraftMap).length === 0 || 'Còn thiếu ô bắt buộc' },
  })
  const { data: allAttributes = [] } = useAttributes({ is_active: true }, canEdit)
  const { fill, pickedName } = useTemplateFill(control, allAttributes, drafts, field.onChange, productId > 0)
  //  Mã đã khai thuộc tính thì không cho chọn mẫu nữa: điền đè là đổi hàng của mã đang chạy.
  const canPickTemplate = canEdit && !hasSavedValue
  //  Xóa bớt hay xóa hết ô của mẫu thì vẫn là đang theo mẫu đó, chỉ có đổi mẫu hoặc hoàn tác.
  const templateName = canPickTemplate ? pickedName : ''
  //  Đã có dãy ô thì nói nó từ đâu ra và cho đổi; ô chọn mẫu lớn chỉ dành cho lúc chưa có ô nào.
  const source = templateName ? { label: 'Theo mẫu', name: templateName } : loaded.hasGroupSet ? { label: 'Theo phân loại', name: groupName } : { label: 'Các ô hay dùng', name: '' }
  const missing = canEdit ? findMissing(drafts) : []
  const { data: units = [] } = useAttributeUnits(canEdit && fields.some((f) => f.attribute.unit_id !== null))

  const topOptions = useMemo(() => new Map((usage ?? []).map((u) => [u.attribute_id, u.top_options])), [usage])

  if (!canEdit && fields.every((f) => f.value === null)) {
    return (
      <p className="text-sm text-muted-foreground">
        {isError ? 'Chưa tải được thuộc tính, hãy tải lại trang.' : isLoading ? 'Đang tải…' : productId > 0 ? 'Mã này chưa khai thuộc tính nào.' : 'Tạo mã xong, người có quyền sửa sản phẩm sẽ khai phần này.'}
      </p>
    )
  }

  const clearedNames = hidden.filter((f) => f.value !== null).map((f) => f.attribute.name)
  const changedNames = fields
    .filter((f) => {
      const draft = drafts[f.attribute.id]
      return f.value !== null && f.attribute.code !== PRODUCT_LINE_CODE && draft !== undefined && !isEmptyDraft(draft)
    })
    .map((f) => f.attribute.name)

  const setDraft = (attribute: Attribute, value: ProductAttributeValue | null, draft: AttributeDraft | null) => {
    unhide(attribute.id)
    const next = { ...drafts }
    const original = JSON.stringify(toAttributeDraft(attribute, value))
    //  Trả về đúng giá trị đang lưu thì coi như chưa đổi, để không báo còn thay đổi chưa lưu.
    if (draft === null || (value !== null && JSON.stringify(draft) === original)) delete next[attribute.id]
    else next[attribute.id] = draft
    field.onChange(next)
  }
  const removeField = ({ attribute, value }: ProductAttributeField) => {
    //  Ô đang có giá trị đã lưu thì để trống, bấm Lưu mới xóa thật.
    setDraft(attribute, value, value === null ? null : toAttributeDraft(attribute, null))
    hide(attribute.id)
  }
  const addField = (attribute: Attribute) => {
    const back = hidden.find((f) => f.attribute.id === attribute.id)
    //  Lấy lại ô vừa bỏ thì về đúng như trước khi bỏ, kể cả giá trị đang lưu.
    setDraft(attribute, back?.value ?? null, back ? null : toAttributeDraft(attribute, null))
    //  Ô mới chỉ có trên màn ở lượt vẽ sau; đưa con trỏ vào luôn để gõ tiếp.
    setTimeout(() => {
      const target = document.getElementById(`attribute-${attribute.id}`)
      ;(target?.querySelector('button') ?? target)?.focus()
    }, FOCUS_DELAY_MS)
  }
  const createOption = async (attribute: Attribute, value: ProductAttributeValue | null, label: string) => {
    let isAdded = false
    await once(async () => {
      try {
        const option = await addOption.mutateAsync({ id: attribute.id, label })
        setDraft(attribute, value, { optionId: option.id })
        isAdded = true
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung.
      }
    })
    return isAdded
  }

  return (
    <section aria-label="Thuộc tính" tabIndex={-1} ref={(element) => field.ref(element)} className="@container space-y-4 outline-none">
      {canEdit && (
        <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 empty:hidden">
          {canPickTemplate && !isLoading && !templateName && fields.length === 0 && <AttributeTemplatePicker isCompact={false} control={control} onPick={fill} />}
          {canPickTemplate && (templateName || fields.length > 0) && (
            <p className="min-w-0 text-sm break-words text-muted-foreground">{source.label} {source.name && <span className="font-medium text-foreground">{source.name}</span>}</p>
          )}
          <div className="ml-auto flex flex-wrap items-center gap-x-3 gap-y-1 max-md:ml-0">
            {!isBare && shown.length > 0 && <AttributeFillProgress filled={shown.filter((f) => hasValue(f, drafts)).length} total={shown.length} />}
            {canPickTemplate && (templateName || fields.length > 0) && <AttributeTemplatePicker isCompact control={control} onPick={fill} />}
            {!isLoading && <AttributeTemplateBar control={control} fields={fields} drafts={drafts} />}
          </div>
        </div>
      )}
        {shown.length > 0 ? (
          <AttributeFieldCards fields={shown} isFilled={(f) => hasValue(f, drafts)} renderField={(row) => {
            const { attribute, value, required } = row
            const id = `attribute-${attribute.id}`
            const editable = canEdit && attribute.is_active
            return (
              <AttributeFieldLine key={attribute.id} name={attribute.name} htmlFor={editable ? id : undefined} required={editable && required}
                onRemove={editable && !required ? () => removeField(row) : undefined}>
                {editable ? (
                  <ProductAttributeInput id={id} attribute={attribute} units={units} topOptions={topOptions.get(attribute.id)} draft={drafts[attribute.id] ?? toAttributeDraft(attribute, value)}
                    onChange={(draft) => setDraft(attribute, value, draft)} onCreateOption={(label) => createOption(attribute, value, label)} />
                ) : (
                  <ReadOnlyValue>{getAttributeValueText(value)}</ReadOnlyValue>
                )}
              </AttributeFieldLine>
            )
          }} />
        ) : startGroups.length > 0 ? (
          <GroupStartCards groups={startGroups} onPick={group.onChange} onSkip={skipGroups} />
        ) : (
          <p className="text-sm text-muted-foreground">{isError ? 'Chưa tải được thuộc tính, hãy tải lại trang.' : isLoading ? 'Đang tải…' : hidden.length > 0 ? 'Đã bỏ hết các ô. Cần ô nào thì bấm ở dòng Thêm ô.' : 'Chưa có thuộc tính nào.'}</p>
        )}
        {canEdit && !isLoading && fields.length > 0 && <AttributeAddChips attributes={others} onAdd={addField} />}
      {clearedNames.length > 0 && <p role="status" className="text-sm text-muted-foreground">Bấm Lưu sẽ xóa giá trị đang lưu của: {clearedNames.join(', ')}.</p>}
      {missing.length > 0 && (
        <p className={cn('text-sm', fieldState.error ? 'text-destructive' : 'text-muted-foreground')} role={fieldState.error ? 'alert' : undefined}>
          Còn thiếu ô bắt buộc: {missing.join(', ')}.
        </p>
      )}
      {canEdit && productId === 0 && <ProductSimilarWarning itemGroup={groupName} brandId={brandId} hhCode={hhCode} drafts={drafts} />}
      {canEdit && productId > 0 && can('product', 'create') && <ProductNewCodeReminder productId={productId} names={changedNames} drafts={drafts} />}
    </section>
  )
}
