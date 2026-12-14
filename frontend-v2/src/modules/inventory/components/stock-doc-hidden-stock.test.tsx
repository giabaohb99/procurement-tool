import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { emptyLine, type LineStockView } from '../utils/stock-doc-form'
import { StockDocLineDialog } from './stock-doc-line-dialog'
import { StockDocLinesTable } from './stock-doc-lines-table'

/**
 * Tồn bị giấu (`qty_before` / `qty_after` null, aaf2b15b9) ở hai chỗ còn lại ngoài ô bảng: thẻ dòng trên màn hẹp và dòng tiêu
 * đề của hộp sửa dòng. Cả hai ghi dấu gạch kèm câu di chuột, không ghi 0, không tô đỏ thiếu hàng.
 */
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => true }))
vi.mock('@/modules/procurement/components/line-attachments', () => ({ LineAttachments: () => null }))

const HINT = 'Không có quyền xem tồn kho này'
const HIDDEN: LineStockView = { before: null, after: null, shortage: 0 }
const line = emptyLine({ id: 21, product_id: 7, product_code: 'VT01', product_name: 'Hộp giấy', unit_name: 'cái', qty: 4 })

function wrap(node: ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
}

describe('hidden stock on the narrow-screen card and the line dialog title', () => {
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

  it('dialog title: writes a dash with the hover sentence', () => {
    wrap(
      <StockDocLineDialog
        line={line}
        index={0}
        docType={STOCK_DOC_TYPE_CODE.RECEIPT}
        lines={[line]}
        editable={false}
        saleLine={false}
        brands={[]}
        units={[]}
        stock={HIDDEN}
        onOpenChange={vi.fn()}
        onChange={vi.fn()}
        onDelete={vi.fn()}
      />,
    )
    //  Dòng tiêu đề và hai ô Tồn trước / Tồn sau trong thân hộp đều mang câu di chuột.
    const marked = screen.getAllByTitle(HINT)
    expect(marked.map((node) => node.textContent?.trim())).toEqual(['· Tồn trước — · Tồn sau —', '—', '—'])
    expect(screen.queryByText(/thiếu/)).not.toBeInTheDocument()
  })
})
