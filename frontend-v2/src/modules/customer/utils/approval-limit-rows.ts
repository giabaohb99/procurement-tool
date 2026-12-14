import type { SalesApprovalLimit, SalesOrderApprover } from '../types/sales-order'

/** Một dòng bảng Hạn mức duyệt đơn: người duyệt kèm hạn mức hiện tại (`null` = không giới hạn). */
export type ApprovalLimitRow = {
  user_id: number
  name: string
  code: string
  roles: string
  max_amount: number | null
  note: string
  /** Người có dòng hạn mức nhưng không còn quyền duyệt đơn — vẫn hiện để gỡ được dòng cũ. */
  no_longer_approver: boolean
}

/**
 * Ghép danh sách người duyệt chọn được (`pick-options.approvers`) với bảng hạn mức (`/approval-limits`). Người duyệt chưa có
 * dòng hạn mức là không giới hạn; dòng hạn mức của người đã mất quyền duyệt vẫn giữ lại (đánh dấu) để gỡ được.
 */
export function buildApprovalLimitRows(approvers: SalesOrderApprover[], limits: SalesApprovalLimit[]): ApprovalLimitRow[] {
  const limitOf = new Map(limits.map((l) => [l.user_id, l]))
  const rows: ApprovalLimitRow[] = approvers.map((a) => {
    const limit = limitOf.get(a.user_id)
    return {
      user_id: a.user_id,
      name: a.name,
      code: a.code,
      roles: a.roles.map((r) => `${r.role} · ${r.scope_label}`).join('; '),
      max_amount: limit ? limit.max_amount : null,
      note: limit?.note ?? '',
      no_longer_approver: false,
    }
  })
  const seen = new Set(approvers.map((a) => a.user_id))
  for (const l of limits) {
    if (seen.has(l.user_id)) continue
    rows.push({
      user_id: l.user_id,
      name: l.user_name || `Tài khoản #${l.user_id}`,
      code: '',
      roles: '',
      max_amount: l.max_amount,
      note: l.note,
      no_longer_approver: true,
    })
  }
  return rows
}
