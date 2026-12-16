import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { BomPrintDialog } from './bom-print-dialog'

const open = vi.fn()
afterEach(() => { open.mockReset(); vi.unstubAllGlobals() })

function setup() {
  vi.stubGlobal('open', open)
  const onOpenChange = vi.fn()
  render(<BomPrintDialog bomId={7} bomCode="BDM_SP_01" baseUnit="Chai" open onOpenChange={onOpenChange} />)
  return onOpenChange
}

describe('BomPrintDialog', () => {
  it('opens the one-level sheet in a new tab by default without touching the API', async () => {
    const onOpenChange = setup()
    await userEvent.click(screen.getByRole('button', { name: /Mở bản in/ }))
    expect(open).toHaveBeenCalledWith('/print/production/boms/7', '_blank', 'noopener')
    expect(onOpenChange).toHaveBeenCalledWith(false)
  })

  it('all levels needs a valid positive qty and puts it on the URL', async () => {
    setup()
    await userEvent.click(screen.getByRole('radio', { name: /Mọi tầng/ }))
    const qty = screen.getByLabelText(/Số lượng cần làm/)
    await userEvent.clear(qty)
    await userEvent.type(qty, '0')
    expect(screen.getByRole('button', { name: /Mở bản in/ })).toBeDisabled()
    expect(screen.getByRole('alert')).toHaveTextContent('lớn hơn 0')
    await userEvent.clear(qty)
    await userEvent.type(qty, '2,5')
    await userEvent.click(screen.getByRole('button', { name: /Mở bản in/ }))
    expect(open).toHaveBeenCalledWith('/print/production/boms/7?levels=all&qty=2.5', '_blank', 'noopener')
  })

  it('unticking the loss column and a custom title travel on the URL', async () => {
    setup()
    await userEvent.click(screen.getByRole('checkbox', { name: 'In cột hao hụt' }))
    const title = screen.getByLabelText('Tiêu đề phiếu')
    await userEvent.clear(title)
    await userEvent.type(title, 'Phiếu A')
    await userEvent.click(screen.getByRole('button', { name: /Mở bản in/ }))
    const url = String(open.mock.calls[0][0])
    expect(url).toContain('loss=0')
    expect(url).toContain('title=Phi')
  })
})
