import { arrayMove } from '@dnd-kit/sortable'
import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { toast } from 'sonner'

import { apiPatch } from '@/core/api'
import { purchaseRequestSupportApi as attachments } from '@/modules/procurement/api/purchase-request-support-api'
import { CrudDetailPage, getCrudQueryKey } from '@/shared/crud'
import { ProductImageGallery } from '../components/product-images'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'

type DraftImage = { id: number; filename: string; file: File; url: string }

export function ProductCreatePage() {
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
