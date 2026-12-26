import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { SystemAuditLogItem } from '../api/audit-log-api'
import { ACTION_TONES, DEFAULT_ACTION_TONE } from '../config/audit-log-action-tones'
import { ENTITY_LABELS } from '../config/audit-log-entity-meta'

/** Một dòng nhật ký ở khổ điện thoại (duoc-CR-915): việc gì, trên đối tượng nào, ai làm lúc nào. Bấm thẻ mở hộp chi tiết. */
export function AuditLogCard({ log }: { log: SystemAuditLogItem }) {
  return (
    <div className="space-y-1.5">
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
        <Badge variant="outline" className={cn(ACTION_TONES[log.action] || DEFAULT_ACTION_TONE)}>
          {log.action_label || log.action}
        </Badge>
        <span className="text-xs text-muted-foreground">
          {ENTITY_LABELS[log.entity] || log.entity}
          {!log.entity_label && log.entity_id > 0 && ` #${log.entity_id}`}
        </span>
      </div>
      {log.entity_label && <p className="text-sm font-medium break-words text-foreground">{log.entity_label}</p>}
      {log.message && <p className="line-clamp-3 text-sm break-words text-foreground">{log.message}</p>}
      <p className="text-xs text-muted-foreground">
        {log.by || 'Hệ thống'} · {formatDateTime(log.at) || '—'}
      </p>
    </div>
  )
}
