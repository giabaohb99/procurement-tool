import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ScanCodeDialog } from './scan-code-dialog'

const state = vi.hoisted(() => ({ isMobile: false }))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => state.isMobile }))

const onScan = vi.fn()
const onSubmit = vi.fn((event: React.FormEvent) => event.preventDefault())
const show = () => render(<form onSubmit={onSubmit}><ScanCodeDialog title="Quét" description="Mô tả" submitLabel="Tìm" onScan={onScan} onClose={vi.fn()} /></form>)

describe('ScanCodeDialog', () => {
  beforeEach(() => {
    state.isMobile = false
    onScan.mockReset()
    onSubmit.mockClear()
  })

  it('takes a handheld scan ended by Enter, clears the box and never submits the form around it', async () => {
    show()
    const box = screen.getByLabelText('Mã vừa quét hoặc gõ tay')
    expect(box).toHaveFocus()
    await userEvent.type(box, ' 8936011 {Enter}')
    expect(onScan).toHaveBeenCalledExactlyOnceWith('8936011')
    expect(box).toHaveValue('')
    fireEvent.keyDown(box, { key: 'Enter' })
    expect(onScan).toHaveBeenCalledTimes(1)
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('opens the camera right away on phones and explains when the page is not secure', async () => {
    state.isMobile = true
    show()
    expect(await screen.findByRole('alert')).toHaveTextContent('https')
    expect(screen.queryByRole('button', { name: 'Quét bằng camera' })).toBeNull()
  })
})
