import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Unit } from '../types/unit'
import { UnitDetailRelated } from './unit-detail-related'

const state = vi.hoisted(() => ({ items: [] as unknown[], logs: [] as unknown[] }))
vi.mock('@/shared/crud/use-crud', () => ({ useCrudList: () => ({ data: { items: state.items, total: state.items.length } }) }))
vi.mock('@/shared/audit/use-audit-logs', () => ({ useAuditLogs: () => ({ data: state.logs }) }))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => <p>Lịch sử thao tác</p> }))

const unit = (id: number, name: string, over: Partial<Unit> = {}): Unit => ({ id, code: name, name, is_active: true, category: 2, base_unit_name: 'Gram', ...over })
const show = (u: Unit) => render(<MemoryRouter><UnitDetailRelated unit={u} /></MemoryRouter>)

describe('UnitDetailRelated', () => {
  beforeEach(() => { state.items = []; state.logs = [] })

  it('lists the other units of the group, largest first, without the unit itself', () => {
    const kg = unit(1, 'Kg', { factor_to_base: '1000.0000000000' })
    state.items = [unit(2, 'Gram', { is_base: true, factor_to_base: '1' }), kg, unit(3, 'Tấn', { factor_to_base: '1000000' })]
    show(kg)
    expect(screen.getAllByRole('link').map((a) => a.textContent)).toEqual(['Tấn1 Tấn = 1.000.000 Gram', 'GramĐơn vị gốc'])
  })

  it('hides the block for a group without conversion, and hides an empty history', () => {
    state.items = [unit(2, 'Lon', { category: 6, base_unit_name: '' }), unit(3, 'Chai', { category: 6, base_unit_name: '' })]
    show(unit(1, 'Bao', { category: 6 }))
    expect(screen.queryAllByRole('link')).toEqual([])
    expect(screen.queryByText(/Quy đổi cùng nhóm/)).toBeNull()
    expect(screen.queryByText('Lịch sử thao tác')).toBeNull()
  })

  it('states the facts of a unit that has no conversion', () => {
    show(unit(1, 'Xô', { category: 6, must_be_whole: true, base_unit_name: '' }))
    expect(screen.getByText('Đóng gói')).toBeInTheDocument()
    expect(screen.getByText('Không quy đổi')).toBeInTheDocument()
    expect(screen.getByText('Chỉ số nguyên')).toBeInTheDocument()
    expect(screen.queryByText('Ngày tạo')).toBeNull()
  })

  it('shows the history once there is an entry, and no group block for a lone unit', () => {
    state.logs = [{ id: 1 }]
    show(unit(1, 'Kg'))
    expect(screen.queryByText(/Quy đổi cùng nhóm/)).toBeNull()
    expect(screen.getByText('Lịch sử thao tác')).toBeInTheDocument()
  })
})
