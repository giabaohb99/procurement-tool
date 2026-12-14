import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { emptyLine } from '../utils/stock-doc-form'
import { getStockDocLineLayout, renderStockDocLineField, type StockDocLineFieldContext } from './stock-doc-line-fields'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

function renderCell(key: string, line = emptyLine()) {
  const ctx: StockDocLineFieldContext = {
    layout: getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [line], true, false),
    editable: true,
    brands: [],
    units: [],
    rowLabel: 'dòng 1',
    entryOpen: true,
    onOpenEntry: vi.fn(),
    onCloseEntry: vi.fn(),
    update: vi.fn(),
  }
  render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField(key, line, ctx)}</QueryClientProvider>)
}

const linked = emptyLine({ product_id: 900, product_code: 'VT001', product_name: 'Hộp giấy', preserved: { source_line_id: 31 } })

describe('PO-linked line on a draft receipt (doc Kho 03 section 6.3)', () => {
  it('lets nobody type a price: the server fills the PO price at confirm time', () => {
    renderCell('unit_cost', linked)
    expect(screen.getByText('Giá ĐMH, máy điền lúc xác nhận')).toBeInTheDocument()
    expect(screen.queryByRole('textbox')).toBeNull()
  })

  it('hides the entry unit price input too', () => {
    renderCell('entry_unit_cost', linked)
    expect(screen.queryByRole('textbox')).toBeNull()
  })

  it('locks the product, since changing it would break the link with the delivery', () => {
    renderCell('product', linked)
    expect(screen.getByText('VT001')).toBeInTheDocument()
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('shows the price of a free line on a draft as read-only text, no input (D19)', () => {
    renderCell('unit_cost', emptyLine({ product_id: 5, unit_cost: 4200 }))
    expect(screen.queryByLabelText('Đơn giá dòng 1')).not.toBeInTheDocument()
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.getByText('4.200')).toBeInTheDocument()
  })

  it('has no VAT input on a draft either (D19)', () => {
    renderCell('vat_rate', emptyLine({ product_id: 5, vat_rate: 8 }))
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.getByText('8%')).toBeInTheDocument()
  })
})
