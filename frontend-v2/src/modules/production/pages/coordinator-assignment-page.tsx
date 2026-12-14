import { Pencil, Plus, Search, Trash2, Wand2 } from 'lucide-react'
import { useCallback, useMemo, useState } from 'react'
import { toast } from 'sonner'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatDate } from '@/shared/utils/format-date'
import { sortRowsByCell, type CellGetters } from '@/shared/utils/sort-rows-by-cell'
import { productionBoardApi } from '../api/production-board-api'
import { CoordinatorAssignmentDialog } from '../components/coordinator-assignment-dialog'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useCoordinatorAssignments } from '../hooks/use-production-board'
import type { CoordinatorAssignment } from '../types/production-board'
import { filterAssignments } from '../utils/production-board'

/** Giá trị xếp của từng cột — ĐÚNG giá trị ô đang hiện (luật xếp cột §8). */
const SORT_GETTERS: CellGetters<CoordinatorAssignment> = {
  supplier: (r) => r.supplier_code || r.supplier_name || null,
  supplier_name: (r) => r.supplier_name || null,
  employee_name: (r) => r.employee_name || null,
  backup_employee_name: (r) => r.backup_employee_name || null,
  department_name: (r) => r.department_name || null,
  open_lines: (r) => r.open_lines,
  is_active: (r) => (r.is_active ? 'Đang dùng' : 'Tạm ngưng'),
  note: (r) => r.note || null,
  updated_at: (r) => r.updated_at,
}

/**
 * **Phân công chuyên viên điều phối** (người chủ chốt 11/12/2026, mục menu riêng): mỗi NCC gia công một người chính, một người
 * dự phòng và phòng phụ trách; đơn Kinh doanh gửi sang tự gán theo bảng này. Xem bằng `production_dispatch.read`; máy chủ báo
 * `can_edit` cho Trưởng bộ phận sản xuất / Admin sản xuất — mới có Thêm · Sửa · Xóa · Tạo phân công tự động. Bảng nhỏ, nạp hết,
 * lọc và xếp tại trình duyệt.
 */
export function CoordinatorAssignmentPage() {
  const { data, isLoading, isError } = useCoordinatorAssignments()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const { run, busy } = useCoordinationAction()
  const [editing, setEditing] = useState<CoordinatorAssignment | null | undefined>(undefined)

  const canEdit = data?.can_edit ?? false
  const items = useMemo(() => data?.items ?? [], [data])
  const rows = useMemo(
    () => (data ? sortRowsByCell(filterAssignments(items, debouncedValue), sortBy, sortDir, SORT_GETTERS) : undefined),
    [data, items, debouncedValue, sortBy, sortDir],
  )
  const takenSupplierIds = useMemo(() => new Set(items.map((r) => r.supplier_id)), [items])

  const remove = useCallback(
    async (row: CoordinatorAssignment) => {
      const ok = await confirm({
        title: 'Xóa phân công',
        message: `Xóa phân công của NCC ${row.supplier_code || row.supplier_name}? Đơn mới của NCC này sẽ không tự gán chuyên viên nữa; dòng đơn đã gán giữ nguyên.`,
        confirmLabel: 'Xóa',
      })
      if (ok) await run(() => productionBoardApi.deleteAssignment(row.supplier_id), 'Đã xóa phân công')
    },
    [run],
  )

  const autoAssign = async () => {
    const result = await run(() => productionBoardApi.autoAssign())
    if (!result) return
    const made = result.created ?? []
    if (made.length > 0) toast.success(`Đã tạo ${made.length} dòng phân công: ${made.join(', ')}`)
    else toast.info('Không có NCC nào mới để tạo — mọi NCC đã có CVSX phụ trách đều đã có phân công.')
  }

  const columns = useMemo<DataTableColumn<CoordinatorAssignment>[]>(
    () => [
      {
        key: 'supplier',
        header: 'Mã NCC',
        width: 110,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => <span className="font-medium">{r.supplier_code}</span>,
      },
      { key: 'supplier_name', header: 'NCC gia công', width: 240, wrap: true, sortable: true, cell: (r) => r.supplier_name },
      { key: 'employee_name', header: 'Chuyên viên chính', width: 180, wrap: true, sortable: true, cell: (r) => r.employee_name },
      {
        key: 'backup_employee_name',
        header: 'Chuyên viên dự phòng',
        width: 180,
        wrap: true,
        sortable: true,
        cell: (r) => r.backup_employee_name,
      },
      { key: 'department_name', header: 'Phòng phụ trách', width: 180, wrap: true, sortable: true, cell: (r) => r.department_name },
      {
        key: 'open_lines',
        header: 'Dòng đơn đang mở',
        width: 130,
        align: 'right',
        sortable: true,
        cell: (r) => <span className="tabular-nums">{r.open_lines}</span>,
      },
      {
        key: 'is_active',
        header: 'Tình trạng',
        width: 110,
        sortable: true,
        cell: (r) =>
          r.is_active ? <span className="text-success">Đang dùng</span> : <span className="text-muted-foreground">Tạm ngưng</span>,
      },
      { key: 'note', header: 'Ghi chú', width: 220, wrap: true, sortable: true, cell: (r) => r.note },
      {
        key: 'updated_at',
        header: 'Cập nhật',
        width: 110,
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatDate(r.updated_at)}</span>,
      },
      ...(canEdit
        ? [
            {
              key: 'actions',
              header: 'Thao tác',
              width: 100,
              hideable: false,
              sortable: false,
              stickyRight: true,
              cell: (r: CoordinatorAssignment) => (
                <div className="flex gap-1" onClick={(e) => e.stopPropagation()}>
                  <Button type="button" size="icon-sm" variant="ghost" aria-label={`Sửa phân công ${r.supplier_code}`} onClick={() => setEditing(r)}>
                    <Pencil />
                  </Button>
                  <Button
                    type="button"
                    size="icon-sm"
                    variant="ghost"
                    className="text-destructive hover:text-destructive"
                    aria-label={`Xóa phân công ${r.supplier_code}`}
                    disabled={busy}
                    onClick={() => void remove(r)}
                  >
                    <Trash2 />
                  </Button>
                </div>
              ),
            } satisfies DataTableColumn<CoordinatorAssignment>,
          ]
        : []),
    ],
    [canEdit, busy, remove],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Phân công chuyên viên điều phối"
        description="Mỗi NCC gia công một chuyên viên chính và một người dự phòng; đơn Kinh doanh gửi sang tự gán theo bảng này."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={rows}
          getRowId={(r) => r.id}
          onRowClick={canEdit ? (r) => setEditing(r) : undefined}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            debouncedValue.trim()
              ? 'Không có phân công nào khớp từ khóa.'
              : canEdit
                ? 'Chưa có phân công nào. Bấm Tạo phân công tự động để lấy từ CVSX phụ trách của NCC, hoặc Thêm phân công.'
                : 'Chưa có phân công nào.'
          }
          storageKey="production.coordinator-assignments"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          toolbar={
            <div className="relative w-full max-w-xs">
              <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                className="h-9 pl-9 text-xs"
                aria-label="Tìm kiếm"
                placeholder="Tìm NCC, chuyên viên, phòng…"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
              />
            </div>
          }
          toolbarEnd={
            canEdit ? (
              <>
                <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => void autoAssign()}>
                  <Wand2 />
                  Tạo phân công tự động
                </Button>
                <Button type="button" size="sm" onClick={() => setEditing(null)}>
                  <Plus />
                  Thêm phân công
                </Button>
              </>
            ) : undefined
          }
        />
      </Card>
      {editing !== undefined && (
        <CoordinatorAssignmentDialog
          key={editing?.id ?? 'new'}
          row={editing}
          takenSupplierIds={takenSupplierIds}
          onClose={() => setEditing(undefined)}
        />
      )}
    </PageContainer>
  )
}
