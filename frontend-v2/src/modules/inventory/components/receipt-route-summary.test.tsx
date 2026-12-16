import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { ReceiptRouteLine } from '../types/stock-doc'
import { emptyLine } from '../utils/stock-doc-form'
import { ReceiptRouteSummary } from './receipt-route-summary'

function route(index: number, over: Partial<ReceiptRouteLine> = {}): ReceiptRouteLine {
  return {
    index,
    product_id: 1,
    warehouse_id: 11,
    warehouse_code: 'DCT-NL',
    warehouse_name: 'Nguyên liệu',
    sub_kind: 1,
    uses_stock_ledger: true,
    error: '',
    ...over,
  }
}

describe('ReceiptRouteSummary (dòng gom Máy sẽ xếp)', () => {
  const lines = [
    emptyLine({ key: 'a', product_id: 1 }),
    emptyLine({ key: 'b', product_id: 2 }),
    emptyLine({ key: 'c', product_id: 3, condition: 2 }),
  ]

  it('groups lines per sub and announces how many docs confirming will create', () => {
    const routes = new Map([
      ['a', route(0)],
      ['b', route(1, { warehouse_id: 12, warehouse_name: 'Bao bì' })],
      ['c', route(2, { warehouse_id: 13, warehouse_name: 'Lỗi', sub_kind: 3 })],
    ])
    render(<ReceiptRouteSummary lines={lines} routes={routes} />)
    const box = screen.getByRole('status', { name: 'Máy sẽ xếp' })
    expect(box).toHaveTextContent('Nguyên liệu · 1 dòng')
    expect(box).toHaveTextContent('Bao bì · 1 dòng')
    expect(box).toHaveTextContent('Lỗi · 1 dòng')
    expect(box).toHaveTextContent('máy tách thành 3 phiếu')
  })

  it('counts lines the server could not route, and does not promise a split for a single sub', () => {
    const routes = new Map([
      ['a', route(0)],
      ['b', route(1)],
      ['c', route(2, { warehouse_id: null, error: 'Kho Dego Cần Thơ chưa có kho con Lỗi' })],
    ])
    render(<ReceiptRouteSummary lines={lines} routes={routes} />)
    const box = screen.getByRole('status', { name: 'Máy sẽ xếp' })
    expect(box).toHaveTextContent('Nguyên liệu · 2 dòng')
    expect(box).toHaveTextContent('1 dòng chưa xếp được')
    expect(box).not.toHaveTextContent('tách thành')
  })

  it('keeps only the reminder about the scrap transfer when no line has a product yet', () => {
    render(<ReceiptRouteSummary lines={[emptyLine()]} routes={new Map()} />)
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
    expect(screen.getByText(/dùng Chuyển chờ hủy/)).toBeInTheDocument()
  })
})
