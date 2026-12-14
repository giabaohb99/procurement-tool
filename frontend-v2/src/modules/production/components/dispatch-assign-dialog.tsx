import { useMemo, useState } from 'react'

import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useCoordinatorOptions } from '../hooks/use-production-orders'
import type { ProductionOrder } from '../types/production-order'
import { buildInitialPicks, findUnassignedLines, toAssignments } from '../utils/dispatch-actions'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

interface DispatchAssignDialogProps {
  order: ProductionOrder
  /** `approve` = duyệt đơn kèm giao chuyên viên điều phối (có ghi chú); `reassign` = đổi người sau khi đã duyệt. */
  mode: 'approve' | 'reassign'
  /** Người xem chỉ có quyền Admin sản xuất — duyệt THAY Trưởng bộ phận sản xuất, tiêu đề và nút ghi rõ. */
  onBehalf?: boolean
  onClose: () => void
}

/**
 * Popup *Duyệt và giao chuyên viên điều phối* (luồng duyệt một vòng, 11/12/2026) — cũng dùng cho *Đổi chuyên viên điều phối*. Mỗi
 * dòng hàng một ô chọn CÓ TÌM KIẾM (sổ `/ui` UX-03), điền sẵn người máy chủ đã tự gán theo bảng phân công, không có thì CVSX phụ
 * trách NCC của dòng; nút xác nhận khóa khi còn dòng trống (máy chủ cũng trả 422). Đóng theo C-01: chỉ Hủy / X, sửa dở thì hỏi.
 */
export function DispatchAssignDialog({ order, mode, onBehalf = false, onClose }: DispatchAssignDialogProps) {
  const lines = useMemo(() => order.lines ?? [], [order.lines])
  const { run, busy } = useCoordinationAction()
  const { data: people, isLoading } = useCoordinatorOptions()
  const initial = useMemo(() => buildInitialPicks(lines), [lines])
  const [picks, setPicks] = useState<Record<number, number>>(initial)
  const [note, setNote] = useState('')
  const approving = mode === 'approve'

  //  Người đang được gán đã nghỉ / mất vai trò thì không còn trong danh sách chọn — vẫn hiện tên để ô không trống trơn.
  const options = useMemo<SearchSelectOption[]>(() => {
    const out = new Map<string, SearchSelectOption>()
    for (const p of people ?? []) out.set(String(p.id), { value: String(p.id), label: p.name || p.code, hint: p.code })
    for (const line of lines) {
      const id = line.coordinator_employee_id ?? 0
      if (id > 0 && !out.has(String(id))) out.set(String(id), { value: String(id), label: line.coordinator_name || `Nhân sự ${id}` })
      const suggested = line.suggested_coordinator_id ?? 0
      if (suggested > 0 && !out.has(String(suggested))) out.set(String(suggested), { value: String(suggested), label: `Nhân sự ${suggested}` })
    }
    return [...out.values()]
  }, [people, lines])

  const missing = findUnassignedLines(lines, picks)
  const changed = lines.some((line) => (picks[line.id] ?? 0) !== (initial[line.id] ?? 0))
  const dirty = changed || note.trim() !== ''

  const submit = async () => {
    if (missing.length > 0) return
    const assignments = toAssignments(lines, picks)
    const saved = approving
      ? await run(
          () => productionOrderApi.approveDispatch(order.id, note.trim(), assignments),
          onBehalf ? 'Đã duyệt thay TBP sản xuất và giao điều phối' : 'Đã duyệt và giao chuyên viên điều phối',
        )
      : await run(() => productionOrderApi.reassignCoordinators(order.id, assignments), 'Đã đổi chuyên viên điều phối')
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={
        approving
          ? onBehalf
            ? 'Duyệt thay TBP sản xuất và giao chuyên viên điều phối'
            : 'Duyệt và giao chuyên viên điều phối'
          : 'Đổi chuyên viên điều phối'
      }
      description={`${order.code} · ${lines.length} dòng hàng. Mỗi dòng cần một chuyên viên điều phối.`}
      className="sm:max-w-3xl"
      dirty={dirty}
      pending={busy}
      confirmText={approving ? (onBehalf ? 'Duyệt thay TBP sản xuất' : 'Duyệt và giao') : 'Lưu chuyên viên'}
      confirmDisabled={missing.length > 0 || lines.length === 0 || (!approving && !changed)}
      onConfirm={() => void submit()}
    >
      <div className="overflow-x-auto rounded-lg border">
        <table className="w-full min-w-[640px] text-sm">
          <thead className="bg-row-head text-row-head-foreground">
            <tr className="text-left">
              <th className="w-10 px-2.5 py-2 font-semibold">#</th>
              <th className="px-2.5 py-2 font-semibold">Mã hàng</th>
              <th className="px-2.5 py-2 font-semibold">Tên hàng</th>
              <th className="px-2.5 py-2 font-semibold">NCC thực tế / đề xuất</th>
              <th className="w-60 px-2.5 py-2 font-semibold">
                <span className="inline-flex items-center gap-1">
                  Chuyên viên điều phối
                  <RequiredMark hint="Bắt buộc chọn" />
                </span>
              </th>
            </tr>
          </thead>
          <tbody>
            {lines.length === 0 && (
              <tr>
                <td colSpan={5} className="px-2.5 py-4 text-center text-muted-foreground">
                  Đơn chưa có dòng hàng.
                </td>
              </tr>
            )}
            {lines.map((line) => {
              const supplier = line.actual_supplier_name || line.sales?.proposed_supplier_name || ''
              return (
                <tr key={line.id} className="border-t align-top">
                  <td className="px-2.5 py-2 tabular-nums">{line.line_no}</td>
                  <td className="px-2.5 py-2 font-medium">{line.product_code}</td>
                  <td className="px-2.5 py-2">{line.product_name}</td>
                  <td className="px-2.5 py-2">
                    {supplier}
                    {line.actual_supplier_name ? '' : supplier ? <span className="block text-xs text-muted-foreground">Đề xuất của Kinh doanh</span> : ''}
                  </td>
                  <td className="px-2.5 py-1.5">
                    <SearchSelect
                      ariaLabel={`Chuyên viên điều phối dòng ${line.product_code}`}
                      size="sm"
                      wrap
                      value={picks[line.id] > 0 ? String(picks[line.id]) : ''}
                      options={options}
                      placeholder={isLoading ? 'Đang tải…' : 'Chọn chuyên viên…'}
                      searchPlaceholder="Tìm tên hoặc mã nhân viên…"
                      emptyMessage="Không có nhân sự khớp"
                      onChange={(value) => setPicks((prev) => ({ ...prev, [line.id]: Number(value) || 0 }))}
                    />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      {missing.length > 0 && (
        <p className="text-sm text-destructive" role="alert">
          Còn {missing.length} dòng chưa có chuyên viên điều phối: {missing.map((l) => l.product_code).join(', ')}
        </p>
      )}
      {approving && (
        <CoordinationField label="Ghi chú duyệt" htmlFor="dispatch-assign-note">
          <Textarea
            id="dispatch-assign-note"
            rows={2}
            maxLength={500}
            value={note}
            placeholder="Tùy chọn"
            onChange={(e) => setNote(e.target.value)}
          />
        </CoordinationField>
      )}
    </CoordinationDialog>
  )
}
