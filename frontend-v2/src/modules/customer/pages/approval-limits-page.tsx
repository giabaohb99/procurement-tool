import { useCallback, useMemo, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Pencil, Save, Trash2, X } from 'lucide-react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatMoney } from '@/shared/utils/format-money'
import { salesOrderApi } from '../api/sales-order-api'
import { useApprovalLimits, useSalesOrderPickOptions } from '../hooks/use-sales-orders'
import { buildApprovalLimitRows, type ApprovalLimitRow } from '../utils/approval-limit-rows'

type Editing = { userId: number; amount: number; note: string }

/**
 * Hạn mức duyệt đơn hàng theo người duyệt (chốt 07/12/2026): người duyệt có hạn mức thì không duyệt được đơn lớn hơn;
 * không khai là không giới hạn. Xem bằng `sales_order.approve` hoặc `setting.read`; sửa / bỏ bằng `setting.write`.
 */
export function ApprovalLimitsPage() {
  const qc = useQueryClient()
  const { can } = usePermission()
  const canEdit = can('setting', 'write')
  const { data: pick, isLoading: pickLoading } = useSalesOrderPickOptions(can('sales_order', 'read'))
  const { data: limits, isLoading, isError } = useApprovalLimits()
  const rows = useMemo(
    () => (limits ? buildApprovalLimitRows(pick?.approvers ?? [], limits) : undefined),
    [limits, pick?.approvers],
  )

  const [editing, setEditing] = useState<Editing | null>(null)
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)

  const guard = useCallback(
    async (work: () => Promise<void>) => {
      if (busyRef.current) return
      busyRef.current = true
      setBusy(true)
      try {
        await work()
        void qc.invalidateQueries({ queryKey: queryKeys.crm.approvalLimits() })
        void qc.invalidateQueries({ queryKey: queryKeys.crm.orderPickOptions() })
      } catch {
        //  Câu lỗi của máy chủ đã được lớp gọi API báo.
      } finally {
        busyRef.current = false
        setBusy(false)
      }
    },
    [qc],
  )

  const save = useCallback(
    (value: Editing) =>
      guard(async () => {
        await salesOrderApi.setApprovalLimit({ user_id: value.userId, max_amount: value.amount, note: value.note.trim() })
        toast.success('Đã lưu hạn mức')
        setEditing(null)
      }),
    [guard],
  )

  const remove = useCallback(
    async (row: ApprovalLimitRow) => {
      const ok = await confirm({
        title: 'Bỏ hạn mức',
        message: `Bỏ hạn mức của ${row.name}? Người này sẽ duyệt được đơn mọi giá trị.`,
        confirmLabel: 'Bỏ hạn mức',
        tone: 'danger',
      })
      if (!ok) return
      await guard(async () => {
        await salesOrderApi.removeApprovalLimit(row.user_id)
        toast.success('Đã bỏ hạn mức')
      })
    },
    [guard],
  )

  const columns = useMemo<DataTableColumn<ApprovalLimitRow>[]>(
    () => [
      {
        key: 'name',
        header: 'Người duyệt',
        width: 220,
        hideable: false,
        cell: (r) => (
          <span className="flex min-w-0 flex-col">
            <span className="truncate font-medium">{r.name}</span>
            {r.code && <span className="text-xs text-muted-foreground">{r.code}</span>}
          </span>
        ),
      },
      {
        key: 'roles',
        header: 'Vai trò',
        width: 260,
        wrap: true,
        cell: (r) =>
          r.no_longer_approver ? <Badge variant="outline">Không còn quyền duyệt đơn</Badge> : <span className="text-sm">{r.roles}</span>,
      },
      {
        key: 'max_amount',
        header: 'Hạn mức hiện tại',
        width: 190,
        align: 'right',
        cell: (r) =>
          editing?.userId === r.user_id ? (
            <span onClick={(e) => e.stopPropagation()}>
              <NumberInput
                aria-label={`Hạn mức của ${r.name}`}
                className="text-right"
                decimals={false}
                value={editing.amount}
                onChange={(v) => setEditing((cur) => (cur ? { ...cur, amount: v } : cur))}
              />
            </span>
          ) : r.max_amount === null ? (
            <span className="text-muted-foreground">Không giới hạn</span>
          ) : (
            <span className="font-medium tabular-nums">{formatMoney(r.max_amount) || '0'}</span>
          ),
      },
      {
        key: 'note',
        header: 'Ghi chú',
        width: 240,
        cell: (r) =>
          editing?.userId === r.user_id ? (
            <span onClick={(e) => e.stopPropagation()}>
              <Input
                aria-label={`Ghi chú hạn mức của ${r.name}`}
                maxLength={500}
                value={editing.note}
                onChange={(e) => setEditing((cur) => (cur ? { ...cur, note: e.target.value } : cur))}
              />
            </span>
          ) : (
            r.note
          ),
      },
      ...(canEdit
        ? [
            {
              key: 'actions',
              header: 'Thao tác',
              width: 230,
              hideable: false,
              cell: (r: ApprovalLimitRow) => (
                <span className="flex flex-wrap gap-1" onClick={(e) => e.stopPropagation()}>
                  {editing?.userId === r.user_id ? (
                    <>
                      <Button type="button" size="sm" disabled={busy} onClick={() => void save(editing)}>
                        <Save />
                        Lưu
                      </Button>
                      <Button type="button" size="sm" variant="ghost" disabled={busy} onClick={() => setEditing(null)}>
                        <X />
                        Thôi
                      </Button>
                    </>
                  ) : (
                    <>
                      {!r.no_longer_approver && (
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={busy}
                          onClick={() => setEditing({ userId: r.user_id, amount: r.max_amount ?? 0, note: r.note })}
                        >
                          <Pencil />
                          {r.max_amount === null ? 'Đặt hạn mức' : 'Sửa'}
                        </Button>
                      )}
                      {r.max_amount !== null && (
                        <Button type="button" size="sm" variant="ghost" disabled={busy} onClick={() => void remove(r)}>
                          <Trash2 />
                          Bỏ hạn mức
                        </Button>
                      )}
                    </>
                  )}
                </span>
              ),
            },
          ]
        : []),
    ],
    [editing, busy, canEdit, save, remove],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Hạn mức duyệt đơn"
        description="Người duyệt có hạn mức thì không duyệt được đơn lớn hơn. Không khai hạn mức = không giới hạn."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={rows}
          getRowId={(r) => r.user_id}
          isLoading={isLoading || pickLoading}
          isError={isError}
          idColumn={false}
          emptyMessage="Chưa có người nào giữ quyền duyệt đơn hàng."
          storageKey="customer.approval-limits"
        />
        {!canEdit && (
          <p className="mt-3 text-xs text-muted-foreground">Chỉ người có quyền sửa Cấu hình mới đặt / bỏ hạn mức được.</p>
        )}
      </Card>
    </PageContainer>
  )
}
