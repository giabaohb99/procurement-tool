import { describe, expect, it } from 'vitest'

import type { ProductionOrderLineBatch } from '../types/production-order'
import { summarizeReceipts, sumBatchQty, validateBatches } from './receipt-history'

function batch(over: Partial<ProductionOrderLineBatch> = {}): ProductionOrderLineBatch {
  return {
    ready_date: null,
    ready_qty: 0,
    received_date: null,
    received_qty: 0,
    note: '',
    committed_date: null,
    std_days: 0,
    ...over,
  }
}

describe('summarizeReceipts', () => {
  it('chưa có lần nào (rỗng hoặc undefined) thì chuỗi rỗng', () => {
    expect(summarizeReceipts(undefined)).toBe('')
    expect(summarizeReceipts([])).toBe('')
  })

  it('chỉ kể lần có nhận, số lần giữ theo thứ tự lần sản xuất', () => {
    const rows = [
      batch({ ready_qty: 100, received_qty: 0 }),
      batch({ ready_qty: 50, received_date: '2026-12-12', received_qty: 50 }),
    ]
    expect(summarizeReceipts(rows)).toBe('L2 12/12/2026: 50')
  })

  it('có ngày nhận mà SL 0 vẫn kể (đã hẹn nhận); có số mà chưa ghi ngày thì bỏ phần ngày', () => {
    const rows = [batch({ received_date: '2026-12-01' }), batch({ received_qty: 30 })]
    expect(summarizeReceipts(rows)).toBe('L1 01/12/2026: 0 · L2: 30')
  })

  it('ưu tiên batch_no của máy chủ khi có', () => {
    expect(summarizeReceipts([batch({ batch_no: 4, received_qty: 1 })])).toBe('L4: 1')
  })

  it('số lạ từ máy chủ (chuỗi rỗng, NaN) coi như chưa nhận', () => {
    const rows = [batch({ received_qty: Number.NaN }), batch({ received_qty: '' as unknown as number })]
    expect(summarizeReceipts(rows)).toBe('')
  })
})

describe('validateBatches', () => {
  it('bảng rỗng là hợp lệ (xóa hết các lần)', () => {
    expect(validateBatches([])).toBe('')
  })

  it('chặn tổng nhận vượt tổng sẵn kho — đúng luật máy chủ', () => {
    const rows = [batch({ ready_qty: 10, received_qty: 10 }), batch({ ready_qty: 5, received_qty: 6 })]
    expect(validateBatches(rows)).toMatch(/vượt tổng SL sẵn kho/)
  })

  it('nhận đúng bằng sẵn kho thì cho qua', () => {
    expect(validateBatches([batch({ ready_qty: 10, received_qty: 10 })])).toBe('')
  })

  it('chặn số âm và chỉ ra đúng lần', () => {
    expect(validateBatches([batch({ ready_qty: 1 }), batch({ ready_qty: -1 })])).toBe('Lần 2: số lượng không được âm')
  })

  it('chặn lần trống trơn (chỉ khoảng trắng ở ghi chú cũng là trống)', () => {
    expect(validateBatches([batch({ note: '   ' })])).toMatch(/^Lần 1 đang trống/)
    expect(validateBatches([batch({ note: 'Hẹn tuần sau' })])).toBe('')
  })

  it('lần chỉ có ngày cam kết giao (Kinh doanh / điều phối hẹn trước) không bị coi là trống', () => {
    expect(validateBatches([batch({ committed_date: '2026-12-20' })])).toBe('')
  })

  it('ghi chú null từ máy chủ cũ không làm vỡ phép kiểm', () => {
    expect(validateBatches([batch({ note: null as unknown as string })])).toMatch(/^Lần 1 đang trống/)
  })

  it('cộng tổng bỏ qua số lạ', () => {
    expect(sumBatchQty([batch({ ready_qty: 2.5 }), batch({ ready_qty: Number.NaN })], 'ready_qty')).toBe(2.5)
  })
})
