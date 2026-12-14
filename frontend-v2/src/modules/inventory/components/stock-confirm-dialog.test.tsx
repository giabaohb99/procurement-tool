import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import type { StockPreviewResult } from '../types/stock-doc'
import { StockConfirmDialog } from './stock-confirm-dialog'

const leg = {
  line_id: 1,
  line_no: 1,
  product_id: 7,
  warehouse_id: 2,
  brand_id: null,
  condition: 1,
  qty_before: '10',
  qty_change: '-4',
  qty_after: '6',
}

function renderDialog(result: StockPreviewResult | null, onAgree = vi.fn()) {
  render(
    <StockConfirmDialog
      open
      onOpenChange={() => {}}
      result={result}
      productCodeByLine={new Map([[1, 'VT01']])}
      warehouseNameById={new Map([[2, 'Kho A']])}
      pending={false}
      onAgree={onAgree}
    />,
  )
  return onAgree
}

describe('StockConfirmDialog', () => {
  it('shows the blocking error verbatim and offers no way to agree', () => {
    renderDialog({
      posted: false,
      errors: [{ rule: 'r5', level: 'error', message: 'Không đủ hàng: mã VT01 ở kho Kho A đang có 3, cần 4.', line_no: 1 }],
      warnings: [{ rule: 'w1', level: 'warning', message: 'Phiếu có ngày trước các phiếu đã ghi.' }],
      lines: [leg],
    })
    expect(screen.getByText(/Không đủ hàng: mã VT01/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Đồng ý xác nhận' })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
  })

  it('lists stock before and after with warnings, and agreeing calls back once', () => {
    const onAgree = renderDialog({
      posted: false,
      errors: [],
      warnings: [{ rule: 'w2', level: 'warning', message: 'Dòng VT01 chưa có giá.' }],
      lines: [leg],
    })
    expect(screen.getByText('Dòng VT01 chưa có giá.')).toBeInTheDocument()
    expect(screen.getByText('VT01')).toBeInTheDocument()
    expect(screen.getByText('Kho A')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Đồng ý xác nhận' }))
    expect(onAgree).toHaveBeenCalledTimes(1)
  })

  it('writes a dash in Thay đổi when only qty_change is hidden, never 0', () => {
    renderDialog({ posted: false, errors: [], warnings: [], lines: [{ ...leg, qty_change: null }] })
    const cells = screen.getByText('VT01').closest('tr')!.querySelectorAll('td')
    expect(cells[3].textContent).toBe('10')
    expect(cells[4].textContent).toBe('—')
    expect(cells[4]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
  })

  it('writes a dash for hidden stock (null) and paints nothing red', () => {
    renderDialog({ posted: false, errors: [], warnings: [], lines: [{ ...leg, qty_before: null, qty_after: null }] })
    const cells = screen.getByText('VT01').closest('tr')!.querySelectorAll('td')
    expect(cells[3].textContent).toBe('—')
    //  Cột Thay đổi cũng gạch: số đếm trừ thay đổi là ra tồn sổ.
    expect(cells[4].textContent).toBe('—')
    expect(cells[4]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
    expect(cells[5].textContent).toBe('—')
    expect(cells[5].className).not.toContain('text-destructive')
    expect(cells[3]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
    expect(cells[5]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
  })

  it('shows a loading line, not an agree button, while the preview is still coming', () => {
    renderDialog(null)
    expect(screen.getByText(/Đang tính tồn/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Đồng ý xác nhận' })).not.toBeInTheDocument()
  })
})
