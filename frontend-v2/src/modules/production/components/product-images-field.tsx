import { ImagePlus, Trash2 } from 'lucide-react'
import { useRef } from 'react'
import { useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import type { AttachmentFile } from '@/modules/procurement/api/purchase-request-support-api'
import {
  useDeletePurchaseRequestAttachment,
  usePurchaseRequestAttachments,
  useUploadPurchaseRequestAttachments,
} from '@/modules/procurement/hooks/use-purchase-request-support'
import { Button } from '@/shared/ui/button'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { Label } from '@/shared/ui/label'
import { Skeleton } from '@/shared/ui/skeleton'

const ENTITY = 'product'

function isImageFile(file: AttachmentFile): boolean {
  return file.content_type.startsWith('image/') || /\.(jpe?g|png|webp|gif)$/i.test(file.filename)
}

/**
 * Ô **Ảnh sản phẩm** (mẫu MISA: ảnh chính + ảnh khác). Ảnh là tệp đính kèm của mã (`entity = product`), dùng chung kho tệp
 * với ảnh sản phẩm ở dòng YCMH. Ảnh đứng đầu là ảnh chính (ảnh đại diện ở danh sách). Mã mới phải lưu trước mới có chỗ gắn
 * ảnh, nên ở trang thêm mới ô chỉ nhắc.
 */
export function ProductImagesField() {
  const { id } = useParams()
  const productId = Number(id ?? 0)
  return (
    <div className="space-y-1.5">
      <Label>Ảnh sản phẩm</Label>
      {productId > 0 ? (
        <Gallery productId={productId} />
      ) : (
        <p className="rounded-md border border-dashed p-4 text-sm text-muted-foreground">
          Lưu mã trước rồi thêm ảnh.
        </p>
      )}
    </div>
  )
}

function Gallery({ productId }: { productId: number }) {
  const { can } = usePermission()
  const canManage = can('product', 'write')
  const inputRef = useRef<HTMLInputElement>(null)
  const { data, isLoading } = usePurchaseRequestAttachments(ENTITY, productId)
  const upload = useUploadPurchaseRequestAttachments(ENTITY, productId)
  const remove = useDeletePurchaseRequestAttachment(ENTITY, productId)
  const images = (data ?? []).filter(isImageFile)

  if (isLoading) return <Skeleton className="h-24 w-full" />
  return (
    <div className="flex flex-wrap gap-3 rounded-md border p-3">
      {images.map((file, index) => (
        <figure key={file.id} className="group relative">
          <a href={file.url} target="_blank" rel="noreferrer">
            <img className="size-24 rounded-md border object-cover" src={file.url} alt={file.filename} />
          </a>
          <figcaption className="mt-1 text-center text-[11px] text-muted-foreground">
            {index === 0 ? 'Ảnh chính' : 'Ảnh khác'}
          </figcaption>
          {canManage && (
            <div className="absolute right-1 top-1 rounded-md bg-background/90 opacity-0 shadow-sm transition-opacity group-hover:opacity-100 focus-within:opacity-100">
              <ConfirmIconButton
                icon={Trash2}
                title="Xóa ảnh"
                confirmTitle="Xác nhận"
                confirmDescription={`Xóa ảnh "${file.filename}"?`}
                confirmLabel="Đồng ý"
                destructive
                disabled={remove.isPending}
                onConfirm={() => void remove.mutateAsync(file.id)}
              />
            </div>
          )}
        </figure>
      ))}
      {canManage && (
        <>
          <input
            ref={inputRef}
            className="hidden"
            type="file"
            accept="image/*"
            multiple
            onChange={(event) => {
              const files = Array.from(event.target.files ?? [])
              if (files.length) void upload.mutateAsync({ files })
              event.target.value = ''
            }}
          />
          <Button
            type="button"
            variant="outline"
            className="size-24 flex-col gap-1 border-dashed text-xs"
            disabled={upload.isPending}
            onClick={() => inputRef.current?.click()}
          >
            <ImagePlus className="size-5" />
            {images.length ? 'Thêm ảnh khác' : 'Thêm ảnh chính'}
          </Button>
        </>
      )}
      {!canManage && images.length === 0 && <p className="text-sm text-muted-foreground">Chưa có ảnh.</p>}
    </div>
  )
}
