import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  DndContext,
  type Modifier,
  closestCenter,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
} from '@dnd-kit/core'
import {
  SortableContext,
  arrayMove,
  horizontalListSortingStrategy,
  sortableKeyboardCoordinates,
  useSortable,
} from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'
import { GripVertical, ImagePlus, Star, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { toast } from 'sonner'

import { apiPatch, fetchBlobUrl } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import {
  type AttachmentFile,
  purchaseRequestSupportApi as attachments,
} from '@/modules/procurement/api/purchase-request-support-api'
import { getCrudQueryKey } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { confirm } from '@/shared/ui/confirm-dialog'

const horizontalOnly: Modifier[] = [({ transform }) => ({ ...transform, y: 0 })]

type Action = { files: File[] } | { remove: number } | { order: AttachmentFile[] }

export function ProductImages({ productId }: { productId: number }) {
  const { can } = usePermission()
  const manage = can('product', 'write') || can('product', 'create')
  const client = useQueryClient()
  const queryKey = ['product', productId, 'images']
  const query = useQuery({
    queryKey,
    queryFn: () => attachments.listAttachments('product', productId),
  })
  // Máy chủ trả đúng thứ tự dùng để chọn ảnh đại diện trên danh sách sản phẩm.
  // Đổi vị trí ngay trong lần vẽ kết thúc kéo để ảnh không bật về chỗ cũ khi chờ API.
  const [preview, setPreview] = useState<typeof query.data>(undefined)
  const images = preview ?? query.data ?? []
  const change = useMutation({
    mutationFn: async (action: Action) => {
      if ('files' in action) {
        await attachments.uploadAttachments('product', productId, action.files)
      } else if ('remove' in action) {
        await attachments.deleteAttachment(action.remove)
      } else {
        await client.cancelQueries({ queryKey })
        await apiPatch('/api/attachments/reorder', {
          entity: 'product',
          entity_id: productId,
          ordered_link_ids: action.order.map((image) => image.id),
        })
        client.setQueryData(queryKey, action.order)
      }
    },
    onError: (error) => {
      setPreview(undefined)
      toast.error(error.message || 'Không thể cập nhật ảnh sản phẩm.')
    },
    // Mỗi ảnh được lưu riêng, nên cần đọc lại cả khi một tệp giữa lượt tải gặp lỗi.
    onSettled: async (_data, error, action) => {
      if ('order' in action && !error) {
        void client.invalidateQueries({ queryKey: getCrudQueryKey('/api/products') })
        setPreview(undefined)
        return
      }
      await Promise.all([
        client.invalidateQueries({ queryKey }),
        // Chỉ làm mới danh sách để tránh đặt lại biểu mẫu đang sửa.
        client.invalidateQueries({ queryKey: getCrudQueryKey('/api/products') }),
      ])
    },
  })

  function moveImage(from: number, to: number) {
    if (from === to || from < 0 || to < 0 || change.isPending || !manage) return
    const order = arrayMove(images, from, to)
    setPreview(order)
    change.mutate({ order })
  }

  return (
    <ProductImageGallery
      images={images}
      manage={manage}
      pending={change.isPending}
      loading={query.isPending}
      retry={query.isError ? () => query.refetch() : undefined}
      onMove={moveImage}
      onRemove={(remove) => change.mutate({ remove })}
      onUpload={(files) => change.mutate({ files })}
    />
  )
}

export function ProductImageGallery({
  images,
  manage,
  pending,
  loading,
  retry,
  onMove: moveImage,
  onRemove,
  onUpload,
  draft = false,
}: {
  images: ImageInfo[]
  manage: boolean
  pending: boolean
  loading?: boolean
  retry?: () => void
  onMove: (from: number, to: number) => void
  onRemove: (id: number) => void
  onUpload: (files: File[]) => void
  draft?: boolean
}) {
  const input = useRef<HTMLInputElement>(null)
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 5 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  )
  const ids = images.map((image) => image.id)
  function upload(files: File[]) {
    if (!files.length) return
    if (files.length + (draft ? images.length : 0) > 20)
      return toast.error('Mỗi lượt tải tối đa 20 ảnh.')
    const invalid = files.find(
      (file) =>
        !/\.(jpe?g|png|webp)$/i.test(file.name) || !file.size || file.size > 5 * 1024 * 1024,
    )
    if (invalid)
      return toast.error(`${invalid.name} không hợp lệ. Chọn ảnh JPG, PNG hoặc WebP tối đa 5 MB.`)
    onUpload(files)
  }

  return (
    <section className="space-y-3 border-b pb-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="flex flex-wrap items-center gap-x-2 text-sm font-semibold">
            Ảnh sản phẩm{' '}
            <span className="rounded-full bg-muted px-2 text-xs leading-5 font-medium text-muted-foreground">
              {images.length}
            </span>
            {!retry && !loading && images.length === 0 && <span className="font-normal text-muted-foreground">Sản phẩm chưa có ảnh.</span>}
          </h2>
          {manage && (
            <p className="mt-0.5 text-xs text-muted-foreground max-sm:hidden">
              JPG, PNG, WebP · 5 MB/ảnh · Tối đa 20 ảnh/lượt ·{' '}
              {draft ? 'Ảnh sẽ được tải lên khi tạo sản phẩm' : 'Tự động lưu'}
            </p>
          )}
        </div>
        {manage && (
          <>
            <input
              hidden
              ref={input}
              type="file"
              multiple
              accept=".jpg,.jpeg,.png,.webp"
              aria-label="Chọn ảnh sản phẩm"
              onChange={(event) => {
                const files = Array.from(event.target.files ?? [])
                event.target.value = ''
                upload(files)
              }}
            />
            <Button type="button" variant="outline" size="sm" disabled={pending} onClick={() => input.current?.click()}>
              <ImagePlus />
              {pending ? 'Đang cập nhật…' : 'Tải ảnh lên'}
            </Button>
          </>
        )}
      </div>
      {retry ? (
        <Button type="button" variant="outline" onClick={retry}>
          Không tải được ảnh. Thử lại
        </Button>
      ) : loading ? (
        <p>Đang tải ảnh…</p>
      ) : !images.length ? null : (
        <DndContext
          modifiers={horizontalOnly}
          sensors={sensors}
          collisionDetection={closestCenter}
          onDragEnd={({ active, over }) => {
            if (!manage || !over || pending) return
            const from = ids.indexOf(Number(active.id))
            const to = ids.indexOf(Number(over.id))
            moveImage(from, to)
          }}
        >
          <SortableContext items={ids} strategy={horizontalListSortingStrategy}>
            <div className="flex gap-3 overflow-x-auto py-1">
              {images.map((image, index) => (
                <SortableImage
                  key={image.id}
                  image={image}
                  first={index === 0}
                  manage={manage}
                  pending={pending}
                  sortable={ids.length > 1}
                  onCover={() => moveImage(index, 0)}
                  onRemove={() => onRemove(image.id)}
                />
              ))}
            </div>
          </SortableContext>
        </DndContext>
      )}
    </section>
  )
}

type ImageInfo = { id: number; url: string; filename: string }

function SortableImage({
  image,
  first,
  manage,
  pending,
  sortable,
  onCover,
  onRemove,
}: {
  image: ImageInfo
  first: boolean
  manage: boolean
  pending: boolean
  sortable: boolean
  onCover: () => void
  onRemove: () => void
}) {
  const {
    attributes,
    listeners,
    setNodeRef,
    setActivatorNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({
    id: image.id,
    transition: { duration: 180, easing: 'cubic-bezier(0.2, 0, 0, 1)' },
    disabled: !manage || !sortable,
  })
  return (
    <figure
      ref={setNodeRef}
      style={{
        transform: CSS.Transform.toString(transform),
        transition,
        zIndex: isDragging ? 1 : undefined,
      }}
      className={cn(
        'relative w-44 shrink-0 overflow-hidden rounded-xl border bg-card',
        first && 'border-primary/60',
        isDragging && 'opacity-80 shadow-lg',
      )}
    >
      <div className="relative overflow-hidden">
        <ProductImagePreview image={image} />
        {manage && sortable && (
          <button
            type="button"
            ref={setActivatorNodeRef}
            {...attributes}
            {...listeners}
            disabled={pending}
            title="Kéo để sắp xếp. Ảnh đầu tiên là ảnh đại diện."
            aria-label={`Di chuyển ${image.filename}`}
            className="absolute top-2 left-2 grid size-8 cursor-grab touch-none place-items-center rounded-lg bg-background/95 shadow-sm active:cursor-grabbing"
          >
            <GripVertical className="size-4" />
          </button>
        )}
        {manage && (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="absolute top-2 right-2 size-8 rounded-lg bg-background/95 text-red-600 shadow-sm hover:bg-red-50 hover:text-red-700 dark:text-red-400 dark:hover:bg-red-950"
            aria-label={`Gỡ ${image.filename}`}
            disabled={pending}
            onClick={async () => {
              if (await confirm({ message: `Gỡ ảnh ${image.filename} khỏi sản phẩm này?` }))
                onRemove()
            }}
          >
            <Trash2 />
          </Button>
        )}
      </div>
      {(first || manage) && (
        <figcaption className="border-t">
          {first ? (
            <span className="flex h-9 items-center justify-center gap-2 bg-primary/5 text-sm font-medium text-primary">
              <Star aria-hidden className="size-4 fill-current" />
              Ảnh đại diện
            </span>
          ) : (
            <Button
              type="button"
              className="h-9 w-full rounded-none text-muted-foreground hover:text-primary"
              variant="ghost"
              disabled={pending}
              onClick={onCover}
            >
              <Star aria-hidden />
              Đặt làm đại diện
            </Button>
          )}
        </figcaption>
      )}
    </figure>
  )
}

function ProductImagePreview({ image }: { image: ImageInfo }) {
  const [useApi, setUseApi] = useState(!image.url)
  const [blob, setBlob] = useState('')
  const [failed, setFailed] = useState(false)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!useApi) return
    let active = true
    let created = ''
    fetchBlobUrl(`/api/attachments/${image.id}/view`)
      .then((url) => {
        if (!active) return URL.revokeObjectURL(url)
        created = url
        setBlob(url)
      })
      .catch(() => {
        if (active) setFailed(true)
      })
    return () => {
      active = false
      if (created) URL.revokeObjectURL(created)
    }
  }, [useApi, image.id, attempt])

  const src = useApi ? blob : image.url
  if (failed)
    return (
      <div className="flex h-42 flex-col items-center justify-center gap-2 rounded-lg bg-muted/40 text-sm">
        Không thể hiển thị ảnh
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => {
            setBlob('')
            setFailed(false)
            setAttempt((n) => n + 1)
          }}
        >
          Thử lại
        </Button>
      </div>
    )
  if (!src)
    return (
      <div className="grid h-42 place-items-center text-sm text-muted-foreground">
        Đang tải ảnh…
      </div>
    )
  return (
    <a
      title="Xem ảnh gốc"
      href={src}
      target="_blank"
      rel="noreferrer"
      className="block cursor-zoom-in bg-muted/40"
    >
      <img
        src={src}
        alt={image.filename}
        loading="lazy"
        className="h-42 w-full object-cover"
        onError={() => (useApi ? setFailed(true) : setUseApi(true))}
      />
    </a>
  )
}
