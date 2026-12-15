import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { ProductTabMessage, ProductTabSection } from './product-tab-section'

describe('ProductTabSection', () => {
  it('vẽ tiêu đề, chú thích, nút và thân trong một khung', () => {
    render(
      <ProductTabSection title="Tiêu đề" description="Chú thích" actions={<button type="button">Thêm</button>}>
        <p>Thân</p>
      </ProductTabSection>,
    )
    expect(screen.getByRole('heading', { name: 'Tiêu đề' })).toBeInTheDocument()
    expect(screen.getByText('Chú thích')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Thêm' })).toBeInTheDocument()
    expect(screen.getByText('Thân')).toBeInTheDocument()
  })

  it('không vẽ hàng đầu khi không có tiêu đề, chú thích lẫn nút', () => {
    const { container } = render(<ProductTabSection><p>Thân</p></ProductTabSection>)
    expect(container.querySelector('h3')).toBeNull()
    expect(container.querySelectorAll('[data-slot="card"] > div')).toHaveLength(0)
  })
})

describe('ProductTabMessage', () => {
  it('báo lỗi bằng màu cảnh báo, còn lại màu nhạt', () => {
    render(<><ProductTabMessage>Nhạt</ProductTabMessage><ProductTabMessage tone="error">Lỗi</ProductTabMessage></>)
    expect(screen.getByText('Nhạt')).toHaveClass('text-muted-foreground')
    expect(screen.getByText('Lỗi')).toHaveClass('text-destructive')
  })
})
