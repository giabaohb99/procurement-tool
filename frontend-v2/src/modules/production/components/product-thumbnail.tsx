import { ImageIcon } from 'lucide-react'
import { useEffect, useState } from 'react'

import { fetchBlobUrl } from '@/core/api'
import { cn } from '@/shared/utils/cn'
import type { Product } from '../types/product'

export function ProductThumbnail({
  product,
  className,
}: {
  product: Pick<Product, 'thumbnail_url' | 'thumbnail_link_id'>
  className: string
}) {
  return (
    <Thumbnail
      key={`${product.thumbnail_link_id}-${product.thumbnail_url}`}
      url={product.thumbnail_url}
      linkId={product.thumbnail_link_id}
      className={className}
    />
  )
}

function Thumbnail({
  url,
  linkId,
  className,
}: {
  url?: string
  linkId?: number | null
  className: string
}) {
  const [direct, setDirect] = useState(Boolean(url))
  const [blob, setBlob] = useState('')
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    if (direct || !linkId) return
    let active = true
    let created = ''
    fetchBlobUrl(`/api/attachments/${linkId}/view`)
      .then((src) => {
        if (!active) return URL.revokeObjectURL(src)
        created = src
        setBlob(src)
      })
      .catch(() => {
        if (active) setFailed(true)
      })
    return () => {
      active = false
      if (created) URL.revokeObjectURL(created)
    }
  }, [direct, linkId])
  const src = direct ? url : blob
  if (!src || failed)
    return (
      <span
        className={cn(
          'flex items-center justify-center rounded bg-muted/60 text-muted-foreground/60',
          className,
        )}
      >
        <ImageIcon className="size-4" aria-hidden />
      </span>
    )
  return (
    <img
      src={src}
      alt=""
      loading="lazy"
      className={cn('rounded object-cover shadow-xs', className)}
      onError={() => (direct ? setDirect(false) : setFailed(true))}
    />
  )
}
