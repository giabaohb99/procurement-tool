import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { BOM_LINE_ROLE } from '@/shared/constants/statuses'
import type { BomLine } from '../types/bom'
import { BomLineCard } from './bom-line-card'

const line = (patch: Partial<BomLine> = {}): BomLine =>
  ({
    id: 1, bom_id: 9, line_no: 2, line_role: Number(BOM_LINE_ROLE[0]?.value ?? 1), line_role_label: 'Nguyên liệu', component_id: 44,
    component_code: 'NL-01', component_name: 'Dầu nền', component_text: '', component_bom_id: null, qty: '12.5', qty_basis: 2,
    qty_basis_label: 'Theo một thùng', unit_id: 3, unit_name: 'Kg', density: null, loss_pct: '2', supplied_by: 1, supplied_by_label: 'Bên mình',
    same_as_product_id: null, note: '', ...patch,
  }) as unknown as BomLine

const renderCard = (l: BomLine, warned = false) => render(<MemoryRouter><BomLineCard line={l} output={{ baseQty: 1, baseUnitName: 'Chai' }} warned={warned} /></MemoryRouter>)

describe('BomLineCard', () => {
  it('hiện vai, lượng kèm đơn vị, mã, tên và hao hụt', () => {
    renderCard(line())
    expect(screen.getByText('Nguyên liệu')).toBeInTheDocument()
    expect(screen.getByText('12,5 Kg / thùng')).toBeInTheDocument()
    expect(screen.getByText('NL-01')).toBeInTheDocument()
    expect(screen.getByText('Dầu nền')).toBeInTheDocument()
    expect(screen.getByText('Hao hụt')).toBeInTheDocument()
  })

  it('bỏ hao hụt, ghim và ghi chú khi trống; có bản ghim thì mở được bản ruột của mã', () => {
    const plain = renderCard(line({ loss_pct: null as never }))
    expect(screen.queryByText('Hao hụt')).toBeNull()
    expect(screen.queryByText(/Ghim bản/)).toBeNull()
    expect(screen.getByRole('link', { name: 'NL-01' })).toHaveAttribute('href', '/production/products/44')
    plain.unmount()
    renderCard(line({ component_bom_id: 5, component_bom_code: 'B-05', note: 'Lưu ý nhỏ' }))
    expect(screen.getByRole('link', { name: /NL-01/ })).toHaveAttribute('href', expect.stringContaining('bom=5'))
    expect(screen.getByText('Ghim bản B-05')).toBeInTheDocument()
    expect(screen.getByText('Lưu ý nhỏ')).toBeInTheDocument()
  })

  it('dòng chưa có mã thì hiện chữ mô tả, dòng có cảnh báo thì có dấu cảnh báo', () => {
    renderCard(line({ component_id: null, component_code: '', component_name: '', component_text: 'Hương liệu X' }), true)
    expect(screen.getByText(/Hương liệu X/)).toBeInTheDocument()
    expect(screen.getByLabelText('Dòng 2 có cảnh báo')).toBeInTheDocument()
  })

  it('lượng tính theo đơn vị đầu ra ghi tên đơn vị đó; bên mình không vẽ chip; bên lo khác thì nổi lên', () => {
    const { unmount } = renderCard(line({ qty_basis: 1, qty_basis_label: 'Theo đơn vị đầu ra', loss_pct: null as never }))
    expect(screen.getByText('12,5 Kg / Chai')).toBeInTheDocument()
    expect(screen.queryByText('Bên lo')).toBeNull()
    expect(screen.queryByText('Bên mình')).toBeNull()
    unmount()
    renderCard(line({ supplied_by: 3, supplied_by_label: 'Nơi gia công' }))
    expect(screen.getByText('Bên lo')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công')).toBeInTheDocument()
  })
})
