import { ChevronDown, Settings2 } from 'lucide-react'
import { useState } from 'react'

import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { useEmployees } from '@/modules/hr/hooks/use-employees'
import { useRoles } from '@/modules/hr/hooks/use-roles'
import { Button } from '@/shared/ui/button'
import { DepartmentMultiSelect } from '@/shared/ui/department-multi-select'
import { EmployeeMultiSelect } from '@/shared/ui/employee-multi-select'
import { Input } from '@/shared/ui/input'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { Label } from '@/shared/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { approverFieldsOf } from '../config/condition-fields'
import {
  danhSachId,
  ghepId,
  refAfterKindChange,
  visibleApproverKinds,
} from '../helpers/approver-ref'
import { useApprovalOptions } from '../hooks/use-approvals'
import { APPROVER_KIND, MULTI_MODE, type ApprovalNode } from '../types/approval'
import { ApprovalNodeAdvanced } from './approval-node-advanced'
import { PermissionApproversHint } from './permission-approvers-hint'

interface ApprovalNodeFormProps {
  /** Bỏ trống = thêm bước mới. */
  node?: ApprovalNode
  /** Loại chứng từ của luồng — quyết định ô nào đem ra rẽ nhánh được. */
  entity: string
  suggestedSeq: number
  isPending?: boolean
  onSubmit: (values: Partial<ApprovalNode>) => void
  onCancel: () => void
}

/** Ô "Người duyệt" cần điền gì, theo từng cách chọn. */
const SUGGESTION_REF: Record<number, string> = {
  [APPROVER_KIND.role]: 'Mã vai trò, ngăn bằng dấu phẩy: dept_head,pur_manager',
  [APPROVER_KIND.levelUp]: 'Số cấp cần lên, ví dụ: 2',
  [APPROVER_KIND.field]: 'Tên ô trên phiếu, ví dụ: signer_employee_id',
}

/**
 * Khai MỘT BƯỚC duyệt.
 *
 * Mặc định chỉ hỏi **ba câu**: bước tên gì, ai duyệt, nhiều người thì tính sao.
 * Chín trên mười bước chỉ cần đúng ba câu đó. Mọi thứ còn lại — trùng người,
 * hạn duyệt, không tìm được ai, rẽ nhánh — nằm sau nút "Tùy chỉnh thêm".
 *
 * Bản trước bày cả mười ô cùng lúc. Người khai luồng phải đọc hết mười ô để
 * biết mình không cần đụng tám trong số đó, và mỗi ô không hiểu là một lần họ
 * dừng lại đi hỏi.
 */
export function ApprovalNodeForm({
  node,
  entity,
  suggestedSeq,
  isPending,
  onSubmit,
  onCancel,
}: ApprovalNodeFormProps) {
  const { data: options } = useApprovalOptions()
  const { data: employeePage } = useEmployees({ page_size: 1000, is_active: true })
  //  Cả danh sách phòng ban của mọi pháp nhân: luồng có thể trỏ sang phòng của
  //  pháp nhân khác (Nhân sự tập đoàn duyệt phép cho công ty con chẳng hạn).
  const { data: departmentPage } = useDepartments({ page_size: 1000 })
  //  Vai trò để chọn khi giao duyệt "theo vai trò" — chính danh sách vai trò
  //  tạo ở màn Phân quyền tài khoản (/system/permissions).
  const { data: roles } = useRoles()
  const [advancedOpen, setAdvancedOpen] = useState(false)

  const [form, setForm] = useState<Partial<ApprovalNode>>(() => ({
    seq: node?.seq ?? suggestedSeq,
    branch_key: node?.branch_key ?? '',
    name: node?.name ?? '',
    node_kind: node?.node_kind ?? 1,
    flow_role: node?.flow_role ?? 4,
    approver_kind: node?.approver_kind ?? APPROVER_KIND.employee,
    approver_ref: node?.approver_ref ?? '',
    multi_mode: node?.multi_mode ?? MULTI_MODE.any,
    quorum_percent: node?.quorum_percent ?? 50,
    condition: node?.condition ?? '',
    is_default_branch: node?.is_default_branch ?? false,
    skip_duplicate: node?.skip_duplicate ?? 1,
    sla_hours: node?.sla_hours ?? 0,
    on_no_approver: node?.on_no_approver ?? 3,
    fallback_employee_id: node?.fallback_employee_id ?? null,
    //  G1: bước mới để trống cách chạy — máy chủ cho nhánh mới theo cách của chặng nó vào.
    branch_mode: node?.branch_mode,
    branch_code: node?.branch_code ?? '',
  }))

  function setField<K extends keyof ApprovalNode>(key: K, value: ApprovalNode[K]) {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const pickExplicit = form.approver_kind === APPROVER_KIND.employee
  //  Chọn GHẾ chứ không chọn người: `approver_ref` là danh sách id phòng ban.
  const pickDepartment = form.approver_kind === APPROVER_KIND.deptHeadOf
  //  Giao "theo vai trò": `approver_ref` là danh sách MÃ vai trò ngăn bằng dấu
  //  phẩy — nay chọn từ danh sách vai trò thật thay vì gõ tay.
  const pickRole = form.approver_kind === APPROVER_KIND.role
  const roleCodes = (form.approver_ref ?? '').split(',').map((s) => s.trim()).filter(Boolean)
  //  Chỉ hai cách còn cần ô GÕ TAY (số cấp, tên ô trên phiếu); vai trò đã có ô
  //  chọn riêng, ba cách còn lại tự suy ra người nên không bày ô.
  //  "Lấy từ một ô trên phiếu": loại chứng từ đã khai danh mục ô thì CHỌN, không
  //  gõ tay tên cột — gõ sai một chữ là bước không ra ai (bao-CR-579).
  const approverFields = approverFieldsOf(entity)
  const pickField = form.approver_kind === APPROVER_KIND.field && approverFields.length > 0
  const needsExtraField =
    SUGGESTION_REF[form.approver_kind ?? 0] !== undefined && !pickRole && !pickField
  const multiUser = danhSachId(form.approver_ref).length > 1 || !pickExplicit

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label>Tên bước</Label>
        <Input
          placeholder="VD: Trưởng bộ phận duyệt"
          value={form.name ?? ''}
          onChange={(event) => setField('name', event.target.value)}
        />
      </div>

      <div className="space-y-2">
        <Label>Ai duyệt bước này</Label>
        <Select
          value={String(form.approver_kind)}
          onValueChange={(value) => {
            //  Đổi cách chọn thì ô người duyệt phải xóa: mã nhân sự của cách cũ
            //  đọc thành mã vai trò của cách mới là bước giao cho nhầm người.
            const kind = Number(value)
            setField('approver_kind', kind as never)
            setField('approver_ref', refAfterKindChange(kind, APPROVER_KIND.permission, entity))
          }}
        >
          <SelectTrigger className="w-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {visibleApproverKinds(
              options?.approver_kinds ?? [],
              APPROVER_KIND.permission,
              entity,
              options?.permission_approver_entities,
              node?.approver_kind,
            ).map((item) => (
              <SelectItem key={item.value} value={String(item.value)}>
                {item.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        {pickExplicit && (
          <EmployeeMultiSelect
            value={danhSachId(form.approver_ref)}
            onChange={(ids) => setField('approver_ref', ghepId(ids))}
            employees={employeePage?.items ?? []}
            placeholder="Chọn người duyệt…"
          />
        )}

        {pickDepartment && (
          <>
            <DepartmentMultiSelect
              value={danhSachId(form.approver_ref)}
              onChange={(ids) => setField('approver_ref', ghepId(ids))}
              departments={departmentPage?.items ?? []}
              placeholder="Chọn phòng ban…"
            />
            <p className="text-xs text-muted-foreground">
              Bước giao cho TRƯỞNG BỘ PHẬN của những phòng này, không phải phòng của
              người nộp. Đổi người làm trưởng phòng thì luồng tự đi theo.
            </p>
          </>
        )}

        {form.approver_kind === APPROVER_KIND.directManager && (
          <p className="text-xs text-muted-foreground">
            Đọc ô <strong>Quản lý trực tiếp</strong> trên hồ sơ của người nộp. Hồ sơ chưa gán, hoặc người
            quản lý đã nghỉ việc / bị khóa tài khoản, thì bước chuyển cho trưởng bộ phận
            người nộp — đơn không bị kẹt.
          </p>
        )}

        {pickRole && (
          <>
            <MultiPicker<string>
              value={roleCodes}
              onChange={(codes) => setField('approver_ref', codes.join(','))}
              options={(roles ?? []).map((r) => ({ id: r.code, label: r.name, hint: r.code }))}
              placeholder="Chọn vai trò…"
            />
            <p className="text-xs text-muted-foreground">
              Người đang giữ vai trò đã chọn sẽ được giao duyệt bước này. Danh sách
              lấy từ màn Phân quyền tài khoản.
            </p>
          </>
        )}

        {form.approver_kind === APPROVER_KIND.permission && <PermissionApproversHint entity={entity} />}

        {pickField && (
          <>
            <Select
              value={form.approver_ref || undefined}
              onValueChange={(value) => setField('approver_ref', value)}
            >
              <SelectTrigger className="w-full">
                <SelectValue placeholder="Chọn ô trên phiếu…" />
              </SelectTrigger>
              <SelectContent>
                {approverFields.map((item) => (
                  <SelectItem key={item.name} value={item.name}>
                    {item.label}
                  </SelectItem>
                ))}
                {/*  Ô đã lưu mà không còn trong danh mục thì vẫn phải thấy được. */}
                {form.approver_ref &&
                  !approverFields.some((item) => item.name === form.approver_ref) && (
                    <SelectItem value={form.approver_ref}>{form.approver_ref}</SelectItem>
                  )}
              </SelectContent>
            </Select>
            <p className="text-xs text-muted-foreground">
              Người duyệt lấy đúng người ghi ở ô này trên từng phiếu. Ô để trống thì bước xử
              như không tìm được người duyệt.
            </p>
          </>
        )}

        {needsExtraField && (
          <>
            <Input
              value={form.approver_ref ?? ''}
              onChange={(event) => setField('approver_ref', event.target.value)}
            />
            <p className="text-xs text-muted-foreground">{SUGGESTION_REF[form.approver_kind ?? 0]}</p>
          </>
        )}
      </div>

      {/*  Câu "nhiều người thì sao" chỉ có nghĩa khi bước THẬT SỰ có nhiều
           người. Chọn đúng một người mà vẫn hỏi là hỏi một câu không dùng. */}
      {multiUser && (
        <div className="space-y-2">
          <Label>Nhiều người thì</Label>
          <Select
            value={String(form.multi_mode)}
            onValueChange={(value) => setField('multi_mode', Number(value) as never)}
          >
            <SelectTrigger className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {(options?.multi_modes ?? []).map((item) => (
                <SelectItem key={item.value} value={String(item.value)}>
                  {item.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {form.multi_mode === MULTI_MODE.quorum && (
            <Input
              type="number"
              min={1}
              max={100}
              value={form.quorum_percent ?? 50}
              onChange={(event) => setField('quorum_percent', Number(event.target.value))}
            />
          )}
        </div>
      )}

      <Button
        type="button"
        variant="ghost"
        size="sm"
        className="w-full justify-between px-2"
        onClick={() => setAdvancedOpen(!advancedOpen)}
      >
        <span className="flex items-center gap-2">
          <Settings2 className="size-4" />
          Tùy chỉnh thêm
        </span>
        <ChevronDown className={cn('size-4 transition-transform', advancedOpen && 'rotate-180')} />
      </Button>

      {advancedOpen && (
        <ApprovalNodeAdvanced
          form={form}
          options={options}
          employees={employeePage?.items ?? []}
          entity={entity}
          onChange={setField}
        />
      )}

      <div className="flex justify-end gap-2 border-t pt-3">
        <Button type="button" variant="outline" onClick={onCancel}>
          Hủy
        </Button>
        <Button type="button" disabled={isPending} onClick={() => onSubmit(form)}>
          {node ? 'Lưu bước' : 'Thêm bước'}
        </Button>
      </div>
    </div>
  )
}