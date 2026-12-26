import { describe, expect, it } from 'vitest'

import type { ApprovalStage } from '../types/production-order'
import { branchesFromStages } from './approval-branches'

const person = (name: string, status: number, decided_at: string | null = null) => ({ employee_id: 1, name, status, decided_at })

describe('branchesFromStages (G1 mục 8)', () => {
  it('nhánh xong ghi người ký và lúc ký muộn nhất; giữ kết quả và kẹt có mã riêng; chặng nối tiếp nhau', () => {
    const stages: ApprovalStage[] = [
      {
        seq: 1, name: 'Pháp lý', mode: 0, state: 'done', done_branches: 1, total_branches: 1,
        branches: [{ node_id: 1, branch_code: 'PHAP_LY', name: 'Pháp lý', state: 'kept', assignees: [person('NV Pháp lý', 7, '2026-12-20T09:00:00')] }],
      },
      {
        seq: 2, name: '6 nhánh cùng lúc', mode: 1, state: 'current', done_branches: 1, total_branches: 6,
        branches: [
          {
            node_id: 2, branch_code: 'GIA_VON', name: 'Giá vốn', state: 'done',
            assignees: [person('NV Giá vốn 1', 3, '2026-12-26T09:20:00'), person('NV Giá vốn 2', 6)],
          },
          { node_id: 3, branch_code: 'SU_CO', name: 'Sự cố', state: 'current', assignees: [person('NV Sự cố 1', 2)] },
          { node_id: 4, branch_code: 'QLDL', name: 'QLDL', state: 'blocked', assignees: [] },
          { node_id: 5, branch_code: 'QLSX', name: 'QLSX', state: 'cancelled', assignees: [] },
        ],
      },
    ]
    expect(branchesFromStages(stages)).toEqual([
      { dept_code: 'PHAP_LY', dept_name: 'Pháp lý', stage: 1, state: 6, by_name: 'NV Pháp lý', at: '2026-12-20T09:00:00', comment: '', can_act: false },
      { dept_code: 'GIA_VON', dept_name: 'Giá vốn', stage: 2, state: 3, by_name: 'NV Giá vốn 1', at: '2026-12-26T09:20:00', comment: '', can_act: false },
      { dept_code: 'SU_CO', dept_name: 'Sự cố', stage: 2, state: 2, by_name: '', at: null, comment: '', can_act: false },
      { dept_code: 'QLDL', dept_name: 'QLDL', stage: 2, state: 7, by_name: '', at: null, comment: '', can_act: false },
      { dept_code: 'QLSX', dept_name: 'QLSX', stage: 2, state: 8, by_name: '', at: null, comment: '', can_act: false },
    ])
  })

  it('người xem có việc đang chờ ở nhánh đang chạy thì can_act', () => {
    const stages: ApprovalStage[] = [
      {
        seq: 2, name: '2 nhánh', mode: 1, state: 'current', done_branches: 0, total_branches: 2,
        branches: [
          { node_id: 1, branch_code: 'SU_CO', name: 'Sự cố', state: 'current', assignees: [{ employee_id: 51, name: 'A', status: 2, decided_at: null }] },
          { node_id: 2, branch_code: 'QLDL', name: 'QLDL', state: 'current', assignees: [{ employee_id: 52, name: 'B', status: 2, decided_at: null }] },
        ],
      },
    ]
    expect(branchesFromStages(stages, 51).map((b) => b.can_act)).toEqual([true, false])
    expect(branchesFromStages(stages).map((b) => b.can_act)).toEqual([false, false])
  })

  it('chưa có phiên duyệt thì rỗng', () => {
    expect(branchesFromStages(undefined)).toEqual([])
  })
})
