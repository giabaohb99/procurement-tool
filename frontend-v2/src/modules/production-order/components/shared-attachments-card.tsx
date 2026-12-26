import { useQuery } from '@tanstack/react-query'
import { Paperclip, Upload } from 'lucide-react'
import { toast } from 'sonner'

import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'

import { isMock } from '../api/data-source'
import { FILE_TYPE_LABEL, listMockFiles } from '../api/shared-card-api'
import type { MockEntity } from '../mock/mock-types'
import { CardBodySkeleton, CardEmpty, LazyCard } from './lazy-card'
import type { SharedCardTarget } from './shared-comments-card'

/**
 * Thẻ *Tệp đính kèm* dùng chung. Nối máy chủ thì dùng `DocumentAttachmentsCard` của hệ (loại tệp theo
 * hợp đồng 8.4); dữ liệu mẫu chỉ liệt kê tệp, nút Tải lên báo cần nối máy chủ.
 */
export function SharedAttachmentsCard({ entity, entityId, area, canManage }: SharedCardTarget & { canManage: boolean }) {
  if (!isMock(area)) return <DocumentAttachmentsCard entity={entity} entityId={entityId} canManage={canManage} />
  return (
    <LazyCard
      title="Tệp đính kèm"
      icon={Paperclip}
      actions={
        canManage && (
          <Button type="button" size="sm" variant="outline" onClick={() => toast.info('Tải tệp lên chạy được khi màn đã nối máy chủ.')}>
            <Upload className="size-4" />
            Tải lên
          </Button>
        )
      }
    >
      {() => <MockFiles entity={entity} entityId={entityId} />}
    </LazyCard>
  )
}

function MockFiles({ entity, entityId }: { entity: MockEntity; entityId: number }) {
  const { data, isLoading } = useQuery({ queryKey: ['production-shared', entity, entityId, 'files'], queryFn: () => listMockFiles(entity, entityId) })
  if (isLoading) return <CardBodySkeleton rows={2} />
  if (!data?.length) return <CardEmpty>Chưa có tệp nào.</CardEmpty>
  return (
    <ul className="divide-y text-sm">
      {data.map((f) => (
        <li key={f.id} className="flex flex-wrap items-center gap-x-3 gap-y-0.5 py-1.5">
          <span className="w-40 shrink-0 text-muted-foreground">{FILE_TYPE_LABEL[f.doc_type] ?? f.doc_type}</span>
          <span className="min-w-0 flex-1 truncate font-medium" title={f.name}>
            {f.name}
          </span>
          <span className="text-xs text-muted-foreground">
            {f.by_name} · {formatDate(f.at)}
          </span>
        </li>
      ))}
    </ul>
  )
}
