import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { Dialog, DialogContent, DialogTitle } from '@/shared/ui/dialog'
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

  describe('sổ lịch', () => {
    const calendar = () => document.querySelector('[data-slot="popover-content"]')
    const day = (label: string) => [...calendar()!.querySelectorAll('td button')].find((el) => el.textContent === label) as HTMLElement

    it('bấm vào ô là sổ lịch, con trỏ vẫn ở ô để gõ', async () => {
      const user = userEvent.setup()
      const { input } = setup('2027-01-05')
      await user.click(input)
      expect(calendar()).not.toBeNull()
      expect(input).toHaveFocus()
      await user.clear(input)
      await user.type(input, '9/2/2027')
      expect(calendar()).not.toBeNull()
      expect(calendar()).toHaveTextContent(/2027/)
    })

    it('chọn ngày: lưu đúng một lần, đóng lịch', async () => {
      const user = userEvent.setup()
      const { input, onChange } = setup('2027-01-05')
      await user.click(input)
      await user.click(day('20'))
      expect(onChange).toHaveBeenCalledTimes(1)
      expect(onChange).toHaveBeenCalledWith('2027-01-20')
      expect(input.value).toBe('20/01/2027')
      expect(calendar()).toBeNull()
    })

    it('đang gõ dở mà bấm chọn trên lịch: chỉ lưu ngày vừa chọn, không báo sai chữ gõ dở', async () => {
      const user = userEvent.setup()
      const { input, onChange, onInvalidChange } = setup('2027-01-05')
      await user.click(input)
      await user.clear(input)
      await user.type(input, '1')
      await user.click(day('20'))
      expect(onChange.mock.calls).toEqual([['2027-01-20']])
      expect(onInvalidChange).not.toHaveBeenCalledWith(true)
    })

    it('bấm lại đúng ngày đang chọn: đóng lịch, không xóa ngày', async () => {
      const user = userEvent.setup()
      const { input, onChange } = setup('2027-01-05')
      await user.click(input)
      await user.click(day('5'))
      expect(onChange).not.toHaveBeenCalled()
      expect(input.value).toBe('05/01/2027')
    })

    it('Esc đóng lịch mà không đóng hộp thoại chứa nó', async () => {
      const user = userEvent.setup()
      const onOpenChange = vi.fn()
      render(
        <Dialog open onOpenChange={onOpenChange}>
          <DialogContent>
            <DialogTitle>Hộp</DialogTitle>
            <DateCellInput value="2027-01-05" onChange={vi.fn()} today={TODAY} aria-label="Ngày trong hộp" />
          </DialogContent>
        </Dialog>,
      )
      const input = screen.getByLabelText('Ngày trong hộp')
      await user.click(input)
      expect(calendar()).not.toBeNull()
      await user.keyboard('{Escape}')
      expect(calendar()).toBeNull()
      expect(onOpenChange).not.toHaveBeenCalled()
    })

    it('Tab tới ô thường thì sổ; ô trong lưới dày thì không, bấm chuột mới sổ', async () => {
      const user = userEvent.setup()
      render(
        <>
          <DateCellInput value="" onChange={vi.fn()} aria-label="Thường" />
          <DateCellInput value="" onChange={vi.fn()} denseGrid aria-label="Lưới" />
        </>,
      )
      await user.tab()
      expect(screen.getByLabelText('Thường')).toHaveAttribute('aria-expanded', 'true')
      await user.tab()
      expect(screen.getByLabelText('Lưới')).toHaveFocus()
      expect(calendar()).toBeNull()
      await user.click(screen.getByLabelText('Lưới'))
      expect(calendar()).not.toBeNull()
    })
  })
})
