import { Eye, User } from 'lucide-react'

import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { formatDateTime } from '@/shared/utils/format-date'
import type { SystemAuditLogItem } from '../api/audit-log-api'
import { ACTION_TONES, DEFAULT_ACTION_TONE } from './audit-log-action-tones'
import { ENTITY_LABELS } from './audit-log-entity-meta'

/** Cột của bảng nhật ký nghiệp vụ, dùng chung màn *Nhật ký nghiệp vụ* và *Nhật ký sản phẩm* (duoc-CR-915). */
export function buildAuditLogColumns(onView: (log: SystemAuditLogItem) => void): DataTableColumn<SystemAuditLogItem>[] {
  return [
    {
      key: 'id',
      header: '#',
      width: 60,
      hideable: false,
      cell: (r) => <span className="text-xs text-muted-foreground font-mono">#{r.id}</span>,
    },
    {
      key: 'at',
      header: 'Thời gian',
      width: 160,
      cell: (r) => (
        <span className="font-medium text-foreground">
          {formatDateTime(r.at) || '—'}
        </span>
      ),
    },
    {
      key: 'by',
      header: 'Người thực hiện',
      width: 170,
      cell: (r) => (
        <div className="flex items-center gap-1.5 font-medium text-foreground">
          <User className="size-3.5 text-muted-foreground shrink-0" />
          <span>{r.by || 'Hệ thống'}</span>
        </div>
      ),
    },
    {
      key: 'action',
      header: 'Hành động',
      width: 120,
      cell: (r) => (
        <Badge
          variant="outline"
          className={ACTION_TONES[r.action] || DEFAULT_ACTION_TONE}
        >
          {r.action_label || r.action}
        </Badge>
      ),
    },
    {
      key: 'entity',
      header: 'Đối tượng',
      width: 170,
      cell: (r) => (
        <div className="flex items-center gap-1">
          <Badge variant="secondary" className="font-mono text-[11px]">
            {ENTITY_LABELS[r.entity] || r.entity}
          </Badge>
          {r.entity_id > 0 && (
            <span className="text-xs text-muted-foreground font-mono">#{r.entity_id}</span>
          )}
        </div>
      ),
    },
    {
      key: 'message',
      header: 'Chi tiết thao tác / Thông điệp',
      width: 300,
      wrap: true,
      cell: (r) => r.message || '—',
    },
    {
      key: 'actions',
      header: 'Chi tiết',
      width: 80,
      hideable: false,
      cell: (r) => (
        <Button
          variant="ghost"
          size="sm"
          className="h-8 w-8 p-0"
          title="Xem chi tiết nhật ký"
          onClick={(e) => {
            e.stopPropagation()
            onView(r)
          }}
        >
          <Eye className="size-4 text-primary" />
        </Button>
      ),
    },
  ]
}
