import { describe, expect, it } from 'vitest'

import { SEAL_STATUS, type SealRequest } from '../types/seal-request'
import { buildSealStages } from './build-seal-stages'

/** Phiếu tối thiểu — mỗi bài kiểm ghi đè đúng ô nó quan tâm. */
function makeRequest(patch: Partial<SealRequest> = {}): SealRequest {
  return {
    id: 1,
    code: 'DD014',
    status: SEAL_STATUS.draft,
    status_label: 'Nháp',
    purpose: 'Đóng dấu công văn',
    company_ids: [],
    companies: [],
    department_id: 0,
    first_approver_id: 7,
    approver_name: 'Trần Trưởng Phòng',
    approved_at: '',
    completed_by_name: '',
    completed_at: '',
    requester: 'Phạm Khánh Ngân',
    requester_id: 9,
    requester_email: '',
    requester_phone: '',
    requester_role: '',
    note: '',
    created_at: '2026-09-17T11:42:00',
    approval_running: false,
    ...patch,
  }
}

describe('buildSealStages', () => {
  it('opens with the person who CREATED the ticket — the link the old four-row card forgot', () => {
    const [first] = buildSealStages(makeRequest())

    expect(first.title).toBe('Lập phiếu (nháp)')
    expect(first.actor).toBe('Phạm Khánh Ngân')
    expect(first.state).toBe('done')
    expect(first.time).toContain('17/09/2026')
  })

  it('draft ticket: three stages, the last two still waiting', () => {
    const stages = buildSealStages(makeRequest())

    expect(stages.map((s) => s.key)).toEqual(['created', 'approve', 'stamp'])
    expect(stages[1]).toMatchObject({ title: 'Chờ Trưởng bộ phận duyệt', state: 'pending' })
    expect(stages[2]).toMatchObject({ title: 'Chờ Văn thư đóng dấu', state: 'pending' })
  })

  it('hides the future approver while EDITING — the real value lives in the form select', () => {
    expect(buildSealStages(makeRequest(), { editing: true })[1].actor).toBe('')
    //  …nhưng chỉ giấu khi CHƯA duyệt: đã duyệt rồi thì đó là dấu vết, không phải dự định.
    const approved = makeRequest({ status: SEAL_STATUS.approved, approved_at: '2026-09-18T09:00:00' })
    expect(buildSealStages(approved, { editing: true })[1].actor).toBe('Trần Trưởng Phòng')
  })

  it('counts a multi-step approval as APPROVED even without the single-step timestamp', () => {
    //  Lỗi cũ của bản đặt xe: lấy `approved_at` làm điều kiện nên phiếu duyệt xong
    //  vẫn hiện "Chờ duyệt" vì bộ máy nhiều bước không ghi mốc đó.
    const stages = buildSealStages(makeRequest({ status: SEAL_STATUS.approved, approved_at: '' }))

    expect(stages[1]).toMatchObject({ title: 'Trưởng bộ phận đã duyệt', state: 'done' })
  })

  it('completed: all three stages done, clerk named', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.completed,
        approved_at: '2026-09-18T09:00:00',
        completed_by_name: 'Lê Văn Thư',
        completed_at: '2026-09-18T15:30:00',
      }),
    )

    expect(stages.every((s) => s.state === 'done')).toBe(true)
    expect(stages[2]).toMatchObject({ title: 'Văn thư đã đóng dấu', actor: 'Lê Văn Thư' })
  })

  it.each([
    [SEAL_STATUS.rejected, 'Bị từ chối'],
    [SEAL_STATUS.returned, 'Trả về yêu cầu chỉnh sửa'],
  ])('a dead end (%i) CUTS the stamping stage — no promising work that will never happen', (status, title) => {
    const stages = buildSealStages(makeRequest({ status, approved_at: '2026-09-18T09:00:00' }))

    expect(stages).toHaveLength(2)
    expect(stages[1]).toMatchObject({ title, state: 'stopped' })
    expect(stages.some((s) => s.key === 'stamp')).toBe(false)
  })

  it('cancelled: drops stages that will never come, keeps the trail already there', () => {
    const stages = buildSealStages(
      makeRequest({ status: SEAL_STATUS.cancelled, approved_at: '2026-09-18T09:00:00' }),
    )

    expect(stages.map((s) => s.key)).toEqual(['created', 'approve', 'cancel'])
    expect(stages.at(-1)).toMatchObject({ title: 'Đã hủy phiếu', state: 'stopped' })
    expect(stages.some((s) => s.state === 'pending')).toBe(false)
  })

  it('still builds every stage on a ticket with no timestamps and no names', () => {
    const stages = buildSealStages(
      makeRequest({ created_at: null, requester: '', approver_name: '', completed_by_name: '' }),
    )

    expect(stages).toHaveLength(3)
    expect(stages[0]).toMatchObject({ actor: '', time: '' })
  })

  it('carries the stop reason onto the blocked stage only', () => {
    const stages = buildSealStages(
      makeRequest({ status: SEAL_STATUS.rejected, approved_at: '2026-09-18T09:00:00' }),
      { stopReason: 'Chưa đính kèm thư mời chính thức' },
    )

    expect(stages[1].reason).toBe('Chưa đính kèm thư mời chính thức')
    //  Chặng đã xong không được mang lý do — nó kể chuyện đã làm, không kể chuyện bị chặn.
    expect(stages[0].reason).toBe('')
  })

  it('leaves the reason empty on a healthy ticket even if one is passed in', () => {
    //  Nhật ký có thể còn lý do của lần trả về TRƯỚC; phiếu đã gửi lại rồi thì
    //  không chặng nào đang bị chặn, bày lý do cũ ra là nói sai tình trạng.
    const stages = buildSealStages(makeRequest({ status: SEAL_STATUS.pending }), {
      stopReason: 'Lý do của lần trả về trước',
    })

    expect(stages.every((stage) => stage.reason === '')).toBe(true)
  })
})

//  duoc-CR-806: phiếu DD869 trên deverp — luồng "TBP rồi Pháp lý kiểm tra" duyệt xong mà
//  thẻ Tiến trình chỉ có MỘT dòng "Trưởng bộ phận đã duyệt", không có chặng Pháp lý, và
//  dòng "Chờ Văn thư đóng dấu" không ghi ai — người thử đọc ra chị Pháp lý chính là văn thư.
describe('buildSealStages — luồng nhiều bước', () => {
  const tbp = { seq: 1, name: 'Trưởng bộ phận duyệt', assignee_names: ['Trần Trưởng Phòng'] }
  const legal = { seq: 2, name: 'Pháp lý kiểm tra', assignee_names: ['Đào Trúc Nhi'] }

  it('lists every flow step, then the named clerk, once the flow is fully approved', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.approved,
        approval_steps: [
          { ...tbp, state: 'done', decided_at: '2026-12-05T14:36:00' },
          { ...legal, state: 'done', decided_at: '2026-12-05T14:38:00' },
        ],
        stamp_clerk_names: ['Văn thư DEGOHOLDING'],
      }),
    )
    expect(stages.map((s) => [s.title, s.state, s.actor])).toEqual([
      ['Lập phiếu', 'done', 'Phạm Khánh Ngân'],
      ['Trưởng bộ phận duyệt — đã duyệt', 'done', 'Trần Trưởng Phòng'],
      ['Pháp lý kiểm tra — đã duyệt', 'done', 'Đào Trúc Nhi'],
      ['Chờ Văn thư đóng dấu', 'pending', 'Văn thư DEGOHOLDING'],
    ])
    expect(stages[2].time).toContain('05/12/2026')
    expect(stages[3].actorLabel).toBe('Sẽ đóng dấu')
  })

  it('marks the step in progress with who it waits on, and future steps without names', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.pending,
        approval_steps: [
          { ...tbp, state: 'current', decided_at: '' },
          { ...legal, assignee_names: [], state: 'todo', decided_at: '' },
        ],
        stamp_clerk_names: ['Văn thư DEGOHOLDING'],
      }),
    )
    expect(stages[1]).toMatchObject({ title: 'Trưởng bộ phận duyệt — đang chờ', state: 'pending', actor: 'Trần Trưởng Phòng' })
    expect(stages[2]).toMatchObject({ title: 'Pháp lý kiểm tra', state: 'pending', actor: '' })
    //  Đang sửa phiếu Chờ duyệt: lưu xong là trình lại, người đang chờ có thể đổi — bỏ tên.
    const editing = buildSealStages(
      makeRequest({ status: SEAL_STATUS.pending, approval_steps: [{ ...tbp, state: 'current', decided_at: '' }] }),
      { editing: true },
    )
    expect(editing[1].actor).toBe('')
  })

  it('says plainly when the company has no clerk assigned — the ticket would sit forever', () => {
    const stages = buildSealStages(makeRequest({ status: SEAL_STATUS.approved, stamp_clerk_names: [] }))
    expect(stages.at(-1)?.actor).toBe('Chưa phân công văn thư cho công ty này')
  })

  it('completed ticket names the clerk who actually stamped, not the assignment list', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.completed,
        completed_by_name: 'Văn thư DEGOHOLDING',
        completed_at: '2026-12-05T15:00:00',
        approval_steps: [{ ...tbp, state: 'done', decided_at: '2026-12-05T14:36:00' }],
      }),
    )
    expect(stages.at(-1)).toMatchObject({ title: 'Văn thư đã đóng dấu', state: 'done', actorLabel: 'Văn thư' })
  })

  it('rejected at step 2: stops at that step with the reason, drops the clerk row', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.rejected,
        approval_steps: [
          { ...tbp, state: 'done', decided_at: '2026-12-05T14:36:00' },
          { ...legal, state: 'rejected', decided_at: '2026-12-05T14:38:00' },
        ],
      }),
      { stopReason: 'Sai mẫu dấu công ty' },
    )
    expect(stages.map((s) => s.title)).toEqual([
      'Lập phiếu',
      'Trưởng bộ phận duyệt — đã duyệt',
      'Pháp lý kiểm tra — từ chối',
    ])
    expect(stages.at(-1)).toMatchObject({ state: 'stopped', reason: 'Sai mẫu dấu công ty', actor: 'Đào Trúc Nhi' })
  })

  it('skipped steps (branch not taken) never show up', () => {
    const stages = buildSealStages(
      makeRequest({
        status: SEAL_STATUS.approved,
        approval_steps: [
          { ...tbp, state: 'done', decided_at: '2026-12-05T14:36:00' },
          { ...legal, assignee_names: [], state: 'skipped', decided_at: '' },
        ],
      }),
    )
    expect(stages.map((s) => s.title)).not.toContain('Pháp lý kiểm tra')
  })

  it('draft after a withdrawn flow falls back to the single waiting row', () => {
    const stages = buildSealStages(
      makeRequest({ status: SEAL_STATUS.draft, approval_steps: [{ ...tbp, state: 'cancelled', decided_at: '' }] }),
    )
    expect(stages.map((s) => s.key)).toEqual(['created', 'approve', 'stamp'])
  })
})
