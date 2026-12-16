import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { SupplierCodeFactorText } from './supplier-code-factor-text'

describe('SupplierCodeFactorText', () => {
  it('shows the bold conversion sentence', () => {
    render(<SupplierCodeFactorText theirUnit="Bao" factor="25.000000" stockUnit="Cái" />)
    expect(screen.getByText('1 Bao = 25 Cái').tagName).toBe('STRONG')
  })

  it('shows a soft placeholder when the factor is blank', () => {
    render(<SupplierCodeFactorText theirUnit="Bao" factor={null} stockUnit="Cái" />)
    expect(screen.getByText('Chưa khai quy đổi')).toBeInTheDocument()
  })
})
