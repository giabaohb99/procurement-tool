import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomLine } from '../types/bom'
import type { BomCost, BomCostLine } from '../types/bom-cost'
import { BomCostPanel } from './bom-cost-panel'

const state = vi.hoisted(() => ({ cost: null as unknown, save: vi.fn() }))
vi.mock('../hooks/use-bom-cost', () => ({
  useBomCost: () => ({ data: state.cost, isLoading: false, error: null, refetch: vi.fn() }),
  useSaveBomFees: () => ({ mutateAsync: state.save, isPending: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))

const line = (over: Partial<BomCostLine>): BomCostLine => ({
  line_id: 1, line_no: 1, line_role: 1, line_role_label: 'Bao bì chứa', component_id: 1, component_code: 'CHT1', component_text: '',
  status: 'ok', amount: '1690.00', reason: '', note: '', price: '1690', price_unit: 'Cái', price_source: 'purchase',
  price_date: '2026-10-12', child_bom_id: null, ...over,
})
const fee = (fee_role: number, label: string, amount: string | null = null, status: 'ok' | 'missing' | 'none' = 'none') => ({ fee_role, label, amount, entered: amount, status })
const cost = (over: Partial<BomCost> = {}): BomCost => ({
  bom_id: 7, unit_name: 'Chai', carton_qty: 12, unit_cost: '1690.00', is_complete: true, has_core: true, has_fee: true, missing_count: 0,
  materials: '1690.00', core: '0.00', fees_total: '0.00', lines: [line({})],
  fees: [fee(11, 'Phí phối', '500.00', 'ok'), fee(12, 'Phí đóng gói'), fee(13, 'Chi phí khác')], ...over,
})
const show = (canEditFees = true) =>
  render(
    <MemoryRouter>
      <BomCostPanel bomId={7} lines={[{ id: 1, component_name: 'Chai nhựa 450ml' } as BomLine]} canEditFees={canEditFees} />
    </MemoryRouter>,
  )

beforeEach(() => {
  state.cost = cost()
  state.save.mockReset().mockResolvedValue({})
})

describe('BomCostPanel (duoc-CR-876)', () => {
  it('đủ giá: ghi Giá thành, tiền một thùng, tên hàng và nguồn giá', () => {
    show()
    expect(screen.getByText('Giá thành cho 1 Chai, chưa VAT')).toBeInTheDocument()
    expect(screen.getByText(/1 thùng 12 Chai: 20\.280 đ/)).toBeInTheDocument()
    expect(screen.getByText(/Chai nhựa 450ml/)).toBeInTheDocument()
    expect(screen.getByText(/Giá mua 1\.690 đ\/Cái ngày 12\/10\/2026/)).toBeInTheDocument()
    expect(screen.queryByText(/Chưa gồm/)).toBeNull()
  })

  it('bản bao bì cũ chưa có ruột và phí: vẫn ghi Tạm tính dù dòng nào cũng có giá', () => {
    state.cost = cost({ has_core: false, has_fee: false, fees: [fee(11, 'Phí phối'), fee(12, 'Phí đóng gói'), fee(13, 'Chi phí khác')] })
    show()
    expect(screen.getByText('Tạm tính cho 1 Chai, chưa VAT')).toBeInTheDocument()
    expect(screen.getByText('Chưa gồm: ruột, phí gia công.')).toBeInTheDocument()
  })

  it('dòng thiếu giá nói rõ lý do, không hiện 0 đ; dòng khách lo ghi rõ không tính', () => {
    state.cost = cost({
      missing_count: 1, is_complete: false,
      lines: [
        line({ status: 'missing', amount: null, price: null, reason: 'Giá tính theo Bao, không đổi được sang Kg' }),
        line({ line_id: 2, status: 'excluded', amount: null, price: null, reason: 'Khách lo, không tính tiền' }),
      ],
    })
    show()
    expect(screen.getByText('Chưa có giá')).toBeInTheDocument()
    expect(screen.getByText('Giá tính theo Bao, không đổi được sang Kg')).toBeInTheDocument()
    expect(screen.getByText('Khách lo')).toBeInTheDocument()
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

  it('không có quyền sửa thì không có nút nhập phí', () => {
    show(false)
    expect(screen.queryByRole('button', { name: /phí/ })).toBeNull()
  })
})
