import type { ApprovalBranchState, ApprovalStage, OrderApprovalBranch } from '../types/production-order'

const STATE: Record<ApprovalBranchState, OrderApprovalBranch['state']> = {
  todo: 1,
  current: 2,
  done: 3,
  returned: 4,
  rejected: 5,
  kept: 6,
  blocked: 7,
  cancelled: 8,
}

/** Mã việc của người đã ký nhánh: 3 đã duyệt, 7 giữ kết quả lần gửi trước. */
const SIGNED = new Set([3, 7])

/**
 * Khối `stages[].branches[]` của `GET /api/approvals/of/production_order/{id}` (G1 mục 8) thành ô của lưới bảy bộ
 * phận. Nhánh xong ghi người ký (việc mã 3 hoặc 7) và lúc ký muộn nhất; nhánh đang chờ không ghi người. Người xem có
 * việc mã 2 ở nhánh đang chờ thì `can_act` (ô hiện ba nút Duyệt, Trả lại, Từ chối).
 */
export function branchesFromStages(
  stages: ApprovalStage[] | null | undefined,
  viewerEmployeeId?: number,
): OrderApprovalBranch[] {
  return (stages ?? []).flatMap((stage) =>
    stage.branches.map((branch) => {
      const signers = branch.assignees.filter((person) => SIGNED.has(person.status))
      const signedAt = signers.map((person) => person.decided_at).filter((at): at is string => !!at).sort()
      return {
        dept_code: branch.branch_code,
        dept_name: branch.name,
        stage: stage.seq,
        state: STATE[branch.state] ?? 1,
        by_name: signers.map((person) => person.name).join(', '),
        at: signedAt.at(-1) ?? null,
        comment: '',
        can_act:
          branch.state === 'current' &&
          viewerEmployeeId != null &&
          branch.assignees.some((person) => person.status === 2 && person.employee_id === viewerEmployeeId),
      }
    }),
  )
}

/** Người đang được chờ ghi và duyệt của từng nhánh, để màn nói rõ phần này của ai. */
export function waitingNames(stages: ApprovalStage[] | null | undefined): Record<string, string[]> {
  return Object.fromEntries((stages ?? []).flatMap((stage) => stage.branches.map((branch) => [branch.branch_code, branch.assignees.filter((person) => person.status === 2).map((person) => person.name)])))
}
