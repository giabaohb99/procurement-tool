import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'

import {
  DEFAULT_MAX_DECIMALS,
  formatNumberVn,
  groupTypedNumber,
  NumberInput,
  parseNumberVn,
  PRICE_MAX_DECIMALS,
} from './number-input'

describe('formatNumberVn', () => {
  it('groups thousands with dots the way Vietnamese documents do', () => {
    expect(formatNumberVn(3500000)).toBe('3.500.000')
    expect(formatNumberVn(35000)).toBe('35.000')
    expect(formatNumberVn(1000)).toBe('1.000')
  })

  it('uses a comma for the decimal part', () => {
    expect(formatNumberVn(1250.5)).toBe('1.250,5')
    expect(formatNumberVn(1668.182, true, PRICE_MAX_DECIMALS)).toBe('1.668,182')
  })

  //  Ô trống dễ đọc hơn ô đầy số 0 — cả bảng 27 cột mà cột nào cũng "0" thì
  //  không phân biệt được "chưa nhập" với "bằng không".
  it('shows an empty box instead of a lone zero', () => {
    expect(formatNumberVn(0)).toBe('')
    expect(formatNumberVn(NaN)).toBe('')
  })

  it('rounds to whole numbers when decimals are turned off', () => {
    expect(formatNumberVn(1250.7, false)).toBe('1.251')
  })

  it('cuts the tail at maxDecimals instead of spilling every digit', () => {
    expect(formatNumberVn(1.23456)).toBe('1,235')
    expect(formatNumberVn(1.23456, true, PRICE_MAX_DECIMALS)).toBe('1,2346')
  })
})

describe('parseNumberVn', () => {
  it('reads back exactly what formatNumberVn wrote', () => {
    expect(parseNumberVn('3.500.000')).toBe(3500000)
    expect(parseNumberVn('1.250,5')).toBe(1250.5)
  })

  it('treats a bare typed number as thousands-free', () => {
    expect(parseNumberVn('35000')).toBe(35000)
  })

  it('gives 0 for anything that is not a number', () => {
    expect(parseNumberVn('')).toBe(0)
    expect(parseNumberVn('abc')).toBe(0)
    expect(parseNumberVn(',')).toBe(0)
    expect(parseNumberVn('.')).toBe(0)
  })

  //  Không có ô số nào của chứng từ mang nghĩa khi âm, và dấu trừ lọt lên server
  //  thì thành tiền âm trong sổ công nợ.
  it('refuses negative amounts', () => {
    expect(parseNumberVn('-500')).toBe(500)
  })

  it('keeps only one decimal separator when the user types two commas', () => {
    expect(parseNumberVn('1,2,3')).toBe(1.23)
  })

  it('drops the decimal part entirely when decimals are off', () => {
    expect(parseNumberVn('1.250,75', false)).toBe(125075)
    expect(parseNumberVn('18', false)).toBe(18)
  })

  it('cuts extra decimals rather than sending a longer number than the column holds', () => {
    expect(parseNumberVn('1,23456')).toBe(1.235)
    expect(parseNumberVn('1,23456', true, PRICE_MAX_DECIMALS)).toBe(1.2346)
  })

  it('survives a huge number without turning into scientific notation', () => {
    expect(parseNumberVn('999.999.999.999')).toBe(999999999999)
  })
})

describe('groupTypedNumber', () => {
  it('groups thousands and leaves an unfinished decimal part alone', () => {
    expect(groupTypedNumber('12000')).toBe('12.000')
    expect(groupTypedNumber('1234567,')).toBe('1.234.567,')
    expect(groupTypedNumber('1234,50')).toBe('1.234,50')
    expect(groupTypedNumber('0012')).toBe('12')
    expect(groupTypedNumber('')).toBe('')
    expect(groupTypedNumber('12,5', false)).toBe('12')
  })
})

describe('NumberInput grouping while typing', () => {
  function Harness({ onValue }: { onValue?: (value: number) => void }) {
    const [value, setValue] = useState(0)
    return <NumberInput groupWhileTyping value={value} onChange={(next) => { setValue(next); onValue?.(next) }} />
  }

  it('shows the dots before the box loses focus and reports the real number', async () => {
    const onValue = vi.fn()
    render(<Harness onValue={onValue} />)
    const box = screen.getByRole('textbox')
    await userEvent.type(box, '12000')
    expect(box).toHaveValue('12.000')
    expect(onValue).toHaveBeenLastCalledWith(12000)
    await userEvent.type(box, '00,5')
    expect(box).toHaveValue('1.200.000,5')
    expect(onValue).toHaveBeenLastCalledWith(1200000.5)
  })

  it('keeps the caret in place when editing the middle, even when deleting a dot', async () => {
    render(<Harness />)
    const box = screen.getByRole<HTMLInputElement>('textbox')
    await userEvent.type(box, '12000')
    await userEvent.type(box, '3', { initialSelectionStart: 1, initialSelectionEnd: 1 })
    expect(box).toHaveValue('132.000')
    expect(box.selectionStart).toBe(2)
    await userEvent.type(box, '{Backspace}', { initialSelectionStart: 4, initialSelectionEnd: 4 })
    expect(box).toHaveValue('132.000')
    expect(box.selectionStart).toBe(3)
  })
})

describe('NumberInput', () => {
  it('shows the formatted number while the box is idle', () => {
    render(<NumberInput value={3500000} onChange={vi.fn()} />)
    expect(screen.getByRole('textbox')).toHaveValue('3.500.000')
  })

  it('reports the parsed number as the user types', async () => {
    const onChange = vi.fn()
    render(<NumberInput value={0} onChange={onChange} />)
    await userEvent.type(screen.getByRole('textbox'), '35000')
    expect(onChange).toHaveBeenLastCalledWith(35000)
  })

  it('reformats once the box loses focus', async () => {
    function Harness() {
      const [value, setValue] = useState(0)
      return <NumberInput value={value} onChange={setValue} />
    }
    render(<Harness />)
    const box = screen.getByRole('textbox')
    await userEvent.type(box, '35000')
    await userEvent.tab()
    expect(box).toHaveValue('35.000')
  })

  it('clamps to max while typing so the server never sees the overflow', async () => {
    const onChange = vi.fn()
    render(<NumberInput value={0} max={99.99} onChange={onChange} />)
    await userEvent.type(screen.getByRole('textbox'), '150')
    expect(onChange).toHaveBeenLastCalledWith(99.99)
  })

  //  bao-CR-758: ô đơn giá ĐMH bị đưa về 0 / giữ giá cũ. Ô chỉ được ghi xuống khi NGƯỜI DÙNG gõ;
  //  bấm vào rồi rời ô không được đè giá trị mới (dữ liệu máy chủ vừa về) bằng chuỗi chụp lúc focus.
  it('bấm vào ô lúc giá còn 0, dữ liệu mới về trong lúc đang focus, rời ô: không ghi đè về 0', async () => {
    const onChange = vi.fn()
    const { rerender } = render(<NumberInput value={0} onChange={onChange} />)
    const box = screen.getByRole('textbox')
    await userEvent.click(box)
    rerender(<NumberInput value={4250} onChange={onChange} />)
    expect(box).toHaveValue('4.250')
    await userEvent.tab()
    expect(onChange).not.toHaveBeenCalledWith(0)
    expect(box).toHaveValue('4.250')
  })

  it('bấm vào ô rồi rời ô mà không gõ gì thì không báo thay đổi', async () => {
    const onChange = vi.fn()
    render(<NumberInput value={4250} onChange={onChange} />)
    await userEvent.click(screen.getByRole('textbox'))
    await userEvent.tab()
    expect(onChange).not.toHaveBeenCalled()
  })

  it('gõ xóa trắng rồi rời ô vẫn ghi 0 — người dùng cố ý xóa', async () => {
    const onChange = vi.fn()
    render(<NumberInput value={4250} onChange={onChange} />)
    const box = screen.getByRole('textbox')
    await userEvent.clear(box)
    await userEvent.tab()
    expect(onChange).toHaveBeenLastCalledWith(0)
  })

  it('is a text box, not a spinner — no wheel-scroll surprises', () => {
    render(<NumberInput value={5} onChange={vi.fn()} />)
    expect(screen.getByRole('textbox')).toHaveAttribute('type', 'text')
  })

  it('keeps the default decimal budget in step with the shared constant', () => {
    expect(DEFAULT_MAX_DECIMALS).toBe(3)
    expect(PRICE_MAX_DECIMALS).toBe(4)
  })
})
