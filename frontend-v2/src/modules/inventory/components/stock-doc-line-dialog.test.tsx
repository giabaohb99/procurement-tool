import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { emptyLine, type LineStockView } from '../utils/stock-doc-form'
import { StockDocLineDialog } from './stock-doc-line-dialog'

/** Dòng tiêu đề của hộp sửa dòng phiếu khi tồn bị giấu (aaf2b15b9): dấu gạch kèm câu di chuột, không ghi chữ thiếu. */
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/modules/procurement/components/line-attachments', () => ({ LineAttachments: () => null }))

const HINT = 'Không có quyền xem tồn kho này'
const HIDDEN: LineStockView = { before: null, after: null, shortage: 0 }
const line = emptyLine({ id: 21, product_id: 7, product_code: 'VT01', product_name: 'Hộp giấy', unit_name: 'cái', qty: 4 })

function wrap(node: ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
}

describe('StockDocLineDialog title, hidden stock', () => {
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
