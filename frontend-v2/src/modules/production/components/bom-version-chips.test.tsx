import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import type { BomSummary } from '../types/bom'
import { BomVersionChips } from './bom-version-chips'

const bom = (patch: Partial<BomSummary> = {}): BomSummary =>
  ({
    id: 1, code: 'BDM_X_01', version_no: 1, status: 3, status_label: 'Hiệu lực', is_default: false, processor_name: '',
    purpose: 1, purpose_label: 'Nội bộ', valid_from: null, valid_to: null, line_count: 0, unnamed_line_count: 0, ...patch,
  }) as BomSummary

const base = { selectedId: 1, onSelect: vi.fn(), isLoading: false, isError: false, onRetry: vi.fn() }

describe('BomVersionChips', () => {
  it('shows the default flag, line count, and only the odd purpose / processor on the chip', () => {
    render(
      <BomVersionChips
        {...base}
        boms={[bom({ is_default: true, line_count: 2 }), bom({ id: 2, version_no: 2, status: 1, status_label: 'Nháp', purpose: 2, purpose_label: 'Thuế', processor_name: 'Nơi gia công A' })]}
      />,
    )
    expect(screen.getByText('Mặc định')).toBeInTheDocument()
    expect(screen.getByText('· 2 dòng')).toBeInTheDocument()
    expect(screen.getByText('Thuế · Nơi gia công A')).toBeInTheDocument()
    expect(screen.queryByText('Nội bộ')).toBeNull()
  })

  it('marks the selected chip and reports a click with the bom id', () => {
    const onSelect = vi.fn()
    render(<BomVersionChips {...base} onSelect={onSelect} boms={[bom(), bom({ id: 2, version_no: 2 })]} />)
    const [first, second] = screen.getAllByRole('button')
    expect(first).toHaveAttribute('aria-pressed', 'true')
    expect(second).toHaveAttribute('aria-pressed', 'false')
    fireEvent.click(second)
    expect(onSelect).toHaveBeenCalledWith(2)
  })

  it('copes with 40 versions, a very long processor name and a flagged unnamed-line count', () => {
    const many = Array.from({ length: 40 }, (_, i) => bom({ id: i + 1, version_no: 40 - i, unnamed_line_count: i === 0 ? 3 : 0, processor_name: 'Nơi gia công '.repeat(12) }))
    render(<BomVersionChips {...base} boms={many} />)
    expect(screen.getAllByRole('button')).toHaveLength(40)
    expect(screen.getByLabelText('3 dòng chưa có mã')).toBeInTheDocument()
  })

  it('shows loading, error with retry, and empty sentences', () => {
    const onRetry = vi.fn()
    const { rerender } = render(<BomVersionChips {...base} boms={undefined} isLoading />)
    expect(screen.getByText(/Đang tải/)).toBeInTheDocument()
    rerender(<BomVersionChips {...base} boms={undefined} isError onRetry={onRetry} />)
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
    expect(onRetry).toHaveBeenCalled()
    rerender(<BomVersionChips {...base} boms={[]} />)
    expect(screen.getByText('Mã này chưa có bản định mức nào.')).toBeInTheDocument()
  })
})
