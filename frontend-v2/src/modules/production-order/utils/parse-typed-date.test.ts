import { describe, expect, it } from 'vitest'

import { formatIsoDate, parseTypedDate, todayIso } from './parse-typed-date'

const TODAY = '2026-12-26'
const ok = (value: string) => ({ ok: true, value })

describe('parseTypedDate', () => {
  it('gõ thiếu năm lấy năm gần hôm nay nhất', () => {
    expect(parseTypedDate('5/1', TODAY)).toEqual(ok('2027-01-05'))
    expect(parseTypedDate('20/12', TODAY)).toEqual(ok('2026-12-20'))
    expect(parseTypedDate('30/6', TODAY)).toEqual(ok('2026-06-30'))
    expect(parseTypedDate('15/01', '2027-12-30')).toEqual(ok('2028-01-15'))
    expect(parseTypedDate('28/12', '2027-01-03')).toEqual(ok('2026-12-28'))
  })

  it('nhận năm hai hoặc bốn chữ số và nhiều dấu ngăn', () => {
    expect(parseTypedDate('05-01-27', TODAY)).toEqual(ok('2027-01-05'))
    expect(parseTypedDate('5.1.2027', TODAY)).toEqual(ok('2027-01-05'))
    expect(parseTypedDate(' 05/01/2027 ', TODAY)).toEqual(ok('2027-01-05'))
    expect(parseTypedDate('2027-01-05', TODAY)).toEqual(ok('2027-01-05'))
  })

  it('ô rỗng là hợp lệ và trả rỗng', () => {
    expect(parseTypedDate('', TODAY)).toEqual(ok(''))
    expect(parseTypedDate('   ', TODAY)).toEqual(ok(''))
  })

  it('ngày không có thật hay chữ lạ là sai', () => {
    for (const text of ['31/02/2027', '29/2/2027', '0/1', '32/1', '5/13', 'abc', '5/1/202', '5//1', '2027-02-30']) {
      expect(parseTypedDate(text, TODAY)).toEqual({ ok: false })
    }
  })

  it('29/2 thiếu năm chỉ rơi vào năm nhuận gần nhất trong ba năm', () => {
    expect(parseTypedDate('29/2', '2027-12-26')).toEqual(ok('2028-02-29'))
    expect(parseTypedDate('29/2', '2026-06-01')).toEqual({ ok: false })
  })
})

describe('formatIsoDate', () => {
  it('đổi sang dd/mm/yyyy, rỗng thì trả rỗng', () => {
    expect(formatIsoDate('2027-01-05')).toBe('05/01/2027')
    expect(formatIsoDate('')).toBe('')
    expect(formatIsoDate(null)).toBe('')
    expect(formatIsoDate('05/01/2027')).toBe('')
  })

  it('hôm nay theo giờ Việt Nam (plan điều 39): 18:30 giờ quốc tế ngày 31/12 đã là 01/01 ở Việt Nam', () => {
    expect(todayIso(new Date('2026-12-31T18:30:00Z'))).toBe('2027-01-01')
    expect(todayIso(new Date('2026-12-31T16:59:00Z'))).toBe('2026-12-31')
  })
})
