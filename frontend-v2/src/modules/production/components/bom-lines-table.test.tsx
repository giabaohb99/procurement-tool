import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import type { BomLine } from '../types/bom'
import { BomLinesTable } from './bom-lines-table'

const line = { id: 1, line_no: 1, line_role: 1, line_role_label: 'Bao bì chứa', component_code: 'CHT1', component_name: 'Chai nhựa', qty: '1', qty_basis: 1, unit_name: 'Cái', supplied_by: 1, supplied_by_label: 'Bên mình', note: '' } as unknown as BomLine

describe('BomLinesTable', () => {
  it('hiện mã, tên và lượng cần; không có cột tiền (duoc-CR-880 gỡ giá thành)', () => {
    render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><BomLinesTable lines={[line]} output={{ baseQty: '1', baseUnitName: 'Chai' }} warnedLineNos={new Set()} /></MemoryRouter></QueryClientProvider>)
    expect(screen.getByText('CHT1')).toBeInTheDocument()
    expect(screen.getByText('Lượng cần')).toBeInTheDocument()
    expect(screen.queryByText('Đơn giá')).toBeNull()
    expect(screen.queryByText('Tiền / Chai')).toBeNull()
  })
})
