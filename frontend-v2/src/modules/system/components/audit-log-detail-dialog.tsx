import { ExternalLink, User } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { formatDateTime } from '@/shared/utils/format-date'
import type { SystemAuditLogItem } from '../api/audit-log-api'
import { ACTION_TONES, DEFAULT_ACTION_TONE } from '../config/audit-log-action-tones'
import { ENTITY_LABELS, ENTITY_ROUTES } from '../config/audit-log-entity-meta'

interface AuditLogDetailDialogProps {
  /** Dòng đang xem; `null` = đóng. */
  log: SystemAuditLogItem | null
  onClose: () => void
}

/** Hộp chi tiết một dòng nhật ký nghiệp vụ, kèm nút mở bản ghi khi đối tượng có trang riêng. */
export function AuditLogDetailDialog({ log, onClose }: AuditLogDetailDialogProps) {
  const navigate = useNavigate()
  //  Dòng xóa thì bản ghi không còn, mở trang chỉ ra báo lỗi.
  const targetUrl = log && log.entity_id > 0 && log.action !== 'delete' ? ENTITY_ROUTES[log.entity]?.(log.entity_id) : undefined
  return (
    <Dialog open={!!log} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <div className="flex items-center justify-between gap-2 pr-6">
            <DialogTitle className="flex items-center gap-2 text-lg">
              <span>Chi tiết nhật ký thao tác</span>
              <span className="font-mono text-sm text-muted-foreground">#{log?.id}</span>
            </DialogTitle>
            {log && (
              <Badge
                variant="outline"
                className={ACTION_TONES[log.action] || DEFAULT_ACTION_TONE}
              >
                {log.action_label || log.action}
              </Badge>
            )}
          </div>
          <DialogDescription>
            Lịch sử ghi nhận thao tác của người dùng trên hệ thống
          </DialogDescription>
        </DialogHeader>

        {log && (
          <div className="space-y-4 py-2 text-sm">
            <div className="grid grid-cols-2 gap-4 rounded-lg border bg-muted/30 p-3">
              <div>
                <span className="text-xs text-muted-foreground">Thời gian ghi nhận</span>
                <p className="font-medium text-foreground">{formatDateTime(log.at) || '—'}</p>
              </div>
              <div>
                <span className="text-xs text-muted-foreground">Người thực hiện</span>
                <p className="font-medium text-foreground flex items-center gap-1.5">
                  <User className="size-3.5 text-muted-foreground" />
                  {log.by || 'Hệ thống'}
                  {log.by_id && (
                    <span className="text-xs text-muted-foreground font-mono">(#{log.by_id})</span>
                  )}
                </p>
              </div>
              <div>
                <span className="text-xs text-muted-foreground">Đối tượng (Entity)</span>
                <p className="font-medium text-foreground">
                  {ENTITY_LABELS[log.entity] || log.entity}{' '}
                  {log.entity_id > 0 && !log.entity_label && (
                    <span className="font-mono text-muted-foreground">#{log.entity_id}</span>
                  )}
                </p>
                {log.entity_label && <p className="break-words text-foreground">{log.entity_label}</p>}
              </div>
              <div>
                <span className="text-xs text-muted-foreground">Loại hành động</span>
                <p className="font-medium text-foreground">{log.action_label} ({log.action})</p>
              </div>
            </div>

            <div className="space-y-1.5">
              <span className="font-medium text-foreground">Nội dung chi tiết thao tác / Thông điệp:</span>
              <div className="max-h-60 overflow-y-auto rounded-md border bg-slate-950 p-3 font-mono text-xs text-slate-100 dark:bg-slate-900">
                <pre className="whitespace-pre-wrap break-words">{log.message || '— Không có thông điệp phụ —'}</pre>
              </div>
            </div>

            {targetUrl && (
              <div className="flex justify-end pt-2">
                <Button
                  variant="outline"
                  className="gap-2"
                  onClick={() => {
                    onClose()
                    navigate(targetUrl)
                  }}
                >
                  <ExternalLink className="size-4" />
                  Mở trang {ENTITY_LABELS[log.entity] || log.entity} {log.entity_label ? '' : `#${log.entity_id}`}
                </Button>
              </div>
            )}
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
