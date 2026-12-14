import { Gavel, Paperclip } from 'lucide-react'

import { downloadFile } from '@/core/api'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDateTime } from '@/shared/utils/format-date'
import type { DecisionEntry } from './decision-api'
import { useDecisions } from './use-decisions'

interface DecisionTimelineProps {
  /** Gốc API của phiếu cha, vd `/api/supplier-item-maps`; sổ đọc ở `${apiPath}/${id}/decisions`. */
  apiPath: string
  id: number
}

/**
 * Khối "Vết quyết định" (kế hoạch 261128 P1 mục 1.6): mỗi dòng trả lời đủ sáu câu — việc gì, ai với vai trò lúc đó, lúc
 * nào, căn cứ chụp lúc quyết, lý do, tệp đính kèm. Khác "Lịch sử thao tác": lịch sử ghi mọi lần sửa, sổ vết chỉ ghi các
 * QUYẾT ĐỊNH (chốt, duyệt, trả lại...) kèm căn cứ. Sổ chỉ thêm: sửa sai là một dòng mới trỏ về dòng cũ.
 */
export function DecisionTimeline({ apiPath, id }: DecisionTimelineProps) {
  const { data, isLoading } = useDecisions(apiPath, id)
  const rows = data ?? []

  return (
    <Card className="gap-3 p-5">
      <div className="-mx-5 -mt-1 flex items-center gap-2 border-b px-5 pb-3 font-medium">
        <Gavel className="size-4 text-primary" />
        Vết quyết định
      </div>
      {isLoading && <Skeleton className="h-16 w-full" />}
      {!isLoading && rows.length === 0 && <p className="text-sm text-muted-foreground">Chưa có quyết định nào.</p>}
      {rows.length > 0 && (
        <ol className="space-y-4">
          {rows.map((row) => (
            <DecisionItem key={row.id} row={row} />
          ))}
        </ol>
      )}
    </Card>
  )
}

function DecisionItem({ row }: { row: DecisionEntry }) {
  return (
    <li className="space-y-1.5 text-sm" data-testid="decision-item">
      <div className="flex flex-wrap items-center gap-2">
        <Badge variant="secondary">{row.action_label}</Badge>
        <span className="font-medium">{row.actor_name || 'Không rõ'}</span>
        <span className="text-xs text-muted-foreground">{formatDateTime(row.created_at) || '—'}</span>
      </div>
      {row.actor_role_label && <p className="text-xs text-muted-foreground">{row.actor_role_label}</p>}
      {row.corrects_id > 0 && <p className="text-xs text-muted-foreground">Sửa sai dòng vết #{row.corrects_id}</p>}
      {row.reason && (
        <p>
          <span className="text-muted-foreground">Lý do: </span>
          {row.reason}
        </p>
      )}
      {row.evidence.length > 0 && (
        <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-0.5 rounded-md bg-muted/50 px-3 py-2 text-xs">
          {row.evidence.map((item, index) => (
            <div key={`${item.label}-${index}`} className="contents">
              <dt className="text-muted-foreground">{item.label}</dt>
              <dd className="break-words">{item.value || '—'}</dd>
            </div>
          ))}
        </dl>
      )}
      {row.files.length > 0 && (
        <ul className="space-y-0.5">
          {row.files.map((file) => (
            <li key={file.link_id}>
              <button
                type="button"
                className="inline-flex items-center gap-1 text-xs text-primary hover:underline"
                onClick={() => void downloadFile(`/api/attachments/${file.link_id}/download`, file.filename)}
              >
                <Paperclip className="size-3" />
                {file.filename}
              </button>
            </li>
          ))}
        </ul>
      )}
    </li>
  )
}
