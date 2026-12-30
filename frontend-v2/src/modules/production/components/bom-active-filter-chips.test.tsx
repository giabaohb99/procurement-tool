import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { ALL, type BomListFilterValues } from '../hooks/use-bom-list-filters'
import { BomActiveFilterChips } from './bom-active-filter-chips'

vi.mock('../hooks/use-bom-filter-product', () => ({ useBomFilterProduct: () => ({ product: { id: 5, code: 'NHAN5', name: 'Nhãn' }, remember: vi.fn() }) }))
vi.mock('../hooks/use-waste-sets', () => ({ useWasteSets: () => ({ data: [] }) }))
vi.mock('../hooks/use-legal-ref-options', () => ({ useLegalProcessorOptions: () => ({ options: [{ value: '9', label: 'Xưởng A' }] }) }))

const NONE: BomListFilterValues = {
  statuses: [], processor: ALL, purpose: ALL, isDefault: ALL, role: ALL, unnamed: ALL, revision: ALL, from: '', to: '',
  validity: ALL, component: ALL, carton: ALL, wasteSet: ALL, validFrom: '', validTo: '',
}
const show = (values: Partial<BomListFilterValues>, mobile = false) => {
  const setFilter = vi.fn()
  render(<QueryClientProvider client={new QueryClient()}><BomActiveFilterChips mobile={mobile} values={{ ...NONE, ...values }} setFilter={setFilter} /></QueryClientProvider>)
  return setFilter
}

describe('BomActiveFilterChips', () => {
  it('on wide screens leaves out the filters already visible in the toolbar', () => {
    show({ statuses: ['3'], processor: '9', component: '5' })
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(['Có vật tư: NHAN5'])
  })

  it('on phones also shows the everyday filters', () => {
    show({ statuses: ['3', '4'], processor: '9', validity: 'expired' }, true)
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(['Hiệu lực, Hết hiệu lực', 'Làm tại: Xưởng A', 'Quá hạn'])
  })

  it('clears both ends of a date range at once', async () => {
    const setFilter = show({ validFrom: '2026-01-01', validTo: '2026-01-31' })
    await userEvent.click(screen.getByRole('button', { name: 'Bỏ lọc Hiệu lực: 01/01/2026 – 31/01/2026' }))
    expect(setFilter).toHaveBeenCalledWith({ valid_from: null, valid_to: null })
  })

  it('draws nothing when no filter is on', () => {
    show({}, true)
    expect(screen.queryByRole('group')).toBeNull()
  })
})
