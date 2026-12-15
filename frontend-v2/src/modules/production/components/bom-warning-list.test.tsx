import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { BomWarningList } from './bom-warning-list'

const items = (n: number) => Array.from({ length: n }, (_, i) => ({ key: `k${i}`, text: `Cảnh báo số ${i + 1}` }))

describe('BomWarningList', () => {
  it('renders nothing for an empty list', () => {
    const { container } = render(<BomWarningList title="Cảnh báo" items={[]} />)
    expect(container).toBeEmptyDOMElement()
  })

  it('shows up to three warnings in full without a toggle', () => {
    render(<BomWarningList title="Cảnh báo" items={items(3)} />)
    expect(screen.getByText('Cảnh báo số 3')).toBeInTheDocument()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('collapses a long list to two lines and expands on demand', () => {
    render(<BomWarningList title="Cảnh báo" items={items(30)} />)
    expect(screen.getByText('Cảnh báo (30)')).toBeInTheDocument()
    expect(screen.queryByText('Cảnh báo số 3')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: /Xem thêm 28 cảnh báo/ }))
    expect(screen.getByText('Cảnh báo số 30')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Thu gọn' }))
    expect(screen.queryByText('Cảnh báo số 30')).toBeNull()
  })
})
