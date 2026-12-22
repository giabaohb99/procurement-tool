import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { SerialInputDialog } from './serial-input-dialog'

const { apiPost } = vi.hoisted(() => ({ apiPost: vi.fn() }))
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost,
  extractErrorMessage: (error: Error) => error.message,
}))

/** Trả lời của `parse`: chữ dán tách theo dấu cách, dải thì hai đầu. */
function answer(body: { text?: string; range_from?: string; range_to?: string }, errors: string[] = []) {
  const serials = body.text ? body.text.split(/\s+/).filter(Boolean) : [body.range_from ?? '', body.range_to ?? '']
  return { serial_nos: serials, items: [], errors }
}

function openBox(value: string[] = []) {
  const onSave = vi.fn()
  const onOpenChange = vi.fn()
  const view = render(<SerialInputDialog open onOpenChange={onOpenChange} title="Số seri" value={value} onSave={onSave} />)
  return { onSave, onOpenChange, ...view }
}
const type = (label: string, text: string) => fireEvent.change(screen.getByLabelText(label), { target: { value: text } })
const clickSave = () => fireEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))

beforeEach(() => {
  apiPost.mockReset()
  apiPost.mockImplementation((_url: string, body: object) => Promise.resolve(answer(body)))
})

/** A1 thử dev 22/12/2026: dán xong bấm thẳng *Lưu seri* thì hộp đóng, số vừa dán mất. */
describe('SerialInputDialog saves what is still in the boxes', () => {
  it('takes the pasted text without pressing the add button first', async () => {
    const { onSave, onOpenChange } = openBox(['SN-0'])
    type('Dán danh sách', 'SN-1\nSN-2')
    clickSave()
    await waitFor(() => expect(onSave).toHaveBeenCalledWith(['SN-0', 'SN-1', 'SN-2']))
    expect(onOpenChange).toHaveBeenCalledWith(false)
  })

  it('takes the scan box, the pasted text and the range together', async () => {
    const { onSave } = openBox()
    type('Quét mã vạch', 'Q-1')
    type('Dán danh sách', 'SN-1')
    type('Số đầu của dải', 'R-1')
    type('Số cuối của dải', 'R-2')
    clickSave()
    await waitFor(() => expect(onSave).toHaveBeenCalledWith(['Q-1', 'SN-1', 'R-1', 'R-2']))
  })

  it('stays open and says what was left out, then saves on the next press', async () => {
    apiPost.mockImplementation((_url: string, body: object) => Promise.resolve(answer(body, ['Bỏ một số dài quá 80 ký tự'])))
    const { onSave, onOpenChange } = openBox()
    type('Dán danh sách', 'SN-1')
    clickSave()
    expect(await screen.findByText('Bỏ một số dài quá 80 ký tự')).toBeInTheDocument()
    expect(onSave).not.toHaveBeenCalled()
    expect(onOpenChange).not.toHaveBeenCalled()
    clickSave()
    expect(onSave).toHaveBeenCalledWith(['SN-1'])
  })

  it('keeps the range and shows the error when the server refuses it', async () => {
    apiPost.mockRejectedValue(new Error('Dải số không hợp lệ'))
    const { onSave } = openBox()
    type('Số đầu của dải', 'A-1')
    type('Số cuối của dải', 'B-9')
    clickSave()
    expect(await screen.findByText('Dải số không hợp lệ')).toBeInTheDocument()
    expect(screen.getByLabelText('Số đầu của dải')).toHaveValue('A-1')
    expect(onSave).not.toHaveBeenCalled()
  })

  it('does not drop a range with only one end', async () => {
    const { onSave } = openBox()
    type('Số đầu của dải', 'A-1')
    clickSave()
    expect(await screen.findByText('Gõ cả số đầu và số cuối của dải')).toBeInTheDocument()
    expect(onSave).not.toHaveBeenCalled()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('splits the paste on the spot when the server cannot answer, and says which ones are too long', async () => {
    apiPost.mockRejectedValue(new Error('mạng'))
    const { onSave } = openBox()
    type('Dán danh sách', `SN-1, ${'X'.repeat(81)}`)
    clickSave()
    expect(await screen.findByText('Chưa kiểm được sổ seri, đã thêm theo chữ dán')).toBeInTheDocument()
    expect(screen.getByText('Bỏ 1 số dài quá 80 ký tự')).toBeInTheDocument()
    clickSave()
    expect(onSave).toHaveBeenCalledWith(['SN-1'])
  })

  it('keeps a number scanned while the paste is being split', async () => {
    let reply: (value: unknown) => void = () => undefined
    apiPost.mockImplementationOnce(() => new Promise((resolve) => (reply = resolve)))
    openBox()
    type('Dán danh sách', 'SN-1')
    fireEvent.click(screen.getByRole('button', { name: 'Thêm từ danh sách dán' }))
    type('Quét mã vạch', 'Q-1')
    fireEvent.keyDown(screen.getByLabelText('Quét mã vạch'), { key: 'Enter' })
    await act(async () => reply(answer({ text: 'SN-1' })))
    expect(screen.getByText('Đã có 2 seri')).toBeInTheDocument()
  })

  it('saves nothing when the box is closed before the answer comes', async () => {
    let reply: (value: unknown) => void = () => undefined
    apiPost.mockImplementationOnce(() => new Promise((resolve) => (reply = resolve)))
    const { onSave, unmount } = openBox()
    type('Dán danh sách', 'SN-1')
    clickSave()
    unmount()
    await act(async () => reply(answer({ text: 'SN-1' })))
    expect(onSave).not.toHaveBeenCalled()
  })
})
