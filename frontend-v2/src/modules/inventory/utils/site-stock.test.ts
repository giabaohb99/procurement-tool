import { describe, expect, it } from 'vitest'

import { formatQuantity } from '@/shared/utils/format-money'
import {
  buildSubLedgerUrl,
  describeStockStatus,
  describeSubLineState,
  describeSubStock,
  formatCompactMoney,
  getFirstUsableSub,
  getMoveFromSub,
  pickDefectReasonCode,
  getSubAction,
  needsDefectTransfer,
  countBucketItems,
  groupSubBuckets,
  sortSubColumns,
} from './site-stock'
import { DEGO_CT, makeSub, MATRIX_ROWS, PORT, SLIM_CT } from './warehouse-site-fixture'

describe('sub warehouse columns', () => {
  it('keeps the user order and drops inactive sub warehouses', () => {
    const subs = [
      makeSub({ id: 3, code: 'C', name: 'C', sub_kind: 1, sort_order: 2 }),
      makeSub({ id: 1, code: 'A', name: 'A', sub_kind: 1, sort_order: 1 }),
      makeSub({ id: 2, code: 'B', name: 'B', sub_kind: 1, sort_order: 1, is_active: false }),
    ]
    expect(sortSubColumns(subs).map((sub) => sub.code)).toEqual(['A', 'C'])
  })


  it('picks the first usable sub warehouse for the create-doc button, or none', () => {
    expect(getFirstUsableSub(DEGO_CT.subs)?.code).toBe('NLDEGO')
    expect(getFirstUsableSub([makeSub({ id: 1, code: 'L', name: 'Lỗi', sub_kind: 3 })])).toBeUndefined()
    expect(getFirstUsableSub([])).toBeUndefined()
  })

  //  L6 (chạy thử phiếu kho 14/12): phiếu chuyển lỗi / hủy mở từ hộp D15 thiếu Loại nhập xuất, phải bấm thêm mấy bước.
  //  Plan 261219: vào Chờ hủy là Chuyển chờ hủy (loại quyết định ngăn đến), không còn Phát hiện lỗi.
  it('picks the reason of a defect transfer from the two ends', () => {
    expect(pickDefectReasonCode(1, 3)).toBe('PHAT_HIEN_LOI')
    expect(pickDefectReasonCode(2, 5)).toBe('CHUYEN_HUY')
    expect(pickDefectReasonCode(3, 5)).toBe('CHUYEN_HUY')
    expect(pickDefectReasonCode(3, 1)).toBe('XU_LY_XONG')
    expect(pickDefectReasonCode(5, 2)).toBe('XU_LY_XONG')
    expect(pickDefectReasonCode(1, 2)).toBe('')
    expect(pickDefectReasonCode(undefined, null)).toBe('')
  })

  //  N4 (rà phần B): hộp *Chuyển giữa kho con* mở ở kho con Dùng được đầu tiên dù nó trống, thủ kho phải đổi thêm một bước.
  it('opens the move dialog from the first usable sub that holds goods', () => {
    const emptyFirst = DEGO_CT.subs.map((sub) => (sub.id === 11 ? { ...sub, item_count: 0 } : sub))
    expect(getMoveFromSub(DEGO_CT.subs)?.code).toBe('NLDEGO')
    expect(getMoveFromSub(emptyFirst)?.code).toBe('VTBBDEGO')
  })

  it('falls back to the first usable sub, then to any active ledger sub, never to a stopped or ledger-off one', () => {
    const noCounts = DEGO_CT.subs.map((sub) => ({ ...sub, item_count: undefined }))
    expect(getMoveFromSub(noCounts)?.code).toBe('NLDEGO')
    const onlyDefect = [
      makeSub({ id: 1, code: 'H', name: 'Hủy', sub_kind: 5, uses_stock_ledger: false, item_count: 3 }),
      makeSub({ id: 2, code: 'U', name: 'Nguyên liệu', sub_kind: 1, is_active: false, item_count: 9 }),
      makeSub({ id: 3, code: 'L', name: 'Lỗi', sub_kind: 3, item_count: 0 }),
    ]
    expect(getMoveFromSub(onlyDefect)?.code).toBe('L')
    expect(getMoveFromSub([])).toBeUndefined()
  })

  it('offers QC done on pending, move out on defect and scrap, nothing elsewhere', () => {
    expect(getSubAction(2)).toBe('qc-done')
    expect(getSubAction(3)).toBe('move-out')
    expect(getSubAction(5)).toBe('move-out')
    expect(getSubAction(1)).toBeNull()
    expect(getSubAction(4)).toBeNull()
    expect(getSubAction(0)).toBeNull()
  })
})

describe('stock status cell', () => {
  it('shows the server short_qty as is, never recomputing it', () => {
    //  Tính tay ra 150, máy chủ trả 180: phải bày 180.
    expect(describeStockStatus(MATRIX_ROWS[0], formatQuantity)).toEqual({ tone: 'short', text: 'Thiếu 180' })
  })

  it('says enough when a minimum is set and nothing is short, including null short_qty', () => {
    expect(describeStockStatus(MATRIX_ROWS[1], formatQuantity).text).toBe('Đủ')
    expect(describeStockStatus({ ...MATRIX_ROWS[1], short_qty: null }, formatQuantity).text).toBe('Đủ')
  })

  it('says no minimum set, or pending only when nothing is usable yet', () => {
    const base = { min_qty: null, short_qty: null }
    expect(describeStockStatus({ ...base, usable_qty: 0, on_hand_qty: 100 }, formatQuantity).tone).toBe('pending')
    expect(describeStockStatus({ ...base, usable_qty: 0, on_hand_qty: 0 }, formatQuantity).text).toBe('Chưa đặt mức')
    expect(describeStockStatus({ ...base, usable_qty: 5, on_hand_qty: 5 }, formatQuantity).text).toBe('Chưa đặt mức')
  })

  it('treats a zero minimum as a real minimum, not as unset', () => {
    expect(describeStockStatus({ min_qty: 0, short_qty: 0, usable_qty: 0, on_hand_qty: 0 }, formatQuantity).text).toBe('Đủ')
  })
})

describe('ledger link of a sub warehouse', () => {
  const specs = [
    { key: 'wh', label: 'Kho', type: 'warehouse' as const },
    { key: 'sku', label: 'Mã hàng', type: 'product' as const },
  ]

  it('uses the parameter names the report spec declares', () => {
    expect(buildSubLedgerUrl(specs, 14, 501)).toBe('/inventory/ledger?wh=14&sku=501')
    expect(buildSubLedgerUrl(specs, 14)).toBe('/inventory/ledger?wh=14')
  })

  it('falls back to the bare ledger when the spec is not loaded', () => {
    expect(buildSubLedgerUrl(undefined, 14, 501)).toBe('/inventory/ledger')
  })
})

describe('compact money', () => {
  it('writes billions and millions short, hides missing values', () => {
    expect(formatCompactMoney(1_860_000_000)).toBe('1,86 tỷ')
    expect(formatCompactMoney(25_200_000)).toBe('25,2 triệu')
    expect(formatCompactMoney(433_200)).toBe('433.200 đ')
    expect(formatCompactMoney(null)).toBe('')
    expect(formatCompactMoney(undefined)).toBe('')
    expect(formatCompactMoney(Number.NaN)).toBe('')
  })
})

describe('describeSubStock', () => {
  it('prints the item count when the server sends it, even when has_stock disagrees', () => {
    expect(describeSubStock({ has_stock: false, item_count: 3 }, formatQuantity)).toBe('3 mã')
    expect(describeSubStock({ has_stock: true, item_count: 0 }, formatQuantity)).toBe('Trống')
  })

  it('falls back to has_stock when item_count is missing or null', () => {
    expect(describeSubStock({ has_stock: true }, formatQuantity)).toBe('Có hàng')
    expect(describeSubStock({ has_stock: false, item_count: null }, formatQuantity)).toBe('Trống')
  })
})

describe('describeSubLineState', () => {
  it('says what waits in the defect and scrap sub warehouses, nothing elsewhere', () => {
    expect(describeSubLineState(3)).toBe('Chờ xử lý')
    expect(describeSubLineState(5)).toBe('Chờ tiêu hủy')
    for (const kind of [0, 1, 2, 4, 99]) expect(describeSubLineState(kind)).toBe('')
  })
})

describe('needsDefectTransfer (D15, N4-1)', () => {
  it('sends any move touching a defect or scrap sub to a transfer doc, whichever end it is', () => {
    for (const [from, to] of [
      [3, 1],
      [5, 1],
      [1, 3],
      [1, 5],
      [3, 5],
      [5, 3],
    ]) {
      expect(needsDefectTransfer(from, to)).toBe(true)
    }
  })

  it('records internally only when both ends are normal subs, including an unknown end', () => {
    expect(needsDefectTransfer(1, 1)).toBe(false)
    expect(needsDefectTransfer(1, 2)).toBe(false)
    expect(needsDefectTransfer(4, 1)).toBe(false)
    expect(needsDefectTransfer(undefined, null)).toBe(false)
    expect(needsDefectTransfer(0, 1)).toBe(false)
  })
})

describe('groupSubBuckets (bao-CR-810 slim bins, mockup 16/12 frame 1)', () => {
  const keys = (subs = SLIM_CT.subs, ids?: number[] | null) => groupSubBuckets(subs, ids).map((bucket) => bucket.key)

  it('makes one column per kind in the fixed order usable, defect, scrap, held, whatever the user order', () => {
    const reversed = [...SLIM_CT.subs].map((sub, index) => ({ ...sub, sort_order: 10 - index }))
    expect(keys(reversed)).toEqual(['kind-1', 'kind-3', 'kind-5'])
    const [usable] = groupSubBuckets(SLIM_CT.subs)
    expect(usable).toMatchObject({ kind: 1, field: 'usable_qty', counted: true })
  })

  it('merges the old usable sub warehouses of an old site into one usable column', () => {
    const buckets = groupSubBuckets(DEGO_CT.subs)
    expect(buckets.map((bucket) => bucket.key)).toEqual(['kind-1', 'kind-2', 'kind-3', 'kind-5'])
    expect(buckets[0].subs.map((sub) => sub.code)).toEqual(['NLDEGO', 'VTBBDEGO', 'TPDEGO'])
    //  Chờ hủy không tính theo cờ máy chủ.
    expect(buckets[3]).toMatchObject({ field: 'scrap_qty', counted: false })
  })

  it('shows an inactive bin that still has a column on the server, and hides an active one the server left out', () => {
    const subs = SLIM_CT.subs.map((sub) => (sub.id === 42 ? { ...sub, is_active: false } : sub))
    expect(keys(subs)).toEqual(['kind-1', 'kind-5'])
    expect(keys(subs, [41, 42])).toEqual(['kind-1', 'kind-3'])
  })

  it('falls back to the active bins when the server column list is missing or empty', () => {
    expect(keys(SLIM_CT.subs, null)).toEqual(['kind-1', 'kind-3', 'kind-5'])
    expect(keys(SLIM_CT.subs, [])).toEqual(['kind-1', 'kind-3', 'kind-5'])
  })

  it('gives every bin of an unknown kind its own column with no summed field', () => {
    const odd = makeSub({ id: 99, code: 'LA', name: 'Loại lạ', sub_kind: 0 })
    const buckets = groupSubBuckets([...SLIM_CT.subs, odd])
    expect(buckets.at(-1)).toMatchObject({ key: 'sub-99', field: null, kind: 0 })
    //  Kho cảng: hai ngăn có loại thì vẫn gộp theo loại như kho thường.
    expect(groupSubBuckets(PORT.subs).map((bucket) => bucket.field)).toEqual(['usable_qty', 'pending_qc_qty'])
  })

  it('returns no column for a site without any bin', () => {
    expect(groupSubBuckets([])).toEqual([])
  })

  it('counts items of a bucket from item_count, falling back to the stock flag for an old server', () => {
    const [usable] = groupSubBuckets(DEGO_CT.subs)
    //  40 + 1250 + (không có item_count nhưng có hàng: 1).
    expect(countBucketItems(usable)).toBe(1291)
    const empty = groupSubBuckets([makeSub({ id: 1, code: 'L', name: 'Lỗi', sub_kind: 3 })])[0]
    expect(countBucketItems(empty)).toBe(0)
  })
})
