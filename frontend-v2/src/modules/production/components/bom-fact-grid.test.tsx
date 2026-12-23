import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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
  it('hides empty facts (no density, no validity) but keeps processor and purpose', () => {
    renderGrid(bom())
    expect(screen.getByText('Làm tại')).toBeInTheDocument()
    expect(screen.getByText('Làm trong nhà')).toBeInTheDocument()
    expect(screen.getByText('Dùng cho')).toBeInTheDocument()
    for (const label of ['Tỷ trọng', 'Hiệu lực', 'Công thức cho', 'Thay cho']) {
      expect(screen.queryByText(label)).toBeNull()
    }
    //  Quy cách chưa khai vẫn phải hiện: từng bị giấu, người xem tưởng không có ô này (duoc-CR-875).
    expect(screen.getByText('Quy cách đóng gói')).toBeInTheDocument()
    expect(screen.getByText('Chưa khai')).toBeInTheDocument()
  })

  it('shows filled facts with full decimals, the company beside a tax purpose, and the replaced bom link', () => {
    renderGrid(bom({ carton_qty: '24.000000', base_qty: '1', base_unit_name: 'Chai', density: '0.123456', purpose_label: 'Thuế', company_name: 'Công ty A', replaces_bom_id: 4, processor_name: 'Nơi gia công B', updated_by_name: 'Người A', updated_at: '2026-12-15 03:00:00' }))
    expect(screen.getByText('24 Chai / thùng')).toBeInTheDocument()
    expect(screen.getByText('1 Chai')).toBeInTheDocument()
    expect(screen.getByText('0,123456')).toBeInTheDocument()
    expect(screen.getByText(/Công ty A/)).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công B')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'bản trước' })).toHaveAttribute('href', '/production/boms/4')
    expect(screen.getByText(/Cập nhật bởi/)).toBeInTheDocument()
    expect(screen.getByText('Người A')).toBeInTheDocument()
  })

  it('gộp thùng và hộp thành một ô quy cách, mục nào có số mới ghi; nút (i) nói rõ nghĩa của Làm trong nhà', async () => {
    renderGrid(bom({ carton_qty: '12', box_qty: '6', base_qty: '1', base_unit_name: 'Chai' }))
    expect(screen.getByText('12 Chai / thùng · 6 Chai / hộp')).toBeInTheDocument()
    expect(screen.queryByText('Thùng')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Giải thích: Làm tại' }))
    expect(await screen.findByText(/Làm trong nhà là không giao cho nơi gia công/)).toBeInTheDocument()
  })
})
