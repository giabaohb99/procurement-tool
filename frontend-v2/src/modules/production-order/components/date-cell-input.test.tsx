import { fireEvent, render, screen } from '@testing-library/react'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { DateCellInput } from './date-cell-input'

const TODAY = '2026-12-26'

function setup(initial = '', onChange = vi.fn(), onInvalidChange = vi.fn()) {
  render(<DateCellInput value={initial} onChange={onChange} onInvalidChange={onInvalidChange} today={TODAY} aria-label="Ngày cần" />)
  return { input: screen.getByLabelText('Ngày cần') as HTMLInputElement, onChange, onInvalidChange }
}

describe('DateCellInput', () => {
  it('hiện ngày dạng dd/mm/yyyy', () => {
    const { input } = setup('2027-01-05')
    expect(input.value).toBe('05/01/2027')
  })

  it('gõ thiếu năm rồi rời ô: lưu ngày đủ và vẽ lại đủ năm', () => {
    const { input, onChange } = setup()
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '5/1' } })
    fireEvent.blur(input)
    expect(onChange).toHaveBeenCalledWith('2027-01-05')
    expect(input.value).toBe('05/01/2027')
  })

  it('Enter cũng lưu, không gửi form cha', () => {
    const onSubmit = vi.fn((event: Event) => event.preventDefault())
    const onChange = vi.fn()
    render(
      <form onSubmit={(event) => onSubmit(event.nativeEvent)}>
        <DateCellInput value="" onChange={onChange} today={TODAY} aria-label="Ngày" />
      </form>,
    )
    const input = screen.getByLabelText('Ngày')
    fireEvent.change(input, { target: { value: '20/12' } })
    fireEvent.keyDown(input, { key: 'Enter' })
    expect(onChange).toHaveBeenCalledWith('2026-12-20')
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('gõ sai: viền đỏ, giữ chữ, không lưu; sửa đúng thì hết đỏ', () => {
    const { input, onChange, onInvalidChange } = setup('2027-01-05')
    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '31/02/2027' } })
    fireEvent.blur(input)
    expect(onChange).not.toHaveBeenCalled()
    expect(input.value).toBe('31/02/2027')
    expect(input).toHaveAttribute('aria-invalid', 'true')
    expect(onInvalidChange).toHaveBeenLastCalledWith(true)

    fireEvent.focus(input)
    fireEvent.change(input, { target: { value: '28/02/2027' } })
    fireEvent.blur(input)
    expect(onChange).toHaveBeenCalledWith('2027-02-28')
    expect(input).not.toHaveAttribute('aria-invalid')
    expect(onInvalidChange).toHaveBeenLastCalledWith(false)
  })

  it('xóa trắng là bỏ ngày', () => {
    const { input, onChange } = setup('2027-01-05')
    fireEvent.change(input, { target: { value: '' } })
    fireEvent.blur(input)
    expect(onChange).toHaveBeenCalledWith('')
  })

  it('rời ô không đổi gì thì không gọi lưu', () => {
    const { input, onChange } = setup('2027-01-05')
    fireEvent.focus(input)
    fireEvent.blur(input)
    expect(onChange).not.toHaveBeenCalled()
  })

  it('giá trị đổi từ ngoài thì vẽ lại chữ', () => {
    function Host() {
      const [value, setValue] = useState('2027-01-05')
      return (
        <>
          <DateCellInput value={value} onChange={setValue} today={TODAY} aria-label="Ngày" />
          <button type="button" onClick={() => setValue('2027-03-01')}>
            Đổi
          </button>
        </>
      )
    }
    render(<Host />)
    fireEvent.click(screen.getByText('Đổi'))
    expect((screen.getByLabelText('Ngày') as HTMLInputElement).value).toBe('01/03/2027')
  })
})
