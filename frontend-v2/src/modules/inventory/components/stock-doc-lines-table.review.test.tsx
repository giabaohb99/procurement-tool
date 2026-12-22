import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { StockDocLineDraft } from '../types/stock-doc'
import { emptyLine } from '../utils/stock-doc-form'
import { StockDocLinesTable } from './stock-doc-lines-table'

/**
 * Rà ô seri ở bảng dòng phiếu (bao-CR-810, biên bản 261221-ra-ma-lo-cum-a-b.md mục 15): bảng dựng cột từ một bản layout chép tay
 * trong `useMemo`, cờ nào quên chép thì cột mất dù hàm dựng cột vẫn đúng. Bài kiểm ở mức bảng vẽ ra, không ở mức hàm.
 * Các bài `it.fails` là lỗi chưa sửa (thiếu `serials`, `postedCost`, `editable`); sửa xong bỏ `.fails`.
 */
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => false }))

const line = emptyLine({ id: 21, product_id: 7, product_code: 'VT01', product_name: 'Hộp giấy', unit_name: 'cái', qty: 4 })

function headers(lines: StockDocLineDraft[], editable: boolean, serialsOff = false): string[] {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <StockDocLinesTable
        docType={STOCK_DOC_TYPE_CODE.ISSUE}
        lines={lines}
        onChange={vi.fn()}
        onAddLine={vi.fn()}
        onOpenLine={vi.fn()}
        editable={editable}
        saleLine={false}
        brands={[]}
        units={[]}
        stockByLine={new Map()}
        serialsOff={serialsOff}
      />
    </QueryClientProvider>,
  )
  return screen.getAllByRole('columnheader').map((cell) => cell.textContent ?? '')
}

describe('bảng dòng phiếu: cột vẽ ra khớp layout', () => {
  it.fails('phiếu nháp có cột Số seri', () => {
    expect(headers([line], true).some((text) => text.includes('Số seri'))).toBe(true)
  })

  it.fails('phiếu chỉ xem có dòng mang seri vẫn có cột Số seri', () => {
    expect(headers([{ ...line, serial_nos: ['SN-1'] }], false).some((text) => text.includes('Số seri'))).toBe(true)
  })

  it('chuyển hai bước không có cột Số seri', () => {
    expect(headers([line], true, true).some((text) => text.includes('Số seri'))).toBe(false)
  })

  it.fails('phiếu xuất đã xác nhận có đơn giá máy ghi thì có cột Đơn giá', () => {
    expect(headers([{ ...line, unit_cost: 950, amount: 3800 }], false).some((text) => text.startsWith('Đơn giá'))).toBe(true)
  })

  it.fails('phiếu chỉ xem không có dấu sao bắt buộc ở tiêu đề cột', () => {
    expect(headers([line], false).filter((text) => text.includes('*'))).toEqual([])
  })
})
