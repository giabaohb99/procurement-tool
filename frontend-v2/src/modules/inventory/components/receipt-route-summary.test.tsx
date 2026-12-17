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
    expect(box).toHaveTextContent('1 dòng vào Nguyên liệu')
    expect(box).toHaveTextContent('1 dòng vào Bao bì')
    expect(box).toHaveTextContent('1 dòng vào Lỗi')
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
    expect(box).toHaveTextContent('2 dòng vào Nguyên liệu')
    expect(box).toHaveTextContent('1 dòng chưa xếp được')
    expect(box).not.toHaveTextContent('tách thành')
  })

  //  Bản phác 16/12 khung 4: 4 dòng vào Kho Dego Cần Thơ (Bao bì 2, Nguyên liệu 2) · 1 dòng vào Lỗi.
  it('tells the item roles of the usable destination, not of the defect bin, and splits only because of the defect line', () => {
    const five = [...lines, emptyLine({ key: 'd', product_id: 4 }), emptyLine({ key: 'e', product_id: 5, condition: 2 })]
    const usable = (index: number, role: number, label: string) =>
      route(index, { warehouse_id: 41, warehouse_name: 'Kho Dego Cần Thơ', item_role: role, item_role_label: label })
    const routes = new Map([
      ['a', usable(0, 2, 'Nguyên liệu')],
      ['b', usable(1, 2, 'Nguyên liệu')],
      ['c', usable(2, 1, 'Bao bì')],
      ['d', usable(3, 1, 'Bao bì')],
      ['e', route(4, { warehouse_id: 42, warehouse_name: 'Lỗi', sub_kind: 3, item_role: 1, item_role_label: 'Bao bì' })],
    ])
    render(<ReceiptRouteSummary lines={five} routes={routes} />)
    const box = screen.getByRole('status', { name: 'Máy sẽ xếp' })
    expect(box).toHaveTextContent('4 dòng vào Kho Dego Cần Thơ(Nguyên liệu 2Bao bì 2)·1 dòng vào Lỗi')
    expect(box).toHaveTextContent('máy tách thành 2 phiếu')
  })

  it('keeps only the reminder about the scrap transfer when no line has a product yet', () => {
    render(<ReceiptRouteSummary lines={[emptyLine()]} routes={new Map()} />)
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
    expect(screen.getByText(/dùng Chuyển chờ hủy/)).toBeInTheDocument()
  })
})
