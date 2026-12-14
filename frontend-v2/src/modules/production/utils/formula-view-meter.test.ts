import { describe, expect, it } from 'vitest'

import { createFormulaViewMeter, MAX_DELTA_MS } from './formula-view-meter'

function setup(initial = { visible: true, focused: true }, idleMs = 120_000) {
  let t = 1_000
  const meter = createFormulaViewMeter(() => t, initial, idleMs)
  return { meter, tick: (ms: number) => void (t += ms) }
}

describe('formula-view-meter', () => {
  it('tab hiện và có tiêu điểm: hiện và chủ động cùng tăng', () => {
    const { meter, tick } = setup()
    tick(30_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 30_000, visible_ms: 30_000 })
  })

  it('tab ẩn: không tính gì; hiện lại tính tiếp', () => {
    const { meter, tick } = setup()
    tick(10_000)
    meter.setVisible(false)
    tick(50_000)
    meter.setVisible(true)
    tick(5_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 15_000, visible_ms: 15_000 })
  })

  it('mất tiêu điểm: vẫn hiện trên màn nhưng không chủ động', () => {
    const { meter, tick } = setup()
    meter.setFocused(false)
    tick(20_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 0, visible_ms: 20_000 })
  })

  it('im quá 120 giây thì thôi tính chủ động; thao tác lại thì tính tiếp', () => {
    const { meter, tick } = setup()
    tick(200_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 120_000, visible_ms: MAX_DELTA_MS })
    // phần dư 80 giây còn trong hiện trên màn, chưa chủ động
    meter.markInput()
    tick(10_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 10_000, visible_ms: 90_000 })
  })

  it('kẹp 120000 mỗi lần gửi, phần dư giữ cho lần sau', () => {
    const { meter, tick } = setup()
    for (let i = 0; i < 5; i++) {
      tick(50_000)
      meter.markInput()
    }
    expect(meter.takeDelta()).toEqual({ active_ms: MAX_DELTA_MS, visible_ms: MAX_DELTA_MS })
    expect(meter.takeDelta().visible_ms).toBe(MAX_DELTA_MS)
    expect(meter.takeDelta().visible_ms).toBe(10_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 0, visible_ms: 0 })
  })

  it('chủ động không bao giờ vượt hiện trên màn', () => {
    const { meter, tick } = setup()
    tick(7_300)
    const d = meter.takeDelta()
    expect(d.active_ms).toBeLessThanOrEqual(d.visible_ms)
  })

  it('restore trả phần đo về khi máy chủ không nhận', () => {
    const { meter, tick } = setup()
    tick(30_000)
    const d = meter.takeDelta()
    meter.restore(d)
    tick(30_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 60_000, visible_ms: 60_000 })
  })

  it('đồng hồ lùi không tạo số âm', () => {
    let t = 5_000
    const meter = createFormulaViewMeter(() => t, { visible: true, focused: true })
    t = 1_000
    expect(meter.takeDelta()).toEqual({ active_ms: 0, visible_ms: 0 })
  })

  it('đổi ngưỡng im lặng', () => {
    const { meter, tick } = setup({ visible: true, focused: true }, 120_000)
    meter.setIdleMs(10_000)
    tick(60_000)
    expect(meter.takeDelta()).toEqual({ active_ms: 10_000, visible_ms: 60_000 })
  })
})
