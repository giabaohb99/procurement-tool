import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomFactGrid } from './bom-fact-grid'

const bom = (patch: Partial<BomDetail> = {}): BomDetail =>
  ({
    processor_name: '', purpose_label: 'Nội bộ', company_name: '', carton_qty: 0, box_qty: '0.000000', base_qty: 0, base_unit_name: '',
    density: null, valid_from: null, valid_to: null, replaces_bom_id: null, updated_by_name: '', updated_at: '', ...patch,
  }) as BomDetail

const renderGrid = (b: BomDetail) => render(<MemoryRouter><BomFactGrid bom={b} /></MemoryRouter>)

describe('BomFactGrid', () => {
  it('hides empty facts (zero carton / box, no density, no validity) but keeps processor and purpose', () => {
    renderGrid(bom())
    expect(screen.getByText('Nơi làm')).toBeInTheDocument()
    expect(screen.getByText('Dùng chung')).toBeInTheDocument()
    expect(screen.getByText('Mục đích')).toBeInTheDocument()
    for (const label of ['Thùng', 'Hộp', 'Tỷ trọng', 'Hiệu lực', 'Đơn vị gốc', 'Sửa lần cuối', 'Thay cho']) {
      expect(screen.queryByText(label)).toBeNull()
    }
  })

  it('shows filled facts with full decimals, the company beside a tax purpose, and the replaced bom link', () => {
    renderGrid(bom({ carton_qty: '24.000000', base_qty: '1', base_unit_name: 'Chai', density: '0.123456', purpose_label: 'Thuế', company_name: 'Công ty A', replaces_bom_id: 4, processor_name: 'Nơi gia công B', updated_by_name: 'Người A', updated_at: '2026-12-15 03:00:00' }))
    expect(screen.getByText('24')).toBeInTheDocument()
    expect(screen.getByText('1 Chai')).toBeInTheDocument()
    expect(screen.getByText('0,123456')).toBeInTheDocument()
    expect(screen.getByText(/Công ty A/)).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công B')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'bản trước' })).toHaveAttribute('href', '/production/boms/4')
    expect(screen.getByText(/Người A/)).toBeInTheDocument()
  })
})
