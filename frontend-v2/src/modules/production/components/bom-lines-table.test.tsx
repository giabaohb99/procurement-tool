import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail, BomLine } from '../types/bom'
import { BomLinesTable } from './bom-lines-table'

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))

const line = { id: 1, line_no: 1, line_role: 1, line_role_label: 'Bao bì chứa', component_id: 4, component_code: 'CHT1', component_name: 'Chai nhựa', qty: '1', qty_basis: 1, unit_name: 'Cái', supplied_by: 1, supplied_by_label: 'Bên mình', note: '' } as unknown as BomLine
const bom = (lines: BomLine[]) => ({ id: 1, product_name: 'Dầu gội', base_qty: '1', base_unit_name: 'Chai', lines, warnings: [] }) as unknown as BomDetail

const show = (lines: BomLine[] = [line]) =>
  render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><BomLinesTable bom={bom(lines)} output={{ baseQty: '1', baseUnitName: 'Chai' }} warnedLineNos={new Set()} /></MemoryRouter></QueryClientProvider>)

describe('BomLinesTable', () => {
  beforeEach(() => localStorage.clear())

  it('hiện mã, tên và lượng cần; không có cột tiền (duoc-CR-880 gỡ giá thành)', () => {
    localStorage.setItem('production.bom-lines-view-formula', '0')
    show()
    expect(screen.getByText('CHT1')).toBeInTheDocument()
    expect(screen.getByText('Lượng cần')).toBeInTheDocument()
    expect(screen.queryByText('Đơn giá')).toBeNull()
    expect(screen.queryByText('Tiền / Chai')).toBeNull()
  })

  it('opens as the formula tree, switches to the table and remembers the choice', async () => {
    const first = show()
    expect(screen.getByRole('radio', { name: 'Công thức' })).toBeChecked()
    //  Bấm lại đúng kiểu đang chọn thì không được đổi kiểu.
    await userEvent.click(screen.getByRole('radio', { name: 'Công thức' }))
    expect(screen.getByText('Dầu gội')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('radio', { name: 'Bảng' }))
    expect(screen.queryByText('Dầu gội')).toBeNull()
    first.unmount()

    show()
    expect(screen.getByRole('radio', { name: 'Bảng' })).toBeChecked()
  })

  it('offers no switch when the version has no lines', () => {
    localStorage.setItem('production.bom-lines-view-formula', '1')
    show([])
    expect(screen.queryByRole('radio')).toBeNull()
    expect(screen.getByText('Bản này chưa có dòng nào.')).toBeInTheDocument()
  })
})
