import { Check, RotateCcw, X } from 'lucide-react'
import { useMemo, useState } from 'react'

import { CHECK_STATUS_CODE, PRODUCTION_CHECK_GROUP_CODE } from '@/shared/constants/statuses'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { formatDateTime } from '@/shared/utils/format-date'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { CheckSuggestionLevel, ProductionOrder, ProductionOrderCheck } from '../types/production-order'
import { checkStatusTone } from '../utils/coordination-tone'
import { summarizeCheckData } from '../utils/check-data'
import { sortFieldOf } from '../utils/sort-field'
import { CoordinationStatusPill } from './coordination-status-pill'

const SUGGESTION_CLASS: Record<CheckSuggestionLevel, string> = {
  ok: 'text-success',
  warn: 'text-warning',
  unknown: 'text-muted-foreground',
}

type PendingDecision = { check: ProductionOrderCheck; status: number }

interface ProductionOrderChecksTabProps {
  order: ProductionOrder
  /** Đơn còn mở và đã được TBP sản xuất duyệt + giao điều phối — chỉ khi đó các bên mới ghi kết quả được. */
  open: boolean
  assigned: boolean
  confirmed: boolean
}

/**
 * Tab *Kiểm duyệt các bên* (7 nhóm) — QT04 bước 2. Mỗi nhóm một dòng theo dòng chảy máy chủ trả (Pháp lý → XLSC → NL/BTP → VTBB →
 * Giá vốn → QLDL → QLSX): quy trình, bên duyệt, kết quả, gợi ý của hệ (chỉ gợi ý, không tự duyệt), ghi chú, dữ liệu nhóm, người
 * kiểm. Nút chỉ hiện ở dòng máy chủ báo người xem là bên phụ trách (`can_edit`), và chỉ sau khi TBP sản xuất duyệt + giao điều phối.
 * *Duyệt* cho ghi chú tùy chọn; *Không đạt* bắt buộc lý do. Đơn đã xác nhận thì chỉ nhóm QLSX còn được ghi Không đạt.
 */
export function ProductionOrderChecksTab({ order, open, assigned, confirmed }: ProductionOrderChecksTabProps) {
  const { run, busy } = useCoordinationAction()
  const [pending, setPending] = useState<PendingDecision | null>(null)
  const checks = order.checks ?? []
  const stageOpen = open && assigned
  const canEdit = stageOpen && checks.some((c) => c.can_edit)

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'check_group_label', header: 'Nhóm kiểm', width: 120, defaultPinned: true, hideable: false },
      { key: 'process', header: 'Quy trình', width: 180, wrap: true },
      { key: 'party', header: 'Bên duyệt', width: 160, wrap: true },
      { key: 'status', header: 'Kết quả', width: 120 },
      { key: 'suggestion', header: 'Gợi ý của hệ thống', width: 300, wrap: true },
      { key: 'note', header: 'Ghi chú', width: 220, wrap: true },
      { key: 'data', header: 'Dữ liệu nhóm', width: 200, wrap: true, compactHidden: true },
      { key: 'checked', header: 'Người kiểm', width: 180, wrap: true },
      ...(canEdit ? [{ key: 'actions', header: 'Thao tác', width: 250, hideable: false, sortable: false }] : []),
    ],
    [canEdit],
  )

  const save = (check: ProductionOrderCheck, status: number, note: string) =>
    run(
      () => productionOrderApi.setCheck(order.id, check.check_group, { status, note }),
      `Đã ghi nhóm ${check.check_group_label}`,
    )

  const renderCell = (key: string, row: ProductionOrderCheck) => {
    switch (key) {
      case 'status':
        return <CoordinationStatusPill label={row.status_label} tone={checkStatusTone(row.status)} />
      case 'suggestion':
        return row.suggestion ? (
          <span className={SUGGESTION_CLASS[row.suggestion.level] ?? 'text-muted-foreground'}>{row.suggestion.text}</span>
        ) : (
          ''
        )
      case 'data':
        return summarizeCheckData(row.data)
      case 'checked':
        return row.checked_by_name ? (
          <span>
            {row.checked_by_name}
            <span className="block text-xs text-muted-foreground">{formatDateTime(row.checked_at)}</span>
          </span>
        ) : (
          ''
        )
      case 'actions': {
        if (!row.can_edit) return ''
        const failAllowed = !confirmed || row.check_group === PRODUCTION_CHECK_GROUP_CODE.QLSX
        return (
          <div className="flex flex-wrap items-center gap-1">
            {row.status !== CHECK_STATUS_CODE.PASSED && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={busy}
                onClick={() => setPending({ check: row, status: CHECK_STATUS_CODE.PASSED })}
              >
                <Check />
                Duyệt
              </Button>
            )}
            {row.status !== CHECK_STATUS_CODE.FAILED && failAllowed && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={busy}
                onClick={() => setPending({ check: row, status: CHECK_STATUS_CODE.FAILED })}
              >
                <X />
                Không đạt
              </Button>
            )}
            {row.status !== CHECK_STATUS_CODE.PENDING && (
              <Button
                type="button"
                size="sm"
                variant="ghost"
                disabled={busy}
                onClick={() => void save(row, CHECK_STATUS_CODE.PENDING, row.note)}
              >
                <RotateCcw />
                Chưa kiểm
              </Button>
            )}
          </div>
        )
      }
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  const failing = pending?.status === CHECK_STATUS_CODE.FAILED
  return (
    <>
      <LinesTable
        columns={columns}
        rows={checks}
        storageKey="production.production-order-checks"
        rowKey={(row) => row.id}
        renderCell={renderCell}
        getSortValue={(key, row) => (key === 'status' ? row.status : key === 'check_group_label' ? row.check_group : sortFieldOf(row, key))}
        title={`Kiểm duyệt các bên (${order.checks_passed}/${order.checks_total || checks.length} nhóm đã Duyệt)`}
        actions={
          !assigned && open ? (
            <span className="text-xs text-muted-foreground">Mở sau khi TBP sản xuất duyệt và giao điều phối</span>
          ) : undefined
        }
        emptyMessage="Đơn chưa có bảng kiểm."
      />
      {pending && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setPending(null)}
          title={`${failing ? 'Không đạt' : 'Duyệt'} nhóm ${pending.check.check_group_label}`}
          description={
            failing
              ? 'Ghi rõ vì sao nhóm này chưa đạt — Kinh doanh và QLSX đọc lại lý do này.'
              : 'Ghi chú tùy chọn (vd số phiếu duyệt giá, giấy tờ đã kiểm).'
          }
          label={failing ? 'Lý do' : 'Ghi chú'}
          confirmText={failing ? 'Ghi Không đạt' : 'Duyệt nhóm'}
          destructive={failing}
          optional={!failing}
          maxLength={500}
          pending={busy}
          onConfirm={(note) => {
            void save(pending.check, pending.status, note).then((saved) => {
              if (saved) setPending(null)
            })
          }}
        />
      )}
    </>
  )
}
