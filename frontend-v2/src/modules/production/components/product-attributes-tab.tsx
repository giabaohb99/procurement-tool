import { useRef, useState } from 'react'
import { Plus, Save, X } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { ATTRIBUTE_DATA_TYPE, ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { itemMasterApi } from '../api/item-master-api'
import {
  useAddableAttributes,
  useProductAttributes,
  useSaveProductAttributes,
} from '../hooks/use-item-master'
import { buildAttributeCode } from '../utils/attribute-code'
import { groupAttributeSections } from '../utils/attribute-sections'
import { AttributeInput } from './attribute-input'
import { CoordinationDialog } from './coordination-dialog'
import type {
  AttributeValue,
  ProductAttributeField,
  ProductAttributes,
  TypeAttribute,
} from '../types/item-master'

interface ProductAttributesTabProps {
  productId: number
}

/**
 * Khối "Thuộc tính" của một mã hàng (QLSX đợt đầu, CN-SX-01; 08/12/2026 thêm được ngay trên trang). Ô theo **loại mã** của mã
 * (bắt buộc, định danh theo khai báo của loại) cộng **thuộc tính riêng** của mã: chọn từ từ điển thuộc tính, hoặc tạo nhanh
 * thuộc tính mới nếu có quyền. Thuộc tính riêng không bắt buộc, không dùng kiểm trùng, gỡ được. Máy chủ chặn thiếu ô bắt buộc
 * (422) và trùng bộ thuộc tính định danh với mã khác cùng loại (409) — câu lỗi hiện qua thông báo nổi.
 */
export function ProductAttributesTab({ productId }: ProductAttributesTabProps) {
  const { data, isLoading } = useProductAttributes(productId)
  if (isLoading || !data) return <Skeleton className="h-48 w-full" />
  const extras = data.extra_fields ?? []
  return (
    <AttributesForm
      key={JSON.stringify([data.fields, extras])}
      productId={productId}
      data={data}
      savedExtras={extras}
    />
  )
}

function initialValues(fields: ProductAttributeField[]): Record<number, AttributeValue> {
  return Object.fromEntries(fields.map((f) => [f.attribute_id, f.value]))
}

function toField(attr: TypeAttribute): ProductAttributeField {
  return {
    ...attr,
    is_extra: true,
    is_required: false,
    is_identity: false,
    value: null,
    value_text: '',
  }
}

function AttributesForm({
  productId,
  data,
  savedExtras,
}: {
  productId: number
  data: ProductAttributes
  savedExtras: ProductAttributeField[]
}) {
  const { can } = usePermission()
  const editable = can('product', 'write')
  const initial = initialValues([...data.fields, ...savedExtras])
  const [values, setValues] = useState<Record<number, AttributeValue>>(initial)
  //  Thuộc tính riêng vừa thêm trong lần sửa này (chưa lưu) và thuộc tính riêng đã lưu mà người dùng bấm gỡ.
  const [added, setAdded] = useState<ProductAttributeField[]>([])
  const [removed, setRemoved] = useState<number[]>([])
  const [adding, setAdding] = useState(false)
  const save = useSaveProductAttributes(productId)
  const savingRef = useRef(false)

  const extras = [...savedExtras.filter((f) => !removed.includes(f.attribute_id)), ...added]
  const shown = [...data.fields, ...extras]
  //  08/12/2026: chia nhóm theo `section` của bộ thuộc tính loại mã (hàng hóa thành phẩm: Định danh, Thương hiệu và pháp lý...).
  const sections = groupAttributeSections(data.fields, extras)
  const dirty =
    removed.length > 0 ||
    added.some((f) => values[f.attribute_id] != null && values[f.attribute_id] !== '') ||
    shown.some((f) => (values[f.attribute_id] ?? null) !== (initial[f.attribute_id] ?? null))

  const setValue = (id: number, v: AttributeValue) => setValues((prev) => ({ ...prev, [id]: v }))
  const removeExtra = (id: number) => {
    if (added.some((f) => f.attribute_id === id))
      setAdded((prev) => prev.filter((f) => f.attribute_id !== id))
    else setRemoved((prev) => [...prev, id])
  }
  const submit = () => {
    if (savingRef.current) return
    savingRef.current = true
    const payload = [
      ...shown.map((f) => ({
        attribute_id: f.attribute_id,
        value: values[f.attribute_id] ?? null,
      })),
      ...removed.map((id) => ({ attribute_id: id, value: null })),
    ]
    save.mutate(payload, { onSettled: () => (savingRef.current = false) })
  }

  return (
    <div className="space-y-4">
      {!data.code_type_id && (
        <p className="text-sm text-muted-foreground">
          Mã này chưa gắn <b>loại mã</b> nên chưa có bộ thuộc tính theo loại. Vẫn thêm được thuộc
          tính riêng cho mã này.
        </p>
      )}
      {data.code_type_id > 0 && data.fields.length === 0 && (
        <p className="text-sm text-muted-foreground">
          Loại mã của mã này chưa khai thuộc tính nào (khai ở màn Loại mã).
        </p>
      )}
      {sections.map((section) => (
        <section key={section.title || 'chung'} className="space-y-3">
          {section.title && (
            <h3 className="border-b pb-1 text-xs font-semibold tracking-wider text-muted-foreground uppercase">
              {section.title}
            </h3>
          )}
          <div className="grid gap-4 md:grid-cols-2 2xl:grid-cols-3">
            {section.fields.map((f) => (
              <div key={f.attribute_id} className="space-y-1.5">
                <div className="flex items-center gap-1.5">
                  <Label
                    htmlFor={`attr-${f.attribute_id}`}
                    className="flex flex-1 items-center gap-1.5"
                  >
                    {f.name}
                    {f.unit_label && (
                      <span className="text-muted-foreground">({f.unit_label})</span>
                    )}
                    {f.is_required && editable && <RequiredMark />}
                    {f.is_identity && (
                      <Badge variant="secondary" className="px-1.5 py-0 text-[10px]">
                        định danh
                      </Badge>
                    )}
                    {f.is_extra && (
                      <Badge variant="outline" className="px-1.5 py-0 text-[10px]">
                        riêng
                      </Badge>
                    )}
                  </Label>
                  {f.is_extra && editable && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      className="size-6"
                      aria-label={`Gỡ thuộc tính ${f.name}`}
                      title="Gỡ thuộc tính riêng này khỏi mã"
                      onClick={() => removeExtra(f.attribute_id)}
                    >
                      <X className="size-3.5" />
                    </Button>
                  )}
                </div>
                {editable ? (
                  <AttributeInput
                    field={f}
                    value={values[f.attribute_id] ?? null}
                    onChange={(v) => setValue(f.attribute_id, v)}
                  />
                ) : (
                  <ReadOnlyValue>{f.value_text || '—'}</ReadOnlyValue>
                )}
              </div>
            ))}
          </div>
        </section>
      ))}
      {editable && (
        <div className="flex flex-wrap items-center gap-2">
          <Button type="button" variant="outline" onClick={() => setAdding(true)}>
            <Plus />
            Thêm thuộc tính
          </Button>
          <Button type="button" onClick={submit} disabled={!dirty || save.isPending}>
            <Save />
            Lưu thuộc tính
          </Button>
          {dirty && <span className="text-xs text-muted-foreground">Có thay đổi chưa lưu</span>}
        </div>
      )}
      {adding && (
        <AddAttributeDialog
          productId={productId}
          excluded={shown.map((f) => f.attribute_id)}
          onClose={() => setAdding(false)}
          onAdd={(attr) => {
            setRemoved((prev) => prev.filter((id) => id !== attr.attribute_id))
            const saved = savedExtras.find((f) => f.attribute_id === attr.attribute_id)
            if (!saved) setAdded((prev) => [...prev, toField(attr)])
            setAdding(false)
          }}
        />
      )}
    </div>
  )
}

/** Kiểu tạo nhanh được ngay trên trang: kiểu Chọn từ danh sách cần khai giá trị chọn nên làm ở màn Thuộc tính. */
const QUICK_TYPES = ATTRIBUTE_DATA_TYPE.filter(
  (t) => Number(t.value) !== ATTRIBUTE_DATA_TYPE_CODE.SELECT,
)

function AddAttributeDialog({
  productId,
  excluded,
  onClose,
  onAdd,
}: {
  productId: number
  excluded: number[]
  onClose: () => void
  onAdd: (attr: TypeAttribute) => void
}) {
  const { can } = usePermission()
  const canCreate = can('item_group', 'create')
  const { data: addable = [], isLoading } = useAddableAttributes(productId, true)
  const [mode, setMode] = useState<'pick' | 'create'>('pick')
  const [picked, setPicked] = useState('')
  const [name, setName] = useState('')
  const [dataType, setDataType] = useState(String(ATTRIBUTE_DATA_TYPE_CODE.TEXT))
  const [unit, setUnit] = useState('')
  const [creating, setCreating] = useState(false)
  const busy = useRef(false)

  const options = addable
    .filter((a) => !excluded.includes(a.attribute_id))
    .map((a) => ({
      value: String(a.attribute_id),
      label: a.unit_label ? `${a.name} (${a.unit_label})` : a.name,
    }))
  const code = buildAttributeCode(name)
  const ready = mode === 'pick' ? picked !== '' : name.trim() !== '' && code !== ''

  const confirm = async () => {
    if (busy.current || !ready) return
    if (mode === 'pick') {
      const attr = addable.find((a) => String(a.attribute_id) === picked)
      if (attr) onAdd(attr)
      return
    }
    busy.current = true
    setCreating(true)
    try {
      const created = await itemMasterApi.createAttribute({
        code,
        name: name.trim(),
        data_type: Number(dataType),
        unit_label: unit.trim(),
      })
      onAdd({
        attribute_id: created.id,
        code: created.code,
        name: created.name,
        data_type: created.data_type,
        unit_label: created.unit_label,
        is_required: false,
        is_identity: false,
        sort_order: created.sort_order,
        is_active: true,
        options: [],
      })
    } catch {
      //  câu lỗi của máy chủ (vd trùng mã thuộc tính) đã hiện qua thông báo nổi
    } finally {
      busy.current = false
      setCreating(false)
    }
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(next) => !next && onClose()}
      title="Thêm thuộc tính"
      description="Thuộc tính riêng của mã này: không bắt buộc, không dùng để kiểm trùng. Bấm Lưu thuộc tính sau khi nhập giá trị."
      dirty={picked !== '' || name.trim() !== ''}
      pending={creating}
      confirmText={mode === 'pick' ? 'Thêm' : 'Tạo và thêm'}
      confirmDisabled={!ready}
      onConfirm={() => void confirm()}
    >
      {mode === 'pick' ? (
        <div className="space-y-1.5">
          <Label htmlFor="add-attribute">
            Thuộc tính <RequiredMark hint="Bắt buộc chọn" />
          </Label>
          <SearchSelect
            id="add-attribute"
            value={picked}
            options={options}
            placeholder={isLoading ? 'Đang tải…' : 'Chọn thuộc tính trong danh mục'}
            emptyMessage="Không còn thuộc tính nào để thêm"
            onChange={setPicked}
          />
          {canCreate && (
            <Button
              type="button"
              variant="link"
              className="h-auto px-0"
              onClick={() => setMode('create')}
            >
              Chưa có trong danh mục? Tạo thuộc tính mới
            </Button>
          )}
        </div>
      ) : (
        <div className="space-y-3">
          <div className="space-y-1.5">
            <Label htmlFor="new-attribute-name">
              Tên thuộc tính <RequiredMark hint="Bắt buộc nhập" />
            </Label>
            <Input
              id="new-attribute-name"
              maxLength={100}
              placeholder="VD: Màu nắp, Độ dày"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            {name.trim() !== '' && (
              <p className="text-xs text-muted-foreground">
                {code ? `Mã thuộc tính: ${code}` : 'Tên phải có ít nhất một chữ hoặc số.'}
              </p>
            )}
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="new-attribute-type">Kiểu giá trị</Label>
              <SearchSelect
                id="new-attribute-type"
                value={dataType}
                options={QUICK_TYPES.map((t) => ({ value: t.value, label: t.label }))}
                onChange={(v) => v && setDataType(v)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="new-attribute-unit">Đơn vị</Label>
              <Input
                id="new-attribute-unit"
                maxLength={20}
                placeholder="VD: ml, mm, %"
                value={unit}
                onChange={(e) => setUnit(e.target.value)}
              />
            </div>
          </div>
          <p className="text-xs text-muted-foreground">
            Thuộc tính kiểu chọn từ danh sách khai ở màn Thuộc tính (cần khai các giá trị chọn).
          </p>
          <Button
            type="button"
            variant="link"
            className="h-auto px-0"
            onClick={() => setMode('pick')}
          >
            Quay lại chọn trong danh mục
          </Button>
        </div>
      )}
    </CoordinationDialog>
  )
}
