import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { FinishedBom } from '../types/finished-bom'
import type { Product } from '../types/product'
import type { ProductPackaging } from '../types/product-related'
import { ProductFinishedBomBlock } from './product-finished-bom-block'

const can = vi.fn()
const saveMutate = vi.fn()
const approveMutate = vi.fn()
let bom: FinishedBom
let packaging: ProductPackaging | undefined

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can }) }))
vi.mock('../hooks/use-finished-bom', () => ({
  useFinishedBom: () => ({ data: bom, isLoading: false, isError: false }),
  useSaveFinishedBom: () => ({ mutate: saveMutate, isPending: false }),
  useApproveFinishedBom: () => ({ mutate: approveMutate, isPending: false }),
}))
vi.mock('../hooks/use-product-related', () => ({
  useProductPackaging: () => ({ data: packaging, isError: false }),
}))
vi.mock('./material-code-select', () => ({
  MaterialCodeSelect: ({ value }: { value: string }) => <span>{value}</span>,
}))

const product = { id: 7, code: 'HH0001' } as unknown as Product
const line = (code: string, qty: number | null, role = 4) => ({
  material_code: code, material_name: `Tên ${code}`, material_id: 1, role, role_label: 'Nhãn / túi in',
  qty_per_unit: qty, unit: 'Cái', supply_source: 1, supply_source_label: 'Công ty cấp', note: '',
})
const renderBlock = () =>
  render(
    <MemoryRouter>
      <ProductFinishedBomBlock product={product} />
    </MemoryRouter>,
  )

describe('ProductFinishedBomBlock', () => {
  beforeEach(() => {
    can.mockReset()
    saveMutate.mockReset()
    approveMutate.mockReset()
    packaging = undefined
    bom = { exists: false, suggested: true, status: 0, status_label: '', note: '', approved_by_name: '',
            approved_at: null, updated_at: null, lines: [line('NTN0001', 1), line('THC0228', 0.0025, 6)] }
  })

  it('chưa lập: hiện gợi ý dạng phân số, có nút Lập định mức khi có quyền sửa, không có nút Duyệt', () => {
    can.mockImplementation((_e: string, a: string) => a === 'write' || a === 'approve')
    renderBlock()
    expect(screen.getByText(/đang hiện gợi ý, chưa lưu/)).toBeInTheDocument()
    expect(screen.getByText('1/400 Cái')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Lập định mức/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Duyệt/ })).toBeNull()
  })

  it('chỉ có quyền xem: không có nút sửa / duyệt', () => {
    can.mockReturnValue(false)
    bom = { ...bom, exists: true, suggested: false, status: 1 }
    renderBlock()
    expect(screen.queryByRole('button', { name: /định mức/ })).toBeNull()
    expect(screen.queryByRole('button', { name: /Duyệt/ })).toBeNull()
  })

  it('bản nháp + quyền duyệt: bấm đúp Duyệt chỉ gửi một lần', () => {
    can.mockReturnValue(true)
    bom = { ...bom, exists: true, suggested: false, status: 1 }
    renderBlock()
    const btn = screen.getByRole('button', { name: /Duyệt/ })
    fireEvent.click(btn)
    fireEvent.click(btn)
    expect(approveMutate).toHaveBeenCalledTimes(1)
  })

  it('lưu khi còn dòng gợi ý chưa có số dùng: báo lỗi, không gửi', () => {
    can.mockReturnValue(true)
    bom = { ...bom, lines: [line('BTPR0001', null, 1)] }
    renderBlock()
    fireEvent.click(screen.getByRole('button', { name: /Lập định mức/ }))
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    expect(screen.getByText(/Dòng 1: số dùng cho 1 thành phẩm phải là số lớn hơn 0/)).toBeInTheDocument()
    expect(saveMutate).not.toHaveBeenCalled()
    fireEvent.change(screen.getByLabelText('Số dùng dòng 1'), { target: { value: '0,015' } })
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    expect(saveMutate).toHaveBeenCalledTimes(1)
    expect(saveMutate.mock.calls[0][0].lines[0]).toMatchObject({ material_code: 'BTPR0001', qty_per_unit: '0.015' })
  })

  it('gộp phần bao bì: quy cách thùng, thuộc tính vật tư, số lệch và vật tư liên kết chưa có trong định mức', () => {
    can.mockReturnValue(false)
    const card = (code: string, qty: number) => ({
      product_id: 1, code, name: `Tên ${code}`, unit: 'Cái', code_type_name: 'Nhãn', thumbnail_url: '',
      specs: [`Cao ${code}`], role: 3, role_label: 'Nhãn', qty_per_unit: qty,
    })
    packaging = { has_bom: true, bom_id: 1, carton_qty: 400, linked: [], used_in: [],
                  parts: [card('NTN0001', 1), card('THC0228', 0.005), card('NDT0001', 1)] }
    renderBlock()
    expect(screen.getByText('400 / thùng')).toBeInTheDocument()
    expect(screen.getByText('Cao NTN0001')).toBeInTheDocument()
    expect(screen.getByText(/Định mức bao bì ghi 1\/200/)).toBeInTheDocument()
    expect(screen.getByText('Vật tư liên kết chưa có trong định mức')).toBeInTheDocument()
    expect(screen.getAllByText('NDT0001')).toHaveLength(1)
  })
})
