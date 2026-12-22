import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { Unit } from '../types/unit'
import { UnitListCard } from './unit-list-card'

const unit = (patch: Partial<Unit> = {}): Unit => ({ id: 1, code: 'THUNG', name: 'Thùng', is_active: true, ...patch })

describe('UnitListCard', () => {
  it('shows the code only when it differs from the name', () => {
    const { rerender } = render(<UnitListCard unit={unit()} />)
    expect(screen.getByText('THUNG')).toBeInTheDocument()
    rerender(<UnitListCard unit={unit({ code: 'Thùng' })} />)
    expect(screen.getAllByText('Thùng')).toHaveLength(1)
  })

  it('says the category with the conversion, or the whole-number rule', () => {
    const { rerender } = render(<UnitListCard unit={unit({ name: 'Kg', code: 'Kg', category: 2, factor_to_base: '1000.0000000000', base_unit_name: 'Gram' })} />)
    expect(screen.getByText('Khối lượng · 1 Kg = 1.000 Gram')).toBeInTheDocument()
    rerender(<UnitListCard unit={unit({ category: 6, must_be_whole: true })} />)
    expect(screen.getByText('Đóng gói · Chỉ số nguyên')).toBeInTheDocument()
    rerender(<UnitListCard unit={unit({ category: 99 })} />)
    expect(screen.getByText('Thùng')).toBeInTheDocument()
  })

  it('marks only the units no longer in use', () => {
    const { rerender } = render(<UnitListCard unit={unit()} />)
    expect(screen.queryByText('Đang dùng')).toBeNull()
    rerender(<UnitListCard unit={unit({ is_active: false })} />)
    expect(screen.getByText('Ngừng')).toBeInTheDocument()
  })
})
