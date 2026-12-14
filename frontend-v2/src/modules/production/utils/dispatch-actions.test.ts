import { describe, expect, it } from 'vitest'

import {
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_DISPATCH_STATUS_CODE as PD,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import type { ProductionOrderLine } from '../types/production-order'
import {
  buildInitialPicks,
  deriveDispatchActions,
  findUnassignedLines,
  getConfirmBlockReason,
  isApprovingOnBehalf,
  toAssignments,
  type DispatchActionContext,
} from './dispatch-actions'

const ALL_RIGHTS = { canDispatchWrite: true, canDispatchApprove: true, canSalesWrite: true }
const NO_RIGHTS = { canDispatchWrite: false, canDispatchApprove: false, canSalesWrite: false }

function ctx(over: Partial<DispatchActionContext>): DispatchActionContext {
  return {
    dispatchStatus: PD.PENDING_APPROVAL,
    confirmStatus: PC.UNCONFIRMED,
    productionStatus: PS.NOT_STARTED,
    ...NO_RIGHTS,
    ...over,
  }
}

function line(id: number, over: Partial<ProductionOrderLine> = {}): ProductionOrderLine {
  return {
    id,
    line_no: id,
    sales_order_line_id: 100 + id,
    product_code: `TP${id}`,
    product_name: `Thành phẩm ${id}`,
    unit: 'Chai',
    qty_ordered: 10,
    qty_sample: 2,
    qty_reserved: 0,
    reserve_warehouse_code: '',
    reserve_released: false,
    qty_needed: 12,
    qty_planned: 0,
    qty_produced: 0,
    qty_stocked: 0,
    sample_note: '',
    remaining_to_plan: 12,
    ...over,
  }
}

describe('deriveDispatchActions', () => {
  it('chờ duyệt: Trưởng bộ phận sản xuất (approve) có đủ ba nút Duyệt · Yêu cầu chỉnh sửa · Hủy bỏ', () => {
    expect(deriveDispatchActions(ctx({ canDispatchApprove: true }))).toEqual(['approve', 'return', 'reject'])
  })

  it('chờ duyệt: Admin sản xuất (chỉ write) cũng có đủ ba nút — duyệt thay', () => {
    expect(deriveDispatchActions(ctx({ canDispatchWrite: true }))).toEqual(['approve', 'return', 'reject'])
  })

  it('chờ duyệt: Kinh doanh (chỉ sales_order.write) không có nút nào', () => {
    expect(deriveDispatchActions(ctx({ canSalesWrite: true }))).toEqual([])
  })

  it('đơn trả về Kinh doanh: chỉ người có sales_order.write thấy Gửi lại; người duyệt không còn nút', () => {
    expect(deriveDispatchActions(ctx({ dispatchStatus: PD.RETURNED, canSalesWrite: true }))).toEqual(['resubmit'])
    expect(
      deriveDispatchActions(ctx({ dispatchStatus: PD.RETURNED, canDispatchWrite: true, canDispatchApprove: true })),
    ).toEqual([])
  })

  it('đã duyệt: TBP sản xuất hoặc Admin SX đổi được chuyên viên, kể cả khi đơn đã xác nhận sản xuất', () => {
    expect(deriveDispatchActions(ctx({ dispatchStatus: PD.ASSIGNED, ...ALL_RIGHTS }))).toEqual(['reassign'])
    expect(
      deriveDispatchActions(ctx({ dispatchStatus: PD.ASSIGNED, confirmStatus: PC.CONFIRMED, canDispatchApprove: true })),
    ).toEqual(['reassign'])
    expect(deriveDispatchActions(ctx({ dispatchStatus: PD.ASSIGNED, canDispatchWrite: true }))).toEqual(['reassign'])
    expect(deriveDispatchActions(ctx({ dispatchStatus: PD.ASSIGNED, canSalesWrite: true }))).toEqual([])
  })

  it('đơn đã từ chối, đã hủy hay đã sản xuất xong thì không còn nút nào dù có đủ quyền', () => {
    for (const confirmStatus of [PC.REJECTED, PC.CANCELLED]) {
      for (const dispatchStatus of [PD.PENDING_APPROVAL, PD.RETURNED, PD.ASSIGNED]) {
        expect(deriveDispatchActions(ctx({ confirmStatus, dispatchStatus, ...ALL_RIGHTS }))).toEqual([])
      }
    }
    expect(
      deriveDispatchActions(ctx({ dispatchStatus: PD.ASSIGNED, productionStatus: PS.DONE, ...ALL_RIGHTS })),
    ).toEqual([])
  })

  it('bước chờ duyệt mà đơn không còn Chưa xác nhận (dữ liệu lệch) thì đứng về phía chặn', () => {
    expect(deriveDispatchActions(ctx({ confirmStatus: PC.CONFIRMED, ...ALL_RIGHTS }))).toEqual([])
  })

  it('mã bước lạ (0, mã 2 của luồng hai bước đã bỏ, số máy chủ mới thêm) không bày nút nào', () => {
    //  Mã 2 = "Chờ QLSX duyệt" cũ: đơn dở dang từ trước 11/12/2026 không được tự hiện nút Duyệt sai luồng.
    for (const dispatchStatus of [0, 2, 99]) {
      expect(deriveDispatchActions(ctx({ dispatchStatus, ...ALL_RIGHTS }))).toEqual([])
    }
  })
})

describe('isApprovingOnBehalf', () => {
  it('chỉ write (Admin SX) là duyệt thay; có approve thì là duyệt chính dù giữ thêm write', () => {
    expect(isApprovingOnBehalf({ canDispatchWrite: true, canDispatchApprove: false })).toBe(true)
    expect(isApprovingOnBehalf({ canDispatchWrite: true, canDispatchApprove: true })).toBe(false)
    expect(isApprovingOnBehalf({ canDispatchWrite: false, canDispatchApprove: true })).toBe(false)
    expect(isApprovingOnBehalf({ canDispatchWrite: false, canDispatchApprove: false })).toBe(false)
  })
})

describe('getConfirmBlockReason', () => {
  const base = { dispatch_status: PD.ASSIGNED, ready: true, checks_passed: 7, checks_total: 7 }

  it('đã duyệt và đủ 7 nhóm thì bấm được (chuỗi rỗng)', () => {
    expect(getConfirmBlockReason(base)).toBe('')
  })

  it('chưa duyệt và giao điều phối thì khóa dù máy chủ báo ready — lý do này đứng trước', () => {
    expect(getConfirmBlockReason({ ...base, dispatch_status: PD.PENDING_APPROVAL })).toMatch(/giao điều phối/)
  })

  it('đã duyệt mà thiếu nhóm Duyệt thì nói số nhóm; tổng 0 coi là 7', () => {
    expect(getConfirmBlockReason({ ...base, ready: false, checks_passed: 6 })).toBe('Chưa đủ điều kiện: 6/7 nhóm đã Duyệt')
    expect(getConfirmBlockReason({ ...base, ready: false, checks_passed: 0, checks_total: 0 })).toBe(
      'Chưa đủ điều kiện: 0/7 nhóm đã Duyệt',
    )
  })

  it('số đếm ghi 7/7 nhưng ready = false thì vẫn khóa — tin cờ máy chủ', () => {
    expect(getConfirmBlockReason({ ...base, ready: false })).not.toBe('')
  })
})

describe('giao chuyên viên điều phối', () => {
  it('điền sẵn người máy chủ đã tự gán, không có thì người gợi ý, không có nữa thì trống', () => {
    const lines = [
      line(1, { coordinator_employee_id: 7, suggested_coordinator_id: 8 }),
      line(2, { coordinator_employee_id: 0, suggested_coordinator_id: 8 }),
      line(3),
    ]
    expect(buildInitialPicks(lines)).toEqual({ 1: 7, 2: 8, 3: 0 })
  })

  it('dòng trống hay id âm bị coi là chưa có người', () => {
    const lines = [line(1), line(2), line(3)]
    expect(findUnassignedLines(lines, { 1: 5, 2: 0, 3: -1 }).map((l) => l.id)).toEqual([2, 3])
    expect(findUnassignedLines(lines, {}).map((l) => l.id)).toEqual([1, 2, 3])
  })

  it('danh sách gửi máy chủ giữ thứ tự dòng và bỏ dòng trống', () => {
    const lines = [line(3), line(1), line(2)]
    expect(toAssignments(lines, { 1: 5, 2: 0, 3: 9 })).toEqual([
      { line_id: 3, coordinator_employee_id: 9 },
      { line_id: 1, coordinator_employee_id: 5 },
    ])
  })

  it('đơn không có dòng nào thì không có gì để gửi và không dòng nào thiếu', () => {
    expect(toAssignments([], {})).toEqual([])
    expect(findUnassignedLines([], {})).toEqual([])
  })
})
