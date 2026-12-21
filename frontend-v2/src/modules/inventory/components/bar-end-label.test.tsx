import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { BarEndLabel } from './bar-end-label'

const format = (value: unknown) => `${String(value)} tr đ`

function renderLabel(props: Omit<Parameters<typeof BarEndLabel>[0], 'format'>) {
  return render(
    <svg>
      <BarEndLabel {...props} format={format} />
    </svg>,
  ).container.querySelector('text')
}

describe('BarEndLabel', () => {
  //  N17 lượt đầu (dev 21/12/2026): dùng thẳng x, y của phần thanh nên nhãn nằm ở ĐẦU thanh, phía trên.
  it('draws the total after the end of the bar part, vertically centred, never at the bar start', () => {
    const text = renderLabel({ x: 120, y: 40, width: 185, height: 22, value: 285.1 })
    expect(text).not.toBeNull()
    expect(text?.getAttribute('x')).toBe('310')
    expect(text?.getAttribute('y')).toBe('51')
    expect(text?.getAttribute('x')).not.toBe('120')
    expect(text?.textContent).toBe('285.1 tr đ')
  })

  it('keeps the total on one line as plain svg text without a wrapping width', () => {
    const text = renderLabel({ x: 0, y: 0, width: 10, height: 20, value: 1 })
    expect(text?.querySelectorAll('tspan')).toHaveLength(0)
    expect(text?.hasAttribute('width')).toBe(false)
  })

  it('draws nothing for parts that do not carry the total', () => {
    expect(renderLabel({ x: 0, y: 0, width: 10, height: 20, value: null })).toBeNull()
    expect(renderLabel({ x: 0, y: 0, width: 10, height: 20, value: undefined })).toBeNull()
  })

  it('accepts string coordinates and a zero-width part', () => {
    const text = renderLabel({ x: '50', y: '10', width: '0', height: '20', value: 0 })
    expect(text?.getAttribute('x')).toBe('55')
    expect(text?.getAttribute('y')).toBe('20')
    expect(text?.textContent).toBe('0 tr đ')
  })
})
