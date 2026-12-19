import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { emptyLine, type LineStockView } from '../utils/stock-doc-form'
import { StockDocLinesTable } from './stock-doc-lines-table'

/**
 * Thẻ dòng phiếu trên màn hẹp khi tồn bị giấu (`qty_before` / `qty_after` null, aaf2b15b9): dấu gạch kèm câu di chuột, không
 * ghi 0, không tô đỏ thiếu hàng; có ca đối chứng có số.
 */
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
const mobile = vi.hoisted(() => ({ value: true }))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => mobile.value }))

const HINT = 'Không có quyền xem tồn kho này'
const HIDDEN: LineStockView = { before: null, after: null, shortage: 0 }
const line = emptyLine({ id: 21, product_id: 7, product_code: 'VT01', product_name: 'Hộp giấy', unit_name: 'cái', qty: 4 })

function wrap(node: ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
}

describe('StockDocLinesTable card (narrow screen), hidden stock', () => {
  it('card: writes a dash with the hover sentence, not 0 and not red', () => {
    wrap(
      <StockDocLinesTable
        docType={STOCK_DOC_TYPE_CODE.RECEIPT}
        lines={[line]}
        onChange={vi.fn()}
        onAddLine={vi.fn()}
        onOpenLine={vi.fn()}
        editable={false}
        saleLine={false}
        brands={[]}
        units={[]}
        stockByLine={new Map([[21, HIDDEN]])}
      />,
    )
    const text = screen.getByText(/Tồn trước/)
    expect(text).toHaveTextContent('Tồn trước —, tồn sau —')
    expect(text).toHaveAttribute('title', HINT)
    expect(text.className).not.toContain('text-destructive')
  })

  it('card: keeps the numbers and no hover sentence when the server sends them', () => {
    wrap(
      <StockDocLinesTable
        docType={STOCK_DOC_TYPE_CODE.RECEIPT}
        lines={[line]}
        onChange={vi.fn()}
        onAddLine={vi.fn()}
        onOpenLine={vi.fn()}
        editable={false}
        saleLine={false}
        brands={[]}
        units={[]}
        stockByLine={new Map([[21, { before: 3, after: 7, shortage: 0 }]])}
      />,
    )
    const text = screen.getByText(/Tồn trước/)
    expect(text).toHaveTextContent('Tồn trước 3, tồn sau 7')
    expect(text).not.toHaveAttribute('title')
  })

  it('card: a confirmed receipt line without brand reads Chưa có thương hiệu; a draft reads the hint', () => {
    const blank = { ...line, brand_id: null }
    const props = {
      docType: STOCK_DOC_TYPE_CODE.RECEIPT,
      lines: [blank],
      onChange: vi.fn(),
      onAddLine: vi.fn(),
      onOpenLine: vi.fn(),
      saleLine: false,
      brands: [],
      units: [],
      stockByLine: new Map<number, LineStockView>(),
    }
    const { unmount } = wrap(<StockDocLinesTable {...props} editable={false} />)
    expect(screen.getByText(/Chưa có thương hiệu ·/)).toBeInTheDocument()
    expect(screen.queryByText(/Theo mã/)).not.toBeInTheDocument()
    unmount()
    wrap(<StockDocLinesTable {...props} editable />)
    expect(screen.getByText(/Theo mã \(chưa có thì DEGO\) ·/)).toBeInTheDocument()
  })
})

/** Soát dev 19/12/2026: người dùng không hiểu cột *Đơn vị giao dịch*, *Quy cách thùng*; tiêu đề cột phải có dấu (?) giải thích. */
describe('StockDocLinesTable headers, hover explanations', () => {
  it('hard columns carry a (?) next to the header, plain columns do not', () => {
    mobile.value = false
    try {
      wrap(
        <StockDocLinesTable
          docType={STOCK_DOC_TYPE_CODE.RECEIPT}
          lines={[line]}
          onChange={vi.fn()}
          onAddLine={vi.fn()}
          onOpenLine={vi.fn()}
          editable
          saleLine={false}
          brands={[]}
          units={[]}
          stockByLine={new Map<number, LineStockView>()}
        />,
      )
      for (const field of ['Đơn vị giao dịch', 'Số theo đơn vị giao dịch', 'Hệ số', 'Số thùng', 'Quy cách thùng']) {
        expect(screen.getByRole('button', { name: `${field} nghĩa là gì` })).toBeInTheDocument()
      }
      expect(screen.queryByRole('button', { name: 'Thương hiệu nghĩa là gì' })).not.toBeInTheDocument()
    } finally {
      mobile.value = true
    }
  })
})
