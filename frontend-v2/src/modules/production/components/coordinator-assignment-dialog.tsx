import { useMemo, useState } from 'react'
import type { FieldErrors } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { notifyInvalidForm } from '@/shared/crud/form-invalid-toast'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { productionBoardApi } from '../api/production-board-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useCoordinatorOptions } from '../hooks/use-production-orders'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import type { CoordinatorAssignment } from '../types/production-board'
import {
  ASSIGNMENT_NOTE_MAX,
  isAssignmentFormDirty,
  toAssignmentForm,
  toAssignmentInput,
  validateAssignmentForm,
  type AssignmentForm,
} from '../utils/production-board'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

interface CoordinatorAssignmentDialogProps {
  /** Dòng đang sửa; `null` = thêm mới. */
  row: CoordinatorAssignment | null
  /** NCC đã có phân công — bỏ khỏi ô chọn khi thêm mới (lưu đè sẽ âm thầm thay người của dòng cũ). */
  takenSupplierIds: ReadonlySet<number>
  onClose: () => void
}

/** Thêm `known` (người / phòng đang gán mà danh mục không còn trả) vào đầu danh sách để ô không trống trơn. */
function withKnown(options: SearchSelectOption[], known: { id: number; name: string }[]): SearchSelectOption[] {
  const out = new Map(options.map((o) => [o.value, o]))
  for (const k of known) if (k.id > 0 && !out.has(String(k.id))) out.set(String(k.id), { value: String(k.id), label: k.name || `#${k.id}` })
  return [...out.values()]
}

/**
 * Popup **Thêm / Sửa phân công chuyên viên điều phối** của một NCC gia công (sổ `/ui` C-01: chỉ đóng bằng Hủy / X, sửa dở thì hỏi).
 * NCC, người chính, người dự phòng, phòng phụ trách đều là danh mục động nên dùng ô chọn CÓ TÌM (UX-03). Phòng bỏ trống = máy chủ
 * lấy phòng của người chính. Bấm Lưu mà còn ô sai thì báo nổi giữa đầu trang (C-10).
 */
export function CoordinatorAssignmentDialog({ row, takenSupplierIds, onClose }: CoordinatorAssignmentDialogProps) {
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const initial = useMemo(() => toAssignmentForm(row), [row])
  const [form, setForm] = useState<AssignmentForm>(initial)
  const [error, setError] = useState('')
  const editing = row !== null

  const { options: supplierAll, isLoading: suppliersLoading } = useSupplierOptions()
  const { data: people, isLoading: peopleLoading } = useCoordinatorOptions(can('production_order', 'read'))
  const { data: departments } = useDepartments({ page_size: 500 }, { enabled: can('department', 'read') })

  const supplierOptions = useMemo(
    () => supplierAll.filter((o) => !takenSupplierIds.has(Number(o.value))),
    [supplierAll, takenSupplierIds],
  )
  const peopleOptions = useMemo(
    () =>
      withKnown(
        (people ?? []).map((p) => ({ value: String(p.id), label: p.name || p.code, hint: p.code })),
        row
          ? [
              { id: row.employee_id, name: row.employee_name },
              { id: row.backup_employee_id, name: row.backup_employee_name },
            ]
          : [],
      ),
    [people, row],
  )
  const departmentOptions = useMemo(
    () =>
      withKnown(
        (departments?.items ?? []).map((d) => ({ value: String(d.id), label: d.name, hint: d.code })),
        row ? [{ id: row.department_id, name: row.department_name }] : [],
      ),
    [departments, row],
  )

  const set = <K extends keyof AssignmentForm>(key: K, value: AssignmentForm[K]) => {
    setForm((prev) => ({ ...prev, [key]: value }))
    setError('')
  }
  const dirty = isAssignmentFormDirty(initial, form)

  const submit = async () => {
    const message = validateAssignmentForm(form)
    if (message) {
      setError(message)
      notifyInvalidForm({ form: { type: 'validate', message } } as FieldErrors)
      return
    }
    const saved = await run(() => productionBoardApi.saveAssignment(form.supplierId, toAssignmentInput(form)), 'Đã lưu phân công')
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={editing ? 'Sửa phân công chuyên viên điều phối' : 'Thêm phân công chuyên viên điều phối'}
      description="Đơn Kinh doanh gửi sang tự gán chuyên viên của NCC gia công trên dòng theo bảng này."
      className="sm:max-w-xl"
      dirty={dirty}
      pending={busy}
      confirmText="Lưu"
      confirmDisabled={!dirty}
      onConfirm={() => void submit()}
    >
      <CoordinationField label="NCC gia công" htmlFor="assignment-supplier" required={!editing}>
        {editing ? (
          <ReadOnlyValue>{[row.supplier_code, row.supplier_name].filter(Boolean).join(' — ')}</ReadOnlyValue>
        ) : (
          <SearchSelect
            id="assignment-supplier"
            value={form.supplierId > 0 ? String(form.supplierId) : ''}
            options={supplierOptions}
            placeholder={suppliersLoading ? 'Đang tải…' : 'Chọn NCC…'}
            searchPlaceholder="Tìm mã hoặc tên NCC…"
            emptyMessage="Không có NCC khớp (NCC đã có phân công thì sửa dòng đó)"
            onChange={(v) => set('supplierId', Number(v) || 0)}
          />
        )}
      </CoordinationField>
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="Chuyên viên chính" htmlFor="assignment-employee" required>
          <SearchSelect
            id="assignment-employee"
            value={form.employeeId > 0 ? String(form.employeeId) : ''}
            options={peopleOptions}
            placeholder={peopleLoading ? 'Đang tải…' : 'Chọn chuyên viên…'}
            searchPlaceholder="Tìm tên hoặc mã nhân viên…"
            emptyMessage="Không có nhân sự khớp"
            onChange={(v) => set('employeeId', Number(v) || 0)}
          />
        </CoordinationField>
        <CoordinationField label="Chuyên viên dự phòng" htmlFor="assignment-backup">
          <SearchSelect
            id="assignment-backup"
            clearable
            value={form.backupId > 0 ? String(form.backupId) : ''}
            options={peopleOptions}
            placeholder="Không có"
            searchPlaceholder="Tìm tên hoặc mã nhân viên…"
            emptyMessage="Không có nhân sự khớp"
            onChange={(v) => set('backupId', Number(v) || 0)}
          />
        </CoordinationField>
      </div>
      <CoordinationField label="Phòng phụ trách" htmlFor="assignment-department">
        <SearchSelect
          id="assignment-department"
          clearable
          value={form.departmentId > 0 ? String(form.departmentId) : ''}
          options={departmentOptions}
          placeholder="Bỏ trống = phòng của người chính"
          searchPlaceholder="Tìm phòng ban…"
          emptyMessage="Không có phòng ban khớp"
          onChange={(v) => set('departmentId', Number(v) || 0)}
        />
      </CoordinationField>
      <CoordinationField label="Ghi chú" htmlFor="assignment-note">
        <Textarea
          id="assignment-note"
          rows={2}
          maxLength={ASSIGNMENT_NOTE_MAX}
          value={form.note}
          placeholder="Tùy chọn"
          onChange={(e) => set('note', e.target.value)}
        />
      </CoordinationField>
      <div className="flex items-center gap-2">
        <Switch id="assignment-active" checked={form.isActive} onCheckedChange={(v) => set('isActive', v)} />
        <label htmlFor="assignment-active" className="text-sm">
          Đang dùng (tắt thì đơn mới không tự gán theo dòng này)
        </label>
      </div>
      {error && (
        <p className="text-sm text-destructive" role="alert">
          {error}
        </p>
      )}
    </CoordinationDialog>
  )
}
