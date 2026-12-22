import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { buildProductStockParams } from '../utils/product-stock'
import { ProductStockChips } from './product-stock-chips'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  data: undefined as unknown,
  calls: [] as Array<{ params: Record<string, unknown>; enabled: boolean | undefined }>,
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => state.perms.has(`${entity}.${action}`) }),
}))
vi.mock('@/modules/inventory/hooks/use-stock-balances', () => ({
  useStockBalances: (params: Record<string, unknown>, opts: { enabled?: boolean }) => {
    state.calls.push({ params, enabled: opts.enabled })
    return { data: state.data }
  },
}))

const row = (patch: Record<string, unknown> = {}) => ({
  id: 1,
  qty: '10',
  unit_name: 'chai',
  condition: 1,
  owner_type: 1,
  bucket: 'usable',
  site_kind: 'site',
  lot_no: '',
  exp_date: null,
  ...patch,
})

const renderChips = () =>
  render(
    <MemoryRouter>
      <ProductStockChips productId={7} />
    </MemoryRouter>,
  )

describe('ProductStockChips', () => {
  beforeEach(() => {
    state.perms = new Set(['stock.read'])
    state.data = { items: [row()], total: 1 }
    state.calls = []
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date(2026, 11, 22, 9, 0, 0))
  })
  afterEach(() => vi.useRealTimers())

  it('uses exactly the stock tab parameters so opening the page costs one request, not two', () => {
    renderChips()
    expect(state.calls[0].params).toEqual(buildProductStockParams(7))
    expect(state.calls[0].enabled).toBe(true)
  })

  it('renders nothing and does not call the API without stock.read', () => {
    state.perms = new Set()
    const { container } = renderChips()
    expect(state.calls[0].enabled).toBe(false)
    expect(container).toBeEmptyDOMElement()
  })

  it('renders nothing while loading (no half-built zero)', () => {
    state.data = undefined
    const { container } = renderChips()
    expect(container).toBeEmptyDOMElement()
  })

  it('renders nothing instead of crashing the product page when the response has no items list', () => {
    state.data = { total: 0 }
    const { container } = renderChips()
    expect(container).toBeEmptyDOMElement()
  })

  it('counts only usable stock, and links to the stock tab of this page', () => {
    state.data = {
      items: [
        row({ qty: '10' }),
        row({ id: 2, qty: '4', bucket: 'defect', condition: 2 }),
        row({ id: 3, qty: '6', site_kind: 'transit' }),
      ],
      total: 3,
    }
    renderChips()
    const chip = screen.getByRole('link', { name: /Tồn dùng được: 10 chai/ })
    expect(chip).toHaveAttribute('href', '/?tab=stock')
    expect(chip.getAttribute('title')).toMatch(/Tổng tồn 20 chai, dùng được 10 chai/)
  })

  it('says "Hết hàng" when no warehouse holds the code', () => {
    state.data = { items: [], total: 0 }
    renderChips()
    expect(screen.getByRole('link', { name: 'Hết hàng' })).toBeInTheDocument()
  })

  it('marks the number with + when the page cap cut rows off, so nobody reads a partial sum as the total', () => {
    state.data = { items: [row()], total: 300 }
    renderChips()
    expect(screen.getByRole('link', { name: /Tồn dùng được: 10\+ chai/ })).toBeInTheDocument()
  })

  it('adds an expiry chip only for usable lots that are expired or within 30 days', () => {
    state.data = { items: [row({ lot_no: 'A', exp_date: '2028-01-01' })], total: 1 }
    const { unmount } = renderChips()
    expect(screen.queryByText(/hết hạn/)).not.toBeInTheDocument()
    unmount()

    state.data = { items: [row({ lot_no: 'A', exp_date: '2027-01-05' })], total: 1 }
    const second = renderChips()
    expect(screen.getByRole('link', { name: 'Có lô sắp hết hạn' })).toBeInTheDocument()
    second.unmount()

    state.data = {
      items: [row({ lot_no: 'A', exp_date: '2027-01-05' }), row({ id: 2, lot_no: 'B', exp_date: '2026-12-01' })],
      total: 2,
    }
    const third = renderChips()
    expect(screen.getByRole('link', { name: 'Có lô đã hết hạn' })).toBeInTheDocument()
    third.unmount()

    //  Lô hết hạn đã nằm ở ngăn lỗi thì không nhắc nữa.
    state.data = { items: [row({ lot_no: 'B', exp_date: '2026-12-01', bucket: 'defect', condition: 2 })], total: 1 }
    renderChips()
    expect(screen.queryByText(/hết hạn/)).not.toBeInTheDocument()
  })
})
