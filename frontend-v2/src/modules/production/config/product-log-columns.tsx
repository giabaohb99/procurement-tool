import { ACTION_TONES, DEFAULT_ACTION_TONE } from '@/modules/system/config/audit-log-action-tones'
import { ENTITY_LABELS } from '@/modules/system/config/audit-log-entity-meta'
import type { SystemAuditLogItem } from '@/modules/system/api/audit-log-api'
import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'

/** Cột của màn *Nhật ký sản phẩm* (duoc-CR-915): tổng bề rộng 930px để vừa màn 13 inch không kéo ngang; bấm dòng mở chi tiết nên không có cột nút. */
export const PRODUCT_LOG_COLUMNS: DataTableColumn<SystemAuditLogItem>[] = [
  { key: 'at', header: 'Thời gian', width: 130, wrap: true, cell: (r) => formatDateTime(r.at) || '—' },
  { key: 'by', header: 'Người thực hiện', width: 140, wrap: true, cell: (r) => r.by || 'Hệ thống' },
  {
    key: 'action',
    header: 'Hành động',
    width: 150,
    wrap: true,
    cell: (r) => (
      <Badge variant="outline" className={cn('max-w-full rounded-md text-left whitespace-normal', ACTION_TONES[r.action] || DEFAULT_ACTION_TONE)}>
        {r.action_label || r.action}
      </Badge>
    ),
  },
  {
    key: 'entity',
    header: 'Đối tượng',
    width: 200,
    wrap: true,
    cell: (r) => (
      <>
        <span className="block text-xs text-muted-foreground">{ENTITY_LABELS[r.entity] || r.entity}</span>
        {(r.entity_label || r.entity_id > 0) && (
          <span className="line-clamp-2 font-medium break-words" title={r.entity_label || undefined}>
            {r.entity_label || `#${r.entity_id}`}
          </span>
        )}
      </>
    ),
  },
  {
    key: 'message',
    header: 'Nội dung',
    width: 310,
    wrap: true,
    hideable: false,
    cell: (r) => <span className="line-clamp-3 break-words">{r.message?.trim() || '—'}</span>,
  },
]
