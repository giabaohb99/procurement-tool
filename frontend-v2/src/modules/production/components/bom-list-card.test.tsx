import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { BomSummary } from '../types/bom'
import { BomListCard } from './bom-list-card'

const bom = (patch: Partial<BomSummary> = {}): BomSummary =>
  ({
    id: 1, code: 'BDM_TP1_02', product_id: 3, product_code: 'TP1', product_name: 'Thành phẩm một', version_no: 2, replaces_bom_id: null,
    status: 3, status_label: 'Hiệu lực', is_default: true, processor_id: null, processor_name: '', purpose: 1, purpose_label: 'Nội bộ',
    line_count: 8, unnamed_line_count: 0, updated_at: '2026-12-16T03:00:00', ...patch,
  }) as unknown as BomSummary

describe('BomListCard', () => {
  it('hiện mã bản, tên, mã sản phẩm, trạng thái và các chip loại bản, nơi làm, bản, số dòng', () => {
    render(<BomListCard bom={bom()} />)
    expect(screen.getByText('BDM_TP1_02')).toBeInTheDocument()
    expect(screen.getByText('Thành phẩm một')).toBeInTheDocument()
    expect(screen.getByText('TP1')).toBeInTheDocument()
    expect(screen.getByText('Hiệu lực')).toBeInTheDocument()
    expect(screen.getByText('Nội bộ')).toBeInTheDocument()
    expect(screen.getByText('Làm trong nhà')).toBeInTheDocument()
    expect(screen.getByText('Bản 2')).toBeInTheDocument()
    expect(screen.getByText('8 dòng')).toBeInTheDocument()
    expect(screen.getByText(/Cập nhật 16\/12\/2026/)).toBeInTheDocument()
  })

  it('bản mặc định là huy hiệu chữ, không có biểu tượng ngôi sao', () => {
    const { container, rerender } = render(<BomListCard bom={bom()} />)
    expect(screen.getByText('Mặc định')).toBeInTheDocument()
    expect(container.querySelector('svg.lucide-star')).toBeNull()
    rerender(<BomListCard bom={bom({ is_default: false })} />)
    expect(screen.queryByText('Mặc định')).toBeNull()
  })

  it('chip cảnh báo chỉ hiện khi còn dòng chưa có mã; có nơi gia công thì ghi tên nơi đó', () => {
    const { rerender } = render(<BomListCard bom={bom()} />)
    expect(screen.queryByText(/chưa có mã/)).toBeNull()
    rerender(<BomListCard bom={bom({ unnamed_line_count: 2, processor_name: 'Nơi gia công A' })} />)
    expect(screen.getByText('2 dòng chưa có mã')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công A')).toBeInTheDocument()
  })
})
