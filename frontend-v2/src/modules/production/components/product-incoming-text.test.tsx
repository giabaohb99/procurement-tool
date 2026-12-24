import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductIncomingText } from './product-incoming-text'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  query: {} as Record<string, unknown>,
  codes: [] as string[],
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => state.perms.has(`${entity}.${action}`) }),
}))
vi.mock('@/modules/inventory/hooks/use-stock-matrix', () => ({
  useStockItem: (code: string) => {
    state.codes.push(code)
    return state.query
  },
}))

const setKpi = (kpi: Record<string, unknown>, patch: Record<string, unknown> = {}) => {
  state.query = { data: { product: { code: 'A1', unit_name: 'Chai' }, kpi, can_see_incoming: true, ...patch } }
}

describe('ProductIncomingText', () => {
  beforeEach(() => {
    state.perms = new Set(['stock.read', 'purchase_order.read'])
    state.codes = []
    setKpi({ incoming_qty: '480', incoming_unconverted: [] })
  })

  it('shows the quantity on order in the stock unit', () => {
    render(<ProductIncomingText productCode="A1" />)
    expect(screen.getByText('480 Chai')).toBeInTheDocument()
    expect(screen.queryByText(/chưa quy đổi/)).not.toBeInTheDocument()
  })

  it('keeps cartons apart from bottles instead of adding them up', () => {
    setKpi({ incoming_qty: 480, incoming_unconverted: [{ unit_name: 'Thùng', qty: '10' }] })
    render(<ProductIncomingText productCode="A1" />)
    expect(screen.getByText('480 Chai')).toBeInTheDocument()
    expect(screen.getByText('và 10 Thùng chưa quy đổi')).toBeInTheDocument()
  })

  it('shows only the unconverted part when nothing could be converted', () => {
    setKpi({ incoming_qty: '0', incoming_unconverted: [{ unit_name: 'Cây', qty: 5 }] })
    render(<ProductIncomingText productCode="A1" />)
    expect(screen.getByText('5 Cây chưa quy đổi')).toBeInTheDocument()
    expect(screen.queryByText(/Chai/)).not.toBeInTheDocument()
  })

  it.each(['stock.read', 'purchase_order.read'])('does not ask the server without %s', (missing) => {
    state.perms.delete(missing)
    const { container } = render(<ProductIncomingText productCode="A1" />)
    expect(container).toBeEmptyDOMElement()
    expect(state.codes).toEqual([''])
  })

  it('draws nothing when nothing is coming, on error, while showing another code, or when the server hides the number', () => {
    const cases = [
      () => setKpi({ incoming_qty: 0, incoming_unconverted: [] }),
      () => setKpi({ incoming_qty: null }, { can_see_incoming: false }),
      () => setKpi({ incoming_qty: 9 }, { scope_message: 'Chưa được giao kho nào' }),
      () => { setKpi({ incoming_qty: 9 }); state.query.isError = true },
      () => { setKpi({ incoming_qty: 9 }); state.query.isPlaceholderData = true },
      () => { state.query = { data: undefined } },
    ]
    for (const prepare of cases) {
      prepare()
      const { container, unmount } = render(<ProductIncomingText productCode="A1" />)
      expect(container).toBeEmptyDOMElement()
      unmount()
    }
  })
})
