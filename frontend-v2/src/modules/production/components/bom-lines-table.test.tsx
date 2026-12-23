import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import type { BomLine } from '../types/bom'
import type { BomCost } from '../types/bom-cost'
import { BomLinesTable } from './bom-lines-table'

const line = { id: 1, line_no: 1, line_role: 1, line_role_label: 'Bao bì chứa', component_code: 'CHT1', component_name: 'Chai nhựa', qty: '1', qty_basis: 1, unit_name: 'Cái', supplied_by: 1, supplied_by_label: 'Bên mình', note: '' } as unknown as BomLine
const cost = { unit_name: 'Chai', lines: [], fees: [] } as unknown as BomCost
const show = (withCost: boolean) =>
  render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><BomLinesTable lines={[line]} output={{ baseQty: '1', baseUnitName: 'Chai' }} warnedLineNos={new Set()} cost={withCost ? cost : undefined} /></MemoryRouter></QueryClientProvider>)

describe('BomLinesTable: cột tiền (duoc-CR-877)', () => {
  it('không có quyền xem giá thành thì không có cột tiền', () => {
    show(false)
    expect(screen.queryByText('Đơn giá')).toBeNull()
    expect(screen.queryByText('Tiền / Chai')).toBeNull()
  })

  it('hai cột tiền có dấu hỏi giải thích', () => {
    show(true)
    expect(screen.getByRole('button', { name: 'Giải thích Đơn giá' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Giải thích Tiền / Chai' })).toBeInTheDocument()
  })
})
