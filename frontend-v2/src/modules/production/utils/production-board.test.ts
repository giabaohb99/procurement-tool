import { describe, expect, it } from 'vitest'

import type { SalesOrderLineBatch } from '@/modules/customer/types/sales-order'
import { PRODUCTION_LINE_STAGE_CODE as LS } from '@/shared/constants/statuses'
import type { CoordinatorAssignment } from '../types/production-board'
import {
  ALL,
  BATCH_SORT_KEYS,
  PROGRESS_SORT_KEYS,
  buildBoardParams,
  filterAssignments,
  formatLateDays,
  getOrderDispatchHref,
  isAssignmentFormDirty,
  isBoardFiltering,
  summarizeStockInBatches,
  toAssignmentForm,
  toAssignmentInput,
  validateAssignmentForm,
  type BoardFilterValues,
} from './production-board'

const EMPTY: BoardFilterValues = { search: '', supplier: '', coordinator: '', stage: ALL, mine: false }
const PAGE = { page: 1, pageSize: 50, sortBy: '', sortDir: 'asc' as const }
const PROGRESS = { sortKeys: PROGRESS_SORT_KEYS }

describe('buildBoardParams', () => {
  it('không lọc gì thì chỉ gửi trang', () => {
    expect(buildBoardParams(EMPTY, PAGE, PROGRESS)).toEqual({ page: 1, page_size: 50 })
  })

  it('gửi đủ bộ lọc hợp lệ, từ khóa được cắt khoảng trắng', () => {
    const params = buildBoardParams(
      { search: '  ATP09  ', supplier: '12', coordinator: '7', stage: String(LS.WIP), mine: true },
      PAGE,
      PROGRESS,
    )
    expect(params).toEqual({
      page: 1,
      page_size: 50,
      search: 'ATP09',
      supplier_id: 12,
      coordinator_employee_id: 7,
      stage: String(LS.WIP),
      mine: 1,
    })
  })

  it('bỏ giá trị lạ trên URL thay vì gửi cho máy chủ trả 422 (id 0, âm, chữ, số lẻ; mã trạng thái không có)', () => {
    for (const bad of ['0', '-3', 'abc', '1.5', ' ', '1e3']) {
      const params = buildBoardParams({ ...EMPTY, supplier: bad, coordinator: bad, stage: bad }, PAGE, PROGRESS)
      expect(params, `giá trị ${bad}`).toEqual({ page: 1, page_size: 50 })
    }
    expect(buildBoardParams({ ...EMPTY, stage: '99' }, PAGE, PROGRESS)).toEqual({ page: 1, page_size: 50 })
  })

  it('chỉ gửi khóa xếp máy chủ nhận — cột khác bấm vào là lỗi bấm không ăn', () => {
    expect(buildBoardParams(EMPTY, { ...PAGE, sortBy: 'customer_name', sortDir: 'desc' }, PROGRESS)).toMatchObject({
      sort_by: 'customer_name',
      sort_dir: 'desc',
    })
    expect(buildBoardParams(EMPTY, { ...PAGE, sortBy: 'qty_needed' }, PROGRESS)).not.toHaveProperty('sort_by')
    //  Khóa của bảng này không lọt sang bảng kia.
    expect(buildBoardParams(EMPTY, { ...PAGE, sortBy: 'ready_date' }, PROGRESS)).not.toHaveProperty('sort_by')
    expect(buildBoardParams(EMPTY, { ...PAGE, sortBy: 'ready_date' }, { sortKeys: BATCH_SORT_KEYS })).toHaveProperty(
      'sort_by',
      'ready_date',
    )
  })

  it('bộ lọc riêng của bảng chỉ gửi khi nằm trong danh sách bảng đó nhận', () => {
    const opts = { sortKeys: BATCH_SORT_KEYS, states: ['pending', 'received'] }
    expect(buildBoardParams({ ...EMPTY, state: 'pending' }, PAGE, opts)).toHaveProperty('state', 'pending')
    expect(buildBoardParams({ ...EMPTY, state: 'done' }, PAGE, opts)).not.toHaveProperty('state')
    expect(buildBoardParams({ ...EMPTY, state: ALL }, PAGE, opts)).not.toHaveProperty('state')
    //  Bảng không khai `states` thì không gửi `state` nào cả.
    expect(buildBoardParams({ ...EMPTY, state: 'pending' }, PAGE, PROGRESS)).not.toHaveProperty('state')
  })

  it('khoảng ngày: ngày thật thì gửi, ngày không tồn tại hay sai dạng thì bỏ', () => {
    expect(buildBoardParams({ ...EMPTY, from: '2026-12-01', to: '2026-12-31' }, PAGE, PROGRESS)).toMatchObject({
      from: '2026-12-01',
      to: '2026-12-31',
    })
    for (const bad of ['2026-02-31', '2026-13-01', '01/12/2026', '2026-1-1', '']) {
      expect(buildBoardParams({ ...EMPTY, from: bad, to: bad }, PAGE, PROGRESS), bad).toEqual({ page: 1, page_size: 50 })
    }
    expect(buildBoardParams({ ...EMPTY, from: '2028-02-29' }, PAGE, PROGRESS)).toHaveProperty('from', '2028-02-29')
  })
})

describe('isBoardFiltering', () => {
  it('bộ lọc trống hoặc chỉ có giá trị lạ (bị bỏ) thì không tính là đang lọc', () => {
    expect(isBoardFiltering(EMPTY)).toBe(false)
    expect(isBoardFiltering({ ...EMPTY, search: '   ', supplier: '0', stage: '99', from: '2026-02-31' })).toBe(false)
  })

  it('một ô có giá trị là đang lọc', () => {
    expect(isBoardFiltering({ ...EMPTY, mine: true })).toBe(true)
    expect(isBoardFiltering({ ...EMPTY, state: 'open' })).toBe(true)
    expect(isBoardFiltering({ ...EMPTY, coordinator: '3' })).toBe(true)
  })
})

describe('formatLateDays', () => {
  it('chỉ báo khi trễ thật; 0, âm, rỗng, NaN đều là trong hạn', () => {
    expect(formatLateDays(3)).toBe('Trễ 3 ngày')
    expect(formatLateDays(1)).toBe('Trễ 1 ngày')
    for (const v of [0, -2, null, undefined, Number.NaN]) expect(formatLateDays(v)).toBe('')
  })

  it('số lẻ từ máy chủ làm tròn xuống, không in phần thập phân', () => {
    expect(formatLateDays(2.9)).toBe('Trễ 2 ngày')
    expect(formatLateDays(0.5)).toBe('')
  })
})

describe('getOrderDispatchHref', () => {
  it('mở đúng tab Sổ điều phối của đơn', () => {
    expect(getOrderDispatchHref(5)).toBe('/production/orders/5?tab=dispatch')
  })
})

describe('summarizeStockInBatches', () => {
  const batch = (over: Partial<SalesOrderLineBatch>): SalesOrderLineBatch => ({
    ready_date: null,
    ready_qty: 0,
    received_date: null,
    received_qty: 0,
    note: '',
    committed_date: null,
    std_days: 0,
    ...over,
  })

  it('bảng rỗng thì mọi tổng bằng 0', () => {
    expect(summarizeStockInBatches([])).toEqual({ ready: 0, received: 0, shipping: 0 })
  })

  it('cộng chi phí vận chuyển với chi phí khác; cột thiếu hay số lạ tính 0', () => {
    const rows = [
      batch({ ready_qty: 100, received_qty: 60, shipping_amount: 200_000, other_cost: 50_000 }),
      batch({ ready_qty: 40, received_qty: Number.NaN, shipping_amount: undefined }),
      batch({ ready_qty: '' as unknown as number, other_cost: 10_000 }),
    ]
    expect(summarizeStockInBatches(rows)).toEqual({ ready: 140, received: 60, shipping: 260_000 })
  })
})

describe('phân công chuyên viên điều phối', () => {
  const row: CoordinatorAssignment = {
    id: 1,
    supplier_id: 10,
    supplier_code: 'NCC010',
    supplier_name: 'Công ty Gia công Bình Minh',
    employee_id: 7,
    employee_name: 'Nguyễn Điều Phối',
    backup_employee_id: 0,
    backup_employee_name: '',
    department_id: 0,
    department_name: '',
    note: '',
    is_active: true,
    open_lines: 3,
    updated_at: null,
  }

  it('biểu mẫu thêm mới bắt đầu trống và đang dùng', () => {
    expect(toAssignmentForm()).toEqual({
      supplierId: 0,
      employeeId: 0,
      backupId: 0,
      departmentId: 0,
      note: '',
      isActive: true,
    })
  })

  it('chặn thiếu NCC, thiếu người chính, người dự phòng trùng người chính, ghi chú quá dài', () => {
    const ok = toAssignmentForm(row)
    expect(validateAssignmentForm(ok)).toBe('')
    expect(validateAssignmentForm({ ...ok, supplierId: 0 })).toMatch(/NCC/)
    expect(validateAssignmentForm({ ...ok, employeeId: 0 })).toMatch(/người chính|chuyên viên/)
    expect(validateAssignmentForm({ ...ok, employeeId: -1 })).not.toBe('')
    expect(validateAssignmentForm({ ...ok, backupId: 7 })).toBe('Người dự phòng phải khác người chính')
    expect(validateAssignmentForm({ ...ok, note: 'x'.repeat(501) })).toMatch(/500/)
    //  Khoảng trắng đầu cuối không tính vào độ dài — máy chủ cũng cắt.
    expect(validateAssignmentForm({ ...ok, note: ` ${'x'.repeat(500)} ` })).toBe('')
  })

  it('thân gửi máy chủ: phòng trống / âm gửi 0 (= phòng của người chính), ghi chú cắt khoảng trắng', () => {
    expect(toAssignmentInput({ ...toAssignmentForm(row), departmentId: -1, backupId: -5, note: '  ca sáng  ' })).toEqual({
      employee_id: 7,
      backup_employee_id: 0,
      department_id: 0,
      note: 'ca sáng',
      is_active: true,
    })
  })

  it('chỉ thêm khoảng trắng vào ghi chú không tính là đã sửa', () => {
    const initial = toAssignmentForm(row)
    expect(isAssignmentFormDirty(initial, { ...initial, note: '   ' })).toBe(false)
    expect(isAssignmentFormDirty(initial, { ...initial, isActive: false })).toBe(true)
  })

  it('lọc theo từ khóa bỏ dấu, khớp cả mã NCC lẫn tên người', () => {
    const other = { ...row, id: 2, supplier_code: 'NCC020', supplier_name: 'Xưởng An Phát', employee_name: 'Trần Văn Bảo' }
    expect(filterAssignments([row, other], 'binh minh').map((r) => r.id)).toEqual([1])
    expect(filterAssignments([row, other], 'BAO').map((r) => r.id)).toEqual([2])
    expect(filterAssignments([row, other], 'ncc0').map((r) => r.id)).toEqual([1, 2])
    expect(filterAssignments([row, other], '   ').map((r) => r.id)).toEqual([1, 2])
    expect(filterAssignments([], 'x')).toEqual([])
  })
})
