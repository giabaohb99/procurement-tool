import { describe, expect, it } from 'vitest'

import { formatViewDuration } from './format-view-duration'

describe('formatViewDuration', () => {
  it.each([
    [0, '0 giây'],
    [45, '45 giây'],
    [59.6, '1 phút'],
    [60, '1 phút'],
    [720, '12 phút'],
    [3_900, '1 giờ 05 phút'],
    [7_260, '2 giờ 01 phút'],
    [-5, '0 giây'],
    [NaN, '0 giây'],
    [null, '0 giây'],
    [undefined, '0 giây'],
  ])('%s -> %s', (input, expected) => {
    expect(formatViewDuration(input as number)).toBe(expected)
  })
})
