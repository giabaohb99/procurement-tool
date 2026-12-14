import type { ReactNode } from 'react'

import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'

interface RecordSidePanelProps {
  /** Entity khai ở `core/comment_registry` (Trao đổi) và là entity ghi nhật ký (Lịch sử). */
  entity: string
  entityId: number
  /** Khối riêng của màn, đặt giữa Trao đổi và Lịch sử thao tác (vd Lịch sử trạng thái của trang sản phẩm). Tự dựng Card. */
  beforeHistory?: ReactNode
}

/**
 * Cột phải của trang chi tiết danh mục Sản xuất — quy ước UX-02 của sổ `/ui`: **Trao đổi** rồi **Lịch sử thao tác**.
 * `AuditTimeline` tự dựng Card, đừng bọc thêm.
 */
export function RecordSidePanel({ entity, entityId, beforeHistory }: RecordSidePanelProps) {
  return (
    <>
      <DocumentComments entity={entity} entityId={entityId} />
      {beforeHistory}
      <AuditTimeline entity={entity} entityId={entityId} />
    </>
  )
}
