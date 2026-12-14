import { describe, expect, it } from 'vitest'

import {
  OUTSOURCE_ORDER_STATUS_CODE as OS,
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import { deriveProductionProgress } from './production-progress'

type Input = Parameters<typeof deriveProductionProgress>[0]

const order = (over: Partial<Input['order']> = {}): Input['order'] => ({
  confirm_status: PC.UNCONFIRMED,
  confirm_status_label: 'Chưa xác nhận',
  production_status: PS.NOT_STARTED,
  all_orders_created: false,
  checks_passed: 0,
  checks_total: 7,
  total_needed: 100,
  total_produced: 0,
  total_stocked: 0,
  lines: [],
  ...over,
})

const states = (input: Input) => Object.fromEntries(deriveProductionProgress(input).map((s) => [s.key, s.state]))

describe('deriveProductionProgress', () => {
  it('đơn mới nhận: Tiếp nhận xong, Kiểm điều kiện đang làm, còn lại chưa tới', () => {
    expect(states({ order: order() })).toEqual({
      received: 'done',
      checks: 'current',
      confirm: 'pending',
      materials: 'pending',
      outsource: 'pending',
      produced: 'pending',
      qc: 'pending',
      stocked: 'pending',
    })
  })

  it('đủ 7/7 nhóm thì bước đang làm chuyển sang Xác nhận', () => {
    const s = states({ order: order({ checks_passed: 7 }) })
    expect(s.checks).toBe('done')
    expect(s.confirm).toBe('current')
  })

  it('checks_total = 0 (đơn lỗi thiếu bảng kiểm) KHÔNG được tính là đã kiểm xong', () => {
    expect(states({ order: order({ checks_passed: 0, checks_total: 0 }) }).checks).toBe('current')
  })

  it('đơn bị từ chối: Xác nhận chặn kèm nhãn, mọi bước sau chưa tới, không bước nào đang làm', () => {
    const steps = deriveProductionProgress({
      order: order({ confirm_status: PC.REJECTED, confirm_status_label: 'Từ chối', checks_passed: 3 }),
    })
    const confirm = steps.find((s) => s.key === 'confirm')
    expect(confirm?.state).toBe('blocked')
    expect(confirm?.detail).toBe('Từ chối')
    expect(steps.some((s) => s.state === 'current')).toBe(false)
    expect(steps.filter((s) => ['materials', 'outsource', 'produced', 'qc', 'stocked'].includes(s.key)).every((s) => s.state === 'pending')).toBe(true)
  })

  it('đã xác nhận, chưa nạp kế hoạch NVL: bước Vật tư đang làm và không ghi "Còn thiếu"', () => {
    const steps = deriveProductionProgress({ order: order({ confirm_status: PC.CONFIRMED, checks_passed: 7 }) })
    const materials = steps.find((s) => s.key === 'materials')
    expect(materials?.state).toBe('current')
    expect(materials?.detail).toBe('')
  })

  it('lập lệnh xong trước khi đủ vật tư: Lệnh gia công vẫn hiện xong, Vật tư vẫn là bước đang làm', () => {
    const s = states({
      order: order({
        confirm_status: PC.CONFIRMED,
        checks_passed: 7,
        lines: [{ qty_needed: 100, qty_planned: 100 } as never],
      }),
      materialsEnough: false,
    })
    expect(s.materials).toBe('current')
    expect(s.outsource).toBe('done')
  })

  it('cờ Đã lập đủ lệnh tính là xong bước Lệnh gia công dù số lập lệnh chưa phủ hết', () => {
    const s = states({
      order: order({ confirm_status: PC.CONFIRMED, checks_passed: 7, all_orders_created: true, lines: [{ qty_needed: 100, qty_planned: 40 } as never] }),
      materialsEnough: true,
    })
    expect(s.outsource).toBe('done')
  })

  it('KCS chỉ xong khi phần đã nhập + lỗi phủ hết phần NCC đã làm; lệnh hủy không tính', () => {
    const base = order({ confirm_status: PC.CONFIRMED, checks_passed: 7, total_produced: 100 })
    expect(
      states({ order: base, outsourceOrders: [{ status: OS.READY, qty_produced: 100, qty_stocked: 60, qty_defect: 0 }] }).qc,
    ).not.toBe('done')
    expect(
      states({ order: base, outsourceOrders: [{ status: OS.READY, qty_produced: 100, qty_stocked: 95, qty_defect: 5 }] }).qc,
    ).toBe('done')
    expect(
      states({
        order: base,
        outsourceOrders: [
          { status: OS.CANCELLED, qty_produced: 0, qty_stocked: 500, qty_defect: 0 },
          { status: OS.READY, qty_produced: 100, qty_stocked: 0, qty_defect: 0 },
        ],
      }).qc,
    ).not.toBe('done')
  })

  it('chưa có hàng thì KCS không được tính xong (0 ≥ 0 không phải hoàn thành)', () => {
    expect(states({ order: order({ confirm_status: PC.CONFIRMED, checks_passed: 7 }), outsourceOrders: [] }).qc).not.toBe('done')
  })

  it('đơn Đã hoàn thành: mọi bước xong dù số liệu lệch trong dung sai', () => {
    const s = states({
      order: order({ confirm_status: PC.CONFIRMED, checks_passed: 7, production_status: PS.DONE, total_produced: 96, total_stocked: 96 }),
    })
    expect(Object.values(s).every((v) => v === 'done')).toBe(true)
  })

  it('đúng tám bước theo thứ tự MISA', () => {
    expect(deriveProductionProgress({ order: order() }).map((s) => s.label)).toEqual([
      'Tiếp nhận',
      'Kiểm điều kiện',
      'Xác nhận',
      'Vật tư',
      'Lệnh gia công',
      'Có hàng',
      'KCS',
      'Nhập kho',
    ])
  })
})
