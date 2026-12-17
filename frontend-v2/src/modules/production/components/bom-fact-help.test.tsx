import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { BomFactHelp } from './bom-fact-help'

describe('BomFactHelp', () => {
  it('không có lời giải thích thì không vẽ gì', () => {
    const { container } = render(<BomFactHelp hints={[]} />)
    expect(container).toBeEmptyDOMElement()
  })

  it('một nút mở ra đủ mọi lời giải thích', async () => {
    render(<BomFactHelp hints={[{ label: 'Làm tại', text: 'Không giao nơi nào.' }, { label: 'Dùng cho', text: 'Tính giá vốn.' }]} />)
    await userEvent.click(screen.getByRole('button', { name: /Giải thích các mục/ }))
    expect(screen.getByText(/Không giao nơi nào/)).toBeInTheDocument()
    expect(screen.getByText(/Tính giá vốn/)).toBeInTheDocument()
  })
})
