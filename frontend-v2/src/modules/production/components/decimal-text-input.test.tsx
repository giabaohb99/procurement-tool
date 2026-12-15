import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { DecimalTextInput } from './decimal-text-input'

function Harness({ initial, places = 6, onChange }: { initial: string | null; places?: number; onChange: (v: string | null) => void }) {
  const [value, setValue] = useState(initial)
  return (
    <DecimalTextInput
      aria-label="Lượng"
      value={value}
      maxDecimals={places}
      onChange={(v) => {
        setValue(v)
        onChange(v)
      }}
    />
  )
}

describe('DecimalTextInput', () => {
  it('hiện dấu phẩy, gõ 1,5 trả chuỗi chuẩn 1.5', async () => {
    const onChange = vi.fn()
    render(<Harness initial={null} onChange={onChange} />)
    await userEvent.type(screen.getByLabelText('Lượng'), '1,5')
    expect(onChange).toHaveBeenLastCalledWith('1.5')
    expect(screen.getByLabelText('Lượng')).toHaveValue('1,5')
  })

  it('0 khác trống: gõ 0 ra "0", xóa hết ra null', async () => {
    const onChange = vi.fn()
    render(<Harness initial={null} onChange={onChange} />)
    const box = screen.getByLabelText('Lượng')
    await userEvent.type(box, '0')
    expect(onChange).toHaveBeenLastCalledWith('0')
    await userEvent.clear(box)
    expect(onChange).toHaveBeenLastCalledWith(null)
  })

  it('quá số lẻ thì hiện lỗi dưới ô và KHÔNG gọi onChange', async () => {
    const onChange = vi.fn()
    render(<Harness initial={null} places={2} onChange={onChange} />)
    await userEvent.type(screen.getByLabelText('Lượng'), '1,234')
    expect(screen.getByText('Tối đa 2 số lẻ')).toBeInTheDocument()
    expect(onChange).toHaveBeenLastCalledWith('1.23')
    expect(screen.getByLabelText('Lượng')).toHaveAttribute('aria-invalid', 'true')
  })

  it('gõ dở "2," không bị đè mất dấu phẩy khi cha cập nhật', async () => {
    render(<Harness initial={null} onChange={() => undefined} />)
    const box = screen.getByLabelText('Lượng')
    await userEvent.type(box, '2,')
    expect(box).toHaveValue('2,')
  })

  it('giá trị ban đầu nhận chuỗi chuẩn, Enter không gửi biểu mẫu', async () => {
    const submit = vi.fn((e: React.FormEvent) => e.preventDefault())
    render(
      <form onSubmit={submit}>
        <Harness initial="0.5" onChange={() => undefined} />
      </form>,
    )
    const box = screen.getByLabelText('Lượng')
    expect(box).toHaveValue('0,5')
    await userEvent.type(box, '{Enter}')
    expect(submit).not.toHaveBeenCalled()
  })

  it('gõ 1.000 ở ô cho thập phân thì nhắc dấu chấm là thập phân, vẫn nhận giá trị 1 (không cấm)', async () => {
    const onChange = vi.fn()
    render(<Harness initial={null} onChange={onChange} />)
    await userEvent.type(screen.getByLabelText('Lượng'), '1.000')
    expect(screen.getByText(/Dấu chấm là dấu thập phân: 1\.000 là 1, không phải một nghìn/)).toBeInTheDocument()
    expect(onChange).toHaveBeenLastCalledWith('1')
  })

  it('ô 2 số lẻ (hao hụt) không nhắc; 0.125 vẫn nhận ở ô lượng', async () => {
    render(<Harness initial={null} places={2} onChange={() => undefined} />)
    await userEvent.type(screen.getByLabelText('Lượng'), '1.000')
    expect(screen.queryByText(/Dấu chấm là dấu thập phân/)).not.toBeInTheDocument()
  })
})
