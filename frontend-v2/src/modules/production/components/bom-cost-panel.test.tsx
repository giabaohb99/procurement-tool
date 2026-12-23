import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomLine } from '../types/bom'
import type { BomCost, BomCostLine } from '../types/bom-cost'
import { BomCostPanel } from './bom-cost-panel'
import { BomLineAmount, BomLinePrice } from './bom-line-price'

const state = vi.hoisted(() => ({ cost: null as unknown, save: vi.fn() }))
vi.mock('../hooks/use-bom-cost', () => ({
  useSaveBomFees: () => ({ mutateAsync: state.save, isPending: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))

const line = (over: Partial<BomCostLine>): BomCostLine => ({
  line_id: 1, line_no: 1, line_role: 1, line_role_label: 'Bao bì chứa', component_id: 1, component_code: 'CHT1', component_text: '',
  status: 'ok', amount: '1690.00', reason: '', note: '', price: '1690', price_unit: 'Cái', price_source: 'purchase',
  price_date: '2026-10-12', price_origin: 2, price_doc_id: 502, price_doc_code: 'PO00502', price_supplier: 'Tân Đức',
  price_supplier_name: 'CÔNG TY TNHH TÂN ĐỨC', child_bom_id: null, ...over,
})
const fee = (fee_role: number, label: string, amount: string | null = null, status: 'ok' | 'missing' | 'none' = 'none') => ({ fee_role, label, amount, entered: amount, status })
const cost = (over: Partial<BomCost> = {}): BomCost => ({
  bom_id: 7, unit_name: 'Chai', carton_qty: 12, unit_cost: '1690.00', is_complete: true, has_core: true, has_fee: true, missing_count: 0,
  materials: '1690.00', core: '0.00', fees_total: '0.00', lines: [line({})],
  fees: [fee(11, 'Phí phối', '500.00', 'ok'), fee(12, 'Phí đóng gói'), fee(13, 'Chi phí khác')], ...over,
})
const show = (canEditFees = true) =>
  render(<BomCostPanel cost={state.cost as BomCost} error={null} onRetry={vi.fn()} canEditFees={canEditFees} />)
/** Hai ô tiền của một dòng trong bảng. */
const showLine = (bomLine: Partial<BomLine> = {}) => {
  const props = { line: { id: 1, line_role: 1, ...bomLine } as BomLine, cost: state.cost as BomCost }
  return render(<MemoryRouter><div data-testid="price"><BomLinePrice {...props} /></div><div data-testid="amount"><BomLineAmount {...props} /></div></MemoryRouter>)
}

beforeEach(() => {
  state.cost = cost()
  state.save.mockReset().mockResolvedValue({})
})

describe('BomCostPanel (duoc-CR-876)', () => {
  it('đủ giá: ghi Giá thành và tiền một thùng', () => {
    show()
    expect(screen.getByText('Giá thành 1 Chai')).toBeInTheDocument()
    expect(screen.getByText('1 thùng 12 Chai')).toBeInTheDocument()
    expect(screen.getByText('20.280 đ')).toBeInTheDocument()
    expect(screen.queryByText(/Chưa gồm/)).toBeNull()
  })

  it('dòng có giá: đơn giá, nguồn giá và tiền nằm ngay ở dòng', () => {
    showLine()
    expect(screen.getByTestId('price')).toHaveTextContent('1.690 đ/CáiGiá mua 12/10/2026PO00502 · TÂN ĐỨC')
    expect(screen.getByTestId('amount')).toHaveTextContent('1.690 đ')
    expect(screen.getByRole('link', { name: 'PO00502' })).toHaveAttribute('href', '/procurement/purchase-orders/502')
  })

  it('giá từ sổ Misa không có đơn: ghi tên nhà cung cấp, không có liên kết; máy chủ che hết thì chỉ còn ngày', () => {
    state.cost = cost({ lines: [line({ price_origin: 3, price_doc_id: 0, price_doc_code: '', price_supplier: 'NCC0002' })] })
    const misa = showLine()
    expect(screen.getByTestId('price')).toHaveTextContent('1.690 đ/CáiSổ Misa 12/10/2026TÂN ĐỨC')
    expect(screen.queryByRole('link')).toBeNull()
    misa.unmount()
    state.cost = cost({ lines: [line({ price_doc_id: 0, price_doc_code: '', price_supplier: '', price_supplier_name: '' })] })
    showLine()
    expect(screen.getByTestId('price')).toHaveTextContent(/^1\.690 đ\/CáiGiá mua 12\/10\/2026$/)
  })

  it('bản bao bì cũ chưa có ruột và phí: vẫn ghi Tạm tính dù dòng nào cũng có giá', () => {
    state.cost = cost({ has_core: false, has_fee: false, fees: [fee(11, 'Phí phối'), fee(12, 'Phí đóng gói'), fee(13, 'Chi phí khác')] })
    show()
    expect(screen.getByText('Tạm tính 1 Chai')).toBeInTheDocument()
    expect(screen.getByText('Chưa gồm: ruột, phí gia công.')).toBeInTheDocument()
  })

  it('dòng thiếu giá nói rõ lý do, không hiện 0 đ; dòng khách lo ghi không tính tiền', () => {
    state.cost = cost({
      missing_count: 1, is_complete: false,
      lines: [
        line({ status: 'missing', amount: null, price: null, reason: 'Giá tính theo Bao, không đổi được sang Kg' }),
        line({ line_id: 2, status: 'excluded', amount: null, price: null, reason: 'Khách lo, không tính tiền' }),
      ],
    })
    const missing = showLine()
    expect(screen.getByTestId('price')).toHaveTextContent('Chưa có giáGiá tính theo Bao, không đổi được sang Kg')
    expect(screen.getByTestId('amount')).toHaveTextContent(/^—$/)
    missing.unmount()
    const excluded = showLine({ id: 2 })
    expect(screen.getByTestId('price')).toHaveTextContent('Không tính tiền')
    expect(screen.getByTestId('amount')).toHaveTextContent(/^—$/)
    excluded.unmount()
    show()
    expect(screen.getByText('Chưa gồm: 1 khoản chưa có giá.')).toBeInTheDocument()
  })

  it('chỉ gửi loại phí đã đổi; xóa trắng gửi null; bấm đúp chỉ một lượt lưu', async () => {
    let done: (v: unknown) => void = () => {}
    state.save.mockReturnValue(new Promise((resolve) => { done = resolve }))
    show()
    fireEvent.click(screen.getByRole('button', { name: 'Sửa phí' }))
    fireEvent.focus(screen.getByLabelText('Phí phối'))
    fireEvent.change(screen.getByLabelText('Phí phối'), { target: { value: '' } })
    fireEvent.focus(screen.getByLabelText('Phí đóng gói'))
    fireEvent.change(screen.getByLabelText('Phí đóng gói'), { target: { value: '1.200' } })
    const button = screen.getByRole('button', { name: 'Lưu' })
    fireEvent.click(button)
    fireEvent.click(button)
    expect(state.save.mock.calls).toEqual([[[{ fee_role: 11, amount: null }, { fee_role: 12, amount: 1200 }]]])
    done({})
    await waitFor(() => expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull())
  })

  it('tổng từng nhóm ghi cộng từ mấy dòng, thiếu giá mấy dòng; dòng khách lo không đếm', () => {
    state.cost = cost({ missing_count: 1, lines: [line({}), line({ line_id: 2, status: 'missing', amount: null }), line({ line_id: 3, status: 'excluded', amount: null }), line({ line_id: 4, line_role: 9 })] })
    show()
    expect(screen.getByText('1 dòng, thiếu giá 1 dòng')).toBeInTheDocument()
    expect(screen.getByText('1 dòng')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Giải thích Bao bì, vật tư' })).toBeInTheDocument()
  })

  it('dòng phí của định mức lấy tiền ở phí gia công', () => {
    showLine({ id: 9, line_role: 11 })
    expect(screen.getByTestId('price')).toHaveTextContent('Nhập ở Phí gia công')
    expect(screen.getByTestId('amount')).toHaveTextContent('500 đ')
  })

  it('không có quyền sửa thì không có nút nhập phí', () => {
    show(false)
    expect(screen.queryByRole('button', { name: /phí/ })).toBeNull()
  })
})
