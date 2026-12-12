import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { CountedQtyInput } from './counted-qty-input'

function Harness({ onChange, initial = null }: { onChange: (value: number | null) => void; initial?: number | null }) {
  const [value, setValue] = useState<number | null>(initial)
  return (
    <CountedQtyInput
      ariaLabel="Số đếm"
      value={value}
      onChange={(next) => {
        setValue(next)
        onChange(next)
      }}
    />
  )
}

describe('CountedQtyInput', () => {
  it('writes the count on every keystroke without waiting for blur', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    render(<Harness onChange={onChange} />)

    await user.type(screen.getByLabelText('Số đếm'), '95')

    expect(onChange).toHaveBeenLastCalledWith(95)
    expect(screen.getByLabelText('Số đếm')).toHaveValue('95')
  })

  it('clearing means not counted yet, typing 0 means counted zero', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    render(<Harness onChange={onChange} initial={12} />)
    const input = screen.getByLabelText('Số đếm')

    await user.clear(input)
    expect(onChange).toHaveBeenLastCalledWith(null)

    await user.type(input, '0')
    expect(onChange).toHaveBeenLastCalledWith(0)
  })

  it('Enter commits and shows the formatted number', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    render(<Harness onChange={onChange} />)
    const input = screen.getByLabelText('Số đếm')

    await user.type(input, '1200{Enter}')

    expect(onChange).toHaveBeenLastCalledWith(1200)
    expect(input).toHaveValue('1.200')
  })

  it('keeps the typed count when the input unmounts mid-edit', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    const { unmount } = render(<Harness onChange={onChange} />)

    await user.type(screen.getByLabelText('Số đếm'), '7')
    unmount()

    expect(onChange).toHaveBeenLastCalledWith(7)
  })
})
