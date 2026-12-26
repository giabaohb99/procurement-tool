import { arrayMove } from '@dnd-kit/sortable'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { useLocation, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { apiPatch } from '@/core/api'
import { purchaseRequestSupportApi as attachments } from '@/modules/procurement/api/purchase-request-support-api'
import { usePermission } from '@/core/authorization/use-permission'
import { CrudDetailPage, getCrudQueryKey, resolveFormFields, useCrudDetail, type CrudFormField, type CrudRecord } from '@/shared/crud'
import { confirm } from '@/shared/ui/confirm-dialog'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { ProductImageGallery } from '../components/product-images'
import { ProductNameField } from '../components/product-name-field'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'
import { ITEM_ROLE_CREATE_OPTIONS } from '../utils/item-roles'
import type { Product } from '../types/product'
import { useProductAttributes } from '../hooks/use-attributes'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'
import { buildCopyDefaults } from '../utils/product-copy'
import { buildCreateCodeQuestion } from '../utils/product-code'

type DraftImage = { id: number; filename: string; file: File; url: string }

/**
 * bao-CR-810: bộ ô của trang Thêm — như trang chi tiết, riêng ô Loại mã bỏ *Chưa phân loại* (mã mới phải chọn loại thật; máy chủ
 * cũng chặn 0). Tĩnh nên dựng một lần ở cấp tệp.
 */
const CREATE_FORM_FIELDS: CrudFormField[] = resolveFormFields(PRODUCT_CRUD_CONFIG.formFields, {}).map((field) => {
  if (field.name === 'item_role') return { ...field, options: ITEM_ROLE_CREATE_OPTIONS }
  //  duoc-CR-917: mã mới phải có đơn vị tính; trang chi tiết không ép để mã cũ thiếu đơn vị vẫn sửa được ô khác.
  if (field.name === 'unit') return { ...field, required: true }
  if (field.name === 'name') {
    return {
      ...field, type: 'custom', fitColumn: true, defaultValue: '',
      render: ({ control, name }) => <ProductNameField control={control} name={name} />,
    }
  }
  return field
})

/** Các ô giữ lại cho mã sau khi bấm *Tạo và thêm tiếp*. */
const KEPT_FIELDS = ['item_role', 'item_group', 'unit'] as const

/** Hỏi lại một lần trước khi tạo vì mã hàng khóa vĩnh viễn sau khi tạo (biên bản 21/12/2026, N2c). */
function confirmCreateProduct(payload: Record<string, unknown>): Promise<boolean> {
  return confirm({
    title: 'Tạo mã hàng mới',
    message: buildCreateCodeQuestion(String(payload.code ?? '')),
    confirmLabel: 'Tạo mã',
    cancelLabel: 'Xem lại',
    tone: 'default',
  })
}

/**
 * Trang Thêm sản phẩm. `?from=<id>` là nhân bản (duoc-CR-887): chờ nạp đủ mã gốc và thuộc tính rồi mới dựng biểu mẫu, vì biểu mẫu chỉ đọc giá
 * trị mở sẵn ở lượt vẽ đầu. Mỗi lần *Tạo và thêm tiếp* là một biểu mẫu mới (`key` theo lượt).
 */
export function ProductCreatePage() {
  const [params, setParams] = useSearchParams()
  const { can } = usePermission()
  const location = useLocation()
  const sourceId = Number(params.get('from')) || 0
  const source = useCrudDetail<Product>('/api/products', sourceId || undefined)
  const attributes = useProductAttributes(sourceId)
  const barcode = params.get('barcode')
  const [next, setNext] = useState<{ round: number; defaults?: CrudRecord }>(() => ({ round: 0, ...(barcode && { defaults: { barcode } }) }))

  function addAnother(values: CrudRecord) {
    setNext((current) => ({ round: current.round + 1, defaults: Object.fromEntries(KEPT_FIELDS.map((key) => [key, values[key]])) }))
    if (sourceId || barcode) setParams({}, { replace: true })
    window.scrollTo({ top: 0 })
  }

  if (sourceId > 0 && (source.isLoading || attributes.isLoading)) return <PageContainer><Skeleton className="h-80 w-full" /></PageContainer>
  if (sourceId > 0 && (!source.data || !attributes.data)) {
    return <ErrorState title="Không mở được mã gốc để nhân bản" description="Mã có thể đã bị xóa hoặc bạn không có quyền xem." />
  }
  const copied = sourceId > 0 ? source.data : undefined
  //  Thuộc tính lưu bằng quyền sửa mã; người chỉ có quyền tạo thì không chép, kẻo tạo xong lại báo lỗi phần thuộc tính.
  const canCopyAttributes = can('product', 'write')
  const changes = (location.state as { attributeDrafts?: AttributeDraftMap } | null)?.attributeDrafts
  const defaults = copied
    ? buildCopyDefaults(copied, canCopyAttributes ? (attributes.data?.items ?? []) : [], canCopyAttributes ? changes : undefined)
    : next.defaults
  return <ProductCreateForm key={`${sourceId}-${next.round}`} defaults={defaults} focusCode={next.round > 0} copiedCode={copied?.code} onCreateAnother={addAnother} />
}

interface ProductCreateFormProps {
  defaults?: CrudRecord
  copiedCode?: string
  /** Mã kế tiếp sau *Tạo và thêm tiếp*: con trỏ đứng sẵn ở ô Mã hàng. */
  focusCode: boolean
  onCreateAnother: (values: CrudRecord) => void
}

function ProductCreateForm({ defaults, copiedCode, focusCode, onCreateAnother }: ProductCreateFormProps) {
  useEffect(() => {
    if (focusCode) document.getElementById('code')?.focus()
  }, [focusCode])
  const client = useQueryClient()
  const [images, setImages] = useState<DraftImage[]>([])
  const urls = useRef(new Set<string>())
  const nextId = useRef(0)
  useEffect(() => {
    const active = urls.current
    return () => {
      for (const url of active) URL.revokeObjectURL(url)
    }
  }, [])

  function add(files: File[]) {
    const added = files.map((file) => {
      const url = URL.createObjectURL(file)
      urls.current.add(url)
      return { id: ++nextId.current, filename: file.name, file, url }
    })
    setImages((current) => [...current, ...added])
  }

  function remove(id: number) {
    const image = images.find((item) => item.id === id)
    if (!image) return
    URL.revokeObjectURL(image.url)
    urls.current.delete(image.url)
    setImages((current) => current.filter((item) => item.id !== id))
  }

  async function saveImages(id: string | number | undefined) {
    if (!images.length) return
    if (!Number(id)) {
      toast.warning('Đã tạo sản phẩm nhưng chưa nhận được ID để gắn ảnh.')
      return
    }
    let uploaded = false
    try {
      const links = await attachments.uploadAttachments(
        'product',
        Number(id),
        images.map((image) => image.file),
      )
      uploaded = true
      if (links.length > 1)
        await apiPatch('/api/attachments/reorder', {
          entity: 'product',
          entity_id: Number(id),
          ordered_link_ids: links.map((link) => link.id),
        })
    } catch {
      toast.warning(
        uploaded
          ? 'Đã tải ảnh lên nhưng chưa lưu được thứ tự. Hãy sắp xếp lại trong phần Thông tin.'
          : 'Đã tạo sản phẩm. Hãy kiểm tra và tải lại các ảnh còn thiếu trong phần Thông tin.',
      )
    } finally {
      void client.invalidateQueries({ queryKey: getCrudQueryKey('/api/products') })
    }
  }

  return (
    <CrudDetailPage
      config={{
        ...PRODUCT_CRUD_CONFIG,
        formFields: CREATE_FORM_FIELDS,
        createDefaults: defaults,
        onCreateAnother,
        ...(copiedCode && { description: `Đã chép thông tin từ ${copiedCode}. Đặt mã mới rồi sửa chỗ khác nhau.` }),
        confirmBeforeCreate: confirmCreateProduct,
        renderCreateHeader: (pending) => (
          <ProductImageGallery
            draft
            manage
            pending={pending}
            images={images}
            onUpload={add}
            onRemove={remove}
            onMove={(from, to) => setImages((current) => arrayMove(current, from, to))}
          />
        ),
        afterCreate: saveImages,
      }}
    />
  )
}
