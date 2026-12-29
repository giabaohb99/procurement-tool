import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail, BomLine } from '../types/bom'
import type * as CoreApi from '@/core/api'
import { BomFormulaView } from './bom-formula-view'

const mocks = vi.hoisted(() => ({ get: vi.fn(), canRead: true }))
vi.mock('@/core/api', async (original) => ({ ...(await original<typeof CoreApi>()), apiGet: mocks.get }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => mocks.canRead }) }))

const line = (id: number, patch: Partial<BomLine> = {}) =>
  ({
    id, line_no: id, line_role: 9, line_role_label: 'Nguyên liệu', component_id: id, component_code: `NL-${id}`, component_name: `Chất ${id}`,
    component_text: '', component_bom_id: null, qty: '0.5', qty_basis: 1, unit_name: 'Kg', loss_pct: '0', supplied_by: 1,
    supplied_by_label: 'Bên mình', same_as_product_id: null, note: '', ...patch,
  }) as BomLine
const bom = (id: number, lines: BomLine[], patch: Partial<BomDetail> = {}) =>
  ({
    id, code: `BDM_${id}`, product_name: `Sản phẩm ${id}`, status: 3, is_default: true, processor_id: null, purpose: 1, company_id: null,
    replaces_bom_id: null, base_qty: '1', base_unit_name: 'Chai', lines, warnings: [], ...patch,
  }) as BomDetail

const core = line(7, { line_role: 8, line_role_label: 'Ruột (bán thành phẩm)', component_name: 'Ruột dầu gội' })
const root = bom(1, [line(1), core])
const child = bom(70, [line(71, { component_name: 'Nước' })], { base_qty: '100', base_unit_name: 'Kg' })

const show = (value: BomDetail = root) =>
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter><BomFormulaView bom={value} /></MemoryRouter></QueryClientProvider>)
const opener = () => screen.queryByRole('button', { name: 'Công thức của Ruột dầu gội' })

const serve = (items: BomDetail[]) =>
  mocks.get.mockImplementation((url: string) => (url === '/api/boms' ? Promise.resolve({ total: items.length, items }) : Promise.resolve(child)))

describe('BomFormulaView', () => {
  beforeEach(() => {
    mocks.get.mockReset()
    mocks.canRead = true
  })

  it('shows the product as the root and stays quiet about zero loss and our own supply', () => {
    show()
    expect(screen.getByText('1 Chai')).toBeInTheDocument()
    expect(screen.getByText('Sản phẩm 1')).toBeInTheDocument()
    expect(screen.getAllByText('0,5 Kg')).toHaveLength(2)
    expect(screen.queryByText(/hao |%/)).toBeNull()
    expect(screen.queryByText(/^cho /)).toBeNull()
    expect(screen.queryByText(/Bên mình/)).toBeNull()
  })

  it('shows loss, other supplier, missing code and the line warning', () => {
    show(bom(1, [
      line(1, { loss_pct: '2.50', supplied_by: 2, supplied_by_label: 'Khách' }),
      line(2, { component_id: null, component_code: '', component_name: '', component_text: 'Nhãn tạm' }),
    ], { warnings: [{ code: 'x', message: 'thiếu', line_no: 2 }] }))
    expect(screen.getByText('Khách')).toBeInTheDocument()
    expect(screen.getByText('2,5%')).toBeInTheDocument()
    expect(screen.getByText('Khách lo · hao 2,5%')).toBeInTheDocument()
    expect(screen.getByText('Nhãn tạm')).toBeInTheDocument()
    expect(screen.getByText(/Chưa có mã/)).toBeInTheDocument()
    expect(screen.getByLabelText('Dòng 2 có cảnh báo')).toBeInTheDocument()
    expect(screen.queryByLabelText('Dòng 1 có cảnh báo')).toBeNull()
  })

  it('reads the inner formula only after the user opens it', async () => {
    serve([child])
    show()
    //  Đọc chi tiết một bản có ghi dấu ai đã xem: chưa bấm thì không được gọi gì.
    expect(mocks.get).not.toHaveBeenCalled()
    await userEvent.click(opener() as HTMLElement)
    expect(await screen.findByText('Nước')).toBeInTheDocument()
    expect(screen.getByText('cho 100 Kg')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'BDM_70' })).toBeInTheDocument()
    expect(mocks.get.mock.calls.map((c) => c[0])).toEqual(['/api/boms', '/api/boms/70'])
    await userEvent.click(opener() as HTMLElement)
    expect(screen.queryByText('Nước')).toBeNull()
  })

  it('drops the opener when the component has no usable version, without reading any formula', async () => {
    serve([])
    show()
    await userEvent.click(opener() as HTMLElement)
    expect(await screen.findByText(/chưa có định mức phù hợp/)).toBeInTheDocument()
    expect(opener()).toBeNull()
    expect(mocks.get).toHaveBeenCalledTimes(1)
  })

  it('says so quietly when reading fails, and retries on reopening', async () => {
    mocks.get.mockRejectedValue(new Error('403'))
    show()
    await userEvent.click(opener() as HTMLElement)
    expect(await screen.findByText('Không mở được công thức này.')).toBeInTheDocument()
    serve([child])
    await userEvent.click(opener() as HTMLElement)
    await userEvent.click(opener() as HTMLElement)
    expect(await screen.findByText('Nước')).toBeInTheDocument()
  })

  it('offers no opener without permission to read formulas', () => {
    mocks.canRead = false
    show()
    expect(opener()).toBeNull()
  })
})
