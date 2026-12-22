import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import type { RoleSummary } from '../types/warehouse-site'
import { RoleSummaryStrip } from './role-summary-strip'

const SUMMARY: RoleSummary[] = [
  {
    item_role: 1,
    item_role_label: 'Vật tư bao bì',
    totals: [
      { unit_name: 'Cái', qty: 1200 },
      { unit_name: 'Cuộn', qty: 30 },
    ],
    item_count: 3,
    groups: [
      { item_group: 'Nhãn', totals: [{ unit_name: 'Cuộn', qty: 30 }], item_count: 1 },
      { item_group: 'Chai', totals: [{ unit_name: 'Cái', qty: 1200 }], item_count: 1 },
      { item_group: '', totals: [{ unit_name: 'Cái', qty: 5 }], item_count: 1 },
    ],
  },
  //  Mã chưa gắn Loại mã (số 0) vẫn phải bấm lọc được: đó là nhóm người ta cần tìm để đi gắn.
  {
    item_role: 0,
    item_role_label: 'Chưa phân loại',
    totals: [{ unit_name: 'kg', qty: 2 }],
    item_count: 1,
    groups: [{ item_group: '', totals: [{ unit_name: 'kg', qty: 2 }], item_count: 1 }],
  },
  //  Loại mã không còn mã nào dùng được thì không hiện.
  { item_role: 2, item_role_label: 'Nguyên liệu', totals: [], item_count: 0, groups: [] },
]

function renderStrip(activeRole: string | null = null, activeGroup: string | null = null) {
  const onPick = vi.fn()
  render(<RoleSummaryStrip summary={SUMMARY} activeRole={activeRole} activeGroup={activeGroup} onPick={onPick} />)
  return onPick
}

describe('RoleSummaryStrip (bao-CR-810 rút gọn kho con, khung 1)', () => {
  it('shows each role with its totals per unit and its groups, hiding an empty role', () => {
    renderStrip()
    expect(screen.getByRole('button', { name: /Vật tư bao bì\s*1\.200 cái · 30 cuộn/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Nhãn 30 cuộn' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Chưa có phân loại hàng 5 cái' })).toBeDisabled()
    expect(screen.queryByText('Nguyên liệu')).not.toBeInTheDocument()
  })

  it('does not repeat a lone blank group in brackets', () => {
    renderStrip()
    expect(screen.getByRole('button', { name: /Chưa phân loại\s*2 kg/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Chưa có phân loại hàng 2 kg' })).not.toBeInTheDocument()
  })

  it('filters by role with the group cleared, and by role plus group in one pick', async () => {
    const onPick = renderStrip()
    await userEvent.click(screen.getByRole('button', { name: /Chưa phân loại\s*2 kg/ }))
    expect(onPick).toHaveBeenLastCalledWith('0', null)
    await userEvent.click(screen.getByRole('button', { name: 'Chai 1.200 cái' }))
    expect(onPick).toHaveBeenLastCalledWith('1', 'Chai')
  })

  it('clears the filter when the active role is clicked again, and goes back to the role from an active group', async () => {
    const onRole = renderStrip('1')
    const role = screen.getByRole('button', { name: /Vật tư bao bì/ })
    expect(role).toHaveAttribute('aria-pressed', 'true')
    await userEvent.click(role)
    expect(onRole).toHaveBeenLastCalledWith(null, null)
  })

  it('marks the active group and drops back to the whole role on a second click', async () => {
    const onPick = renderStrip('1', 'Nhãn')
    expect(screen.getByRole('button', { name: /Vật tư bao bì/ })).toHaveAttribute('aria-pressed', 'false')
    const group = screen.getByRole('button', { name: 'Nhãn 30 cuộn' })
    expect(group).toHaveAttribute('aria-pressed', 'true')
    await userEvent.click(group)
    expect(onPick).toHaveBeenLastCalledWith('1', null)
  })

  it('renders nothing when no role has stock', () => {
    const { container } = render(
      <RoleSummaryStrip summary={[SUMMARY[2]]} activeRole={null} activeGroup={null} onPick={vi.fn()} />,
    )
    expect(container).toBeEmptyDOMElement()
  })
})
