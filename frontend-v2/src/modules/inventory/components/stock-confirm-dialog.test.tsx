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

function renderDialog(result: StockPreviewResult | null, onAgree = vi.fn(), notes?: Map<number, string>) {
  render(
    <StockConfirmDialog
      open
      onOpenChange={() => {}}
      result={result}
      productCodeByLine={new Map([[1, 'VT01']])}
      noteByLine={notes}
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

  it('prints the lot under the item code on receipts too, and nothing when there is no note (S-XN)', () => {
    renderDialog({ posted: false, errors: [], warnings: [], lines: [leg, { ...leg, line_id: 9, line_no: 2 }] }, vi.fn(), new Map([[1, 'Không lô']]))
    expect(screen.getByText('VT01').closest('td')).toHaveTextContent('VT01Không lô')
    expect(screen.getAllByText('Không lô')).toHaveLength(1)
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

  describe('Thực xuất table', () => {
    const baseRow = {
      lineId: 1, lineNo: 1, productCode: 'VT01', productName: 'Vật tư', unitName: 'Cái', requested: 4, factor: 1, byEntryUnit: false,
    }
    const blocked: StockPreviewResult = {
      posted: false,
      errors: [{ rule: 'r1', level: 'error', message: 'Kho không thuộc công ty của phiếu.' }],
      warnings: [],
      lines: [],
    }
    const warnOnly: StockPreviewResult = { posted: false, errors: [], warnings: [], lines: [] }
    function renderActual(
      row: typeof baseRow & { before: number | null; beforeHidden?: boolean },
      result: StockPreviewResult = blocked,
      notes?: Map<number, string>,
    ) {
      render(
        <StockConfirmDialog
          open
          onOpenChange={() => {}}
          result={result}
          productCodeByLine={new Map()}
          warehouseNameById={new Map()}
          pending={false}
          onAgree={vi.fn()}
          actualRows={[row]}
          noteByLine={notes}
        />,
      )
      return screen.getByText('VT01').closest('tr')!.querySelectorAll('td')
    }

    //  F1 bấm thử 15/12: lần xác nhận bị trả 400 không kèm tồn mà hộp ghi *Không có quyền xem tồn kho này*, kể cả với Admin.
    it('says chưa tính, not no permission, when a blocked confirm came back without stock', () => {
      const cells = renderActual({ ...baseRow, before: null })
      expect(cells[4].textContent).toBe('chưa tính')
      expect(cells[5].textContent).toBe('chưa tính')
      expect(screen.queryByTitle('Không có quyền xem tồn kho này')).not.toBeInTheDocument()
    })

    it('keeps the no-permission hint only when the server really hid the stock', () => {
      const cells = renderActual({ ...baseRow, before: null, beforeHidden: true })
      expect(cells[4].textContent).toBe('—')
      expect(cells[4]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
      expect(cells[5]).toHaveAttribute('title', 'Không có quyền xem tồn kho này')
    })

    it('leaves Tồn sau empty, without the hidden hint, while the quantity box is cleared', () => {
      const cells = renderActual({ ...baseRow, before: 10 }, warnOnly)
      fireEvent.change(screen.getByLabelText('Thực xuất dòng 1'), { target: { value: '' } })
      expect(cells[4].textContent).toBe('10')
      expect(cells[5].textContent).toBe('')
      expect(cells[5]).not.toHaveAttribute('title')
    })

    //  Demo dev 21/12: hộp *Chưa xác nhận được phiếu* của phiếu xuất (có cột Thực xuất) vẫn hiện nút đồng ý.
    it('offers no agree button and no quantity box when a blocking error comes back', () => {
      renderActual({ ...baseRow, before: 10 })
      expect(screen.getByText('Chưa xác nhận được phiếu')).toBeInTheDocument()
      expect(screen.queryByRole('button', { name: 'Đồng ý xác nhận' })).not.toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
      expect(screen.queryByLabelText('Thực xuất dòng 1')).not.toBeInTheDocument()
    })

    it('prints lot, expiry and serial count under the item name (S-XN)', () => {
      const cells = renderActual({ ...baseRow, before: 10 }, warnOnly, new Map([[1, 'Lô L01 · HSD 01/06/2027 · 3 seri']]))
      expect(cells[1]).toHaveTextContent('Vật tưLô L01 · HSD 01/06/2027 · 3 seri')
    })

    it('still lets the keeper type Thực xuất and agree when there are only warnings', () => {
      renderActual({ ...baseRow, before: 10 }, warnOnly)
      expect(screen.getByLabelText('Thực xuất dòng 1')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Đồng ý xác nhận' })).toBeInTheDocument()
    })

    //  Demo dev 21/12 (N17): sao chép phiếu xuất 300, sửa thành 30 rồi bấm Xác nhận; hộp dựng khi phiếu chưa nạp lại nên ô
    //  Thực xuất giữ 300 và báo lỗi. Ô chưa gõ phải theo số trên phiếu mới nhất.
    it('follows the latest Số thực of the doc when the keeper has not typed yet', () => {
      const props = {
        open: true,
        onOpenChange: () => {},
        result: warnOnly,
        productCodeByLine: new Map<number, string>(),
        warehouseNameById: new Map<number, string>(),
        pending: false,
        onAgree: vi.fn(),
      }
      const { rerender } = render(<StockConfirmDialog {...props} actualRows={[{ ...baseRow, requested: 300, before: 500 }]} />)
      rerender(<StockConfirmDialog {...props} actualRows={[{ ...baseRow, requested: 30, before: 500 }]} />)
      expect(screen.getByLabelText('Thực xuất dòng 1')).toHaveValue('30')
      expect(screen.queryByText(/Không lớn hơn số trên phiếu/)).not.toBeInTheDocument()
      fireEvent.click(screen.getByRole('button', { name: 'Đồng ý xác nhận' }))
      expect(props.onAgree).toHaveBeenCalledWith([])
    })

    //  F4: cột từng tên *SL yêu cầu* mà lấy số ở ô *Số thực*; bảng dòng có cột *Số yêu cầu* là ô khác.
    it('labels the column after the Số thực field it reads, not SL yêu cầu', () => {
      renderActual({ ...baseRow, before: 10 })
      expect(screen.getByRole('columnheader', { name: 'Số thực trên phiếu' })).toBeInTheDocument()
      expect(screen.queryByRole('columnheader', { name: 'SL yêu cầu' })).not.toBeInTheDocument()
    })
  })

  it('shows a loading line, not an agree button, while the preview is still coming', () => {
    renderDialog(null)
    expect(screen.getByText(/Đang tính tồn/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Đồng ý xác nhận' })).not.toBeInTheDocument()
  })
})
