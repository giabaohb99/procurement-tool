import { History } from 'lucide-react'

import { AuditTimeline } from '@/shared/audit'
import { formatDate } from '@/shared/utils/format-date'

import { isMock } from '../api/data-source'
import { CardEmpty, LazyCard } from './lazy-card'
import type { SharedCardTarget } from './shared-comments-card'

export interface MockAuditEntry {
  at: string
  by_name: string
  text: string
}

/**
 * Thẻ *Lịch sử thao tác* dùng chung. Nối máy chủ thì dùng `AuditTimeline` của hệ (đường chung theo loại chứng
 * từ, hợp đồng 8.4); dữ liệu mẫu thì trang tự đưa các dòng nhật ký vào `mockEntries`, mới nhất trước.
 */
export function SharedAuditCard({ entity, entityId, area, mockEntries = [] }: SharedCardTarget & { mockEntries?: MockAuditEntry[] }) {
  if (!isMock(area)) return <AuditTimeline entity={entity} entityId={entityId} showMessage dense />
  const rows = [...mockEntries].sort((a, b) => b.at.localeCompare(a.at))
  return (
    <LazyCard title="Lịch sử thao tác" icon={History} count={rows.length}>
      {() =>
        rows.length ? (
          <ol className="space-y-1.5 text-sm">
            {rows.map((row, i) => (
              <li key={i} className="flex gap-3">
                <span className="w-24 shrink-0 tabular-nums text-muted-foreground">{formatDate(row.at)}</span>
                <span className="min-w-0 flex-1">
                  <span className="font-medium">{row.by_name}</span> {row.text}
                </span>
              </li>
            ))}
          </ol>
        ) : (
          <CardEmpty>Chưa có thao tác nào.</CardEmpty>
        )
      }
    </LazyCard>
  )
}
