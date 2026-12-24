import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { LABEL_SIZES } from '../utils/product-label'
import { ProductLabel } from './product-label'

describe('ProductLabel', () => {
  it('draws a real code image for both kinds', () => {
    const product = { code: 'CHT0029', name: 'Chai HDPE' }
    const { rerender } = render(<ProductLabel product={product} kind="qr" size={LABEL_SIZES[0]} />)
    expect(screen.getByRole('img', { name: 'Mã QR CHT0029' }).getAttribute('src')).toMatch(/^data:image\/svg\+xml,%3Csvg/)
    rerender(<ProductLabel product={product} kind="barcode" size={LABEL_SIZES[0]} />)
    expect(screen.getByRole('img', { name: 'Mã vạch CHT0029' })).toBeInTheDocument()
  })

  it('falls back to a QR code when the code cannot be a linear barcode', () => {
    render(<ProductLabel product={{ code: 'NHÃN01', name: '' }} kind="barcode" size={LABEL_SIZES[1]} />)
    expect(screen.getByRole('img', { name: 'Mã QR NHÃN01' })).toBeInTheDocument()
  })
})
