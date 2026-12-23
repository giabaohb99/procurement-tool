import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { BomLine } from '../types/bom'
import { diffBomLines } from '../utils/bom-diff'
import { BomCompareCard } from './bom-compare-table'

const line = (patch: Partial<BomLine> = {}): BomLine =>
  ({
    id: 1, bom_id: 9, line_no: 1, line_role: 1, line_role_label: 'Nguyên liệu', component_id: 44, component_code: 'NL-01', component_name: 'Dầu nền',
    component_text: '', component_bom_id: null, qty: '1', qty_basis: 1, qty_basis_label: 'Theo đơn vị đầu ra', unit_id: 3, unit_name: 'Kg', density: null,
    loss_pct: null, supplied_by: 1, supplied_by_label: 'Bên mình', same_as_product_id: null, note: '', ...patch,
  }) as unknown as BomLine

describe('BomCompareCard', () => {
  it('dòng Đổi kể từng ô đổi trên một hàng, cũ gạch ngang rồi mới', () => {
    const [row] = diffBomLines([line({ qty: '0.9' })], [line({ qty: '1' })]).rows
    render(<BomCompareCard row={row} />)
    expect(screen.getByText('Đổi')).toBeInTheDocument()
    expect(screen.getByText('Lượng cần')).toBeInTheDocument()
    expect(screen.getByText('0,9')).toHaveClass('line-through')
    expect(screen.queryByText('Cách tính')).toBeNull()
  })

  it('dòng Bỏ gom các ô có giá trị thành chip kèm nhãn Bỏ', () => {
    const [row] = diffBomLines([line()], []).rows
    render(<BomCompareCard row={row} />)
    expect(screen.getByText('Bỏ')).toBeInTheDocument()
    expect(screen.getByText('NL-01')).toBeInTheDocument()
    expect(screen.getByText('Nguyên liệu')).toBeInTheDocument()
    expect(screen.getByText('Cách tính')).toBeInTheDocument()
    expect(screen.getByText('Theo đơn vị đầu ra')).toBeInTheDocument()
  })

  it('dòng Thêm có nhãn Thêm', () => {
    const [row] = diffBomLines([], [line()]).rows
    render(<BomCompareCard row={row} />)
    expect(screen.getByText('Thêm')).toBeInTheDocument()
  })
})
