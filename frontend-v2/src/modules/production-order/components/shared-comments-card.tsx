import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { MessageSquare, Send } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { Button } from '@/shared/ui/button'
import { Textarea } from '@/shared/ui/textarea'
import { formatDateTime } from '@/shared/utils/format-date'

import { isMock, type DataSourceArea } from '../api/data-source'
import { addMockComment, listMockComments } from '../api/shared-card-api'
import type { MockEntity } from '../mock/mock-types'
import { CardBodySkeleton, CardEmpty, LazyCard } from './lazy-card'

interface SharedCardTarget {
  /** `production_request` hoặc `production_order`. */
  entity: MockEntity
  entityId: number
  /** Khu của công tắc dữ liệu mẫu: `'request'` hay `'order'`. */
  area: DataSourceArea
}

/**
 * Thẻ *Trao đổi* dùng chung cho chi tiết Yêu cầu và Đơn hàng sản xuất. Nối máy chủ thì dùng luôn
 * `DocumentComments` của hệ (đường chung theo loại chứng từ, hợp đồng 8.4); dữ liệu mẫu thì vẽ bản gọn.
 */
export function SharedCommentsCard({ entity, entityId, area }: SharedCardTarget) {
  if (!isMock(area)) return <DocumentComments entity={entity} entityId={entityId} />
  return (
    <LazyCard title="Trao đổi" icon={MessageSquare}>
      {() => <MockComments entity={entity} entityId={entityId} />}
    </LazyCard>
  )
}

function MockComments({ entity, entityId }: { entity: MockEntity; entityId: number }) {
  const queryClient = useQueryClient()
  const key = ['production-shared', entity, entityId, 'comments']
  const { data, isLoading } = useQuery({ queryKey: key, queryFn: () => listMockComments(entity, entityId) })
  const [body, setBody] = useState('')
  const send = useMutation({
    mutationFn: () => addMockComment(entity, entityId, body),
    onSuccess: () => {
      setBody('')
      void queryClient.invalidateQueries({ queryKey: key })
    },
    onError: (error) => toast.error(extractErrorMessage(error)),
  })
  if (isLoading) return <CardBodySkeleton />
  return (
    <div className="space-y-3">
      {data?.length ? (
        <ul className="space-y-2">
          {data.map((c) => (
            <li key={c.id} className="rounded-md bg-muted/50 px-3 py-2 text-sm">
              <div className="text-xs text-muted-foreground">
                <span className="font-medium text-foreground">{c.by_name}</span> · {formatDateTime(c.at)}
              </div>
              <p className="whitespace-pre-wrap">{c.body}</p>
            </li>
          ))}
        </ul>
      ) : (
        <CardEmpty>Chưa có trao đổi nào.</CardEmpty>
      )}
      <div className="flex items-end gap-2">
        <Textarea aria-label="Nội dung trao đổi" rows={2} placeholder="Viết trao đổi…" value={body} onChange={(e) => setBody(e.target.value)} />
        <Button type="button" size="sm" disabled={!body.trim() || send.isPending} onClick={() => send.mutate()}>
          <Send className="size-4" />
          Gửi
        </Button>
      </div>
    </div>
  )
}

export type { SharedCardTarget }
