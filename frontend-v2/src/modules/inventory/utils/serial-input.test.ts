import { describe, expect, it } from 'vitest'

import {
  appendSerials,
  duplicateKeys,
  MAX_SERIALS_PER_DOC,
  MAX_SERIALS_PER_LINE,
  scannedSerial,
  serialCountLabel,
  serialNotes,
  serialTotalError,
  splitPastedSerials,
  uniqueSerials,
  withSerialInfo,
} from './serial-input'

/** Hộp nhập số seri (bao-CR-810, thiết kế 08 mục 3.6; hợp đồng seri mục 1, 3): chỉ nhắc, không chặn. */
describe('serial input', () => {
  it('compares like the server: trimmed, case-insensitive, keeping the first spelling', () => {
    expect([...duplicateKeys(['SN-1', ' sn-1 ', 'SN-2'])]).toEqual(['sn-1'])
    expect(uniqueSerials([' SN-1 ', 'sn-1', '', 'SN-2'])).toEqual(['SN-1', 'SN-2'])
  })

  it('counts the serials and the duplicates in plain words', () => {
    expect(serialCountLabel([])).toBe('Chưa có seri')
    expect(serialCountLabel(['SN-1', 'SN-2'])).toBe('Đã có 2 seri')
    expect(serialCountLabel(['SN-1', 'sn-1', 'SN-2'])).toBe('Đã có 3 seri, 1 số trùng')
  })

  it('notes a duplicate and a serial already sitting in another warehouse', () => {
    const info = withSerialInfo({}, [
      { serial_no: 'SN-1', duplicate: false, location: 'Kho cảng', status: 1 },
      { serial_no: 'SN-2', duplicate: false, location: null, status: null },
    ])
    const dup = duplicateKeys(['SN-1', 'SN-1', 'SN-2'])
    expect(serialNotes('sn-1', dup, info)).toEqual(['trùng', 'đang ở Kho cảng'])
    expect(serialNotes('SN-2', dup, info)).toEqual([])
    //  P3: dòng lấy hàng ra, chân chuyển kho: seri đang nằm trong kho là đúng, chỉ còn nhắc trùng.
    expect(serialNotes('sn-1', dup, info, false)).toEqual(['trùng'])
  })

  it('takes one scan per Enter, skipping blanks and refusing a serial that is too long', () => {
    expect(scannedSerial('  SN-9 ')).toEqual({ serial: 'SN-9', error: null })
    expect(scannedSerial('   ')).toEqual({ serial: null, error: null })
    expect(scannedSerial('x'.repeat(81)).error).toBe('Số seri dài quá 80 ký tự')
  })

  it('splits pasted text like the server: by marks when there are any, by spaces only when there are none (W1)', () => {
    expect(splitPastedSerials('SN 001, SN 002;SN 003')).toEqual(['SN 001', 'SN 002', 'SN 003'])
    expect(splitPastedSerials('SN 001\r\nSN 002\r\n')).toEqual(['SN 001', 'SN 002'])
    expect(splitPastedSerials('A1\tA2')).toEqual(['A1', 'A2'])
    //  Xuống dòng ở cuối đoạn dán không phải dấu tách.
    expect(splitPastedSerials('  A1 A2  A3\n')).toEqual(['A1', 'A2', 'A3'])
    expect(splitPastedSerials(' ,\n; ')).toEqual([])
  })

  it('blocks a receipt with more serials than one document may hold, counting each line without repeats', () => {
    const line = Array.from({ length: MAX_SERIALS_PER_LINE }, (_, i) => `S${i}`)
    expect(serialTotalError([line, line, line, line])).toBeNull()
    expect(serialTotalError([line, line, line, line, ['X1', 'x1']])).toBe(
      `Lần nhận có ${MAX_SERIALS_PER_DOC + 1} seri, quá ${MAX_SERIALS_PER_DOC}; tách bớt sang lần nhận khác`,
    )
    expect(serialTotalError([line, line, line, line, ['X1']], 'doc')).toBe(
      `Phiếu có ${MAX_SERIALS_PER_DOC + 1} seri, quá ${MAX_SERIALS_PER_DOC}; tách bớt sang phiếu khác`,
    )
  })

  it('never goes over the line limit, and says how many were dropped', () => {
    const near = Array.from({ length: MAX_SERIALS_PER_LINE - 1 }, (_, i) => `S${i}`)
    const { serials, dropped } = appendSerials(near, ['X1', 'X2', 'X3'])
    expect(serials).toHaveLength(MAX_SERIALS_PER_LINE)
    expect(serials.at(-1)).toBe('X1')
    expect(dropped).toBe(2)
  })
})
