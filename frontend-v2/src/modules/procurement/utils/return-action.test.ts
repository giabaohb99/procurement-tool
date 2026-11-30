// bao-CR-498 — một nút "Trả về" phải đi đúng đường theo hai cờ backend, không đoán.
import { describe, expect, it } from 'vitest'

import { departmentReturnLabels, RETURN_TARGET_LABELS, resolveReturnAction } from './return-action'

describe('resolveReturnAction', () => {
  it('asks the user only when BOTH paths are open', () => {
    expect(resolveReturnAction(true, true)).toBe('choose')
  })

  it('goes straight to the single open path', () => {
    expect(resolveReturnAction(true, false)).toBe('requester')
    expect(resolveReturnAction(false, true)).toBe('department')
  })

  it('hides the button when no path is open', () => {
    expect(resolveReturnAction(false, false)).toBeNull()
  })
})

/** duoc-CR-803 lượt 9 — YCMH trả về phòng xử lý TRƯỚC ĐÓ, nhãn nêu đúng tên phòng. */
describe('departmentReturnLabels', () => {
  it('names the previous handling department when the backend sends one', () => {
    const labels = departmentReturnLabels('Ban Giám đốc')
    expect(labels.title).toBe('Trả về Ban Giám đốc')
    expect(labels.description).toContain('phòng Ban Giám đốc (phòng xử lý trước đó) nhận lại phiếu')
  })

  it('keeps the old purchasing wording without a name (survey requests, older backend)', () => {
    expect(departmentReturnLabels()).toEqual(RETURN_TARGET_LABELS.department)
    expect(departmentReturnLabels('  ')).toEqual(RETURN_TARGET_LABELS.department)
  })
})
