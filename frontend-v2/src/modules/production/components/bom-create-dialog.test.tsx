import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomCreateDialog } from './bom-create-dialog'

const state = vi.hoisted(() => ({ create: vi.fn(), navigate: vi.fn(), error: vi.fn(), labels: undefined as unknown }))
vi.mock('react-router-dom', async (orig) => ({ ...(await orig<Record<string, unknown>>()), useNavigate: () => state.navigate }))
vi.mock('../api/bom-api', () => ({ bomApi: { create: (...a: unknown[]) => state.create(...a) } }))
vi.mock('../hooks/use-boms', () => ({
  useProductBoms: (id: number, o: { enabled: boolean }) => ({ data: o.enabled && id === 9 ? { items: [{ code: 'TP9_01', carton_qty: 24, base_unit_name: 'Chai' }] } : undefined }),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../hooks/use-bom-label-check', () => ({ useBomLabelCheck: () => ({ data: state.labels }) }))
vi.mock('./bom-component-picker', () => ({
  BomComponentPicker: ({ onPick }: { onPick: (p: unknown) => void }) => <button type="button" onClick={() => onPick({ id: 9, code: 'TP9', name: 'Thành phẩm 9', unit: 'Chai' })}>chọn TP9</button>,
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m) } }))
vi.mock('../hooks/use-bom-ref-options', () => ({
  useBomRefOptions: () => ({ unitOptions: [], processorOptions: [], companyOptions: [], canUnits: true, canProcessors: true, canCompanies: true }),
}))

const renderDialog = (props: Partial<Parameters<typeof BomCreateDialog>[0]> = {}) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <BomCreateDialog productId={7} productLabel="X · Sản phẩm X" open onOpenChange={vi.fn()} {...props} />
      </MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.create.mockReset()
  state.navigate.mockReset()
  state.error.mockReset()
  state.labels = undefined
})

describe('BomCreateDialog', () => {
  it('warns which label name the new bom must carry when other boms already have one', () => {
    state.labels = { expected_names: ['Nhãn Alpha'], expected_bom_code: 'BDM_X_09', matching_bom_codes: ['BDM_X_09'], items: [] }
    renderDialog()
    expect(screen.getByText(/cùng tên với bản BDM_X_09: Nhãn Alpha/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Lập bản' })).toBeEnabled()
  })

  it('creates an internal common draft and opens the new bom in edit mode', async () => {
    state.create.mockResolvedValue({ id: 42 })
    renderDialog()
    fireEvent.change(screen.getByLabelText('Quy cách thùng'), { target: { value: '24' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lập bản' }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/boms/42?edit=1'))
    expect(state.create).toHaveBeenCalledWith({ product_id: 7, code: undefined, processor_id: null, purpose: 1, company_id: null, carton_qty: 24 })
  })

  it('keeps only digits in the carton field (letters, signs, exponent) and caps its length', () => {
    renderDialog()
    const input = screen.getByLabelText('Quy cách thùng') as HTMLInputElement
    fireEvent.change(input, { target: { value: '-1e5abc' } })
    expect(input.value).toBe('15')
  })

  it('says what the carton number counts, in the unit of the product', () => {
    renderDialog({ unitName: 'Chai' })
    expect(screen.getByText('1 thùng xếp mấy Chai? Chưa biết thì để trống.')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Quy cách thùng'), { target: { value: '40' } })
    expect(screen.getByText('1 thùng xếp 40 Chai.')).toBeInTheDocument()
  })

  it('offers the carton number of the latest version but never fills it by itself', async () => {
    state.create.mockResolvedValue({ id: 1 })
    renderDialog({ unitName: 'Chai', cartonReference: { code: 'X_01', qty: 40 } })
    expect(screen.getByLabelText('Quy cách thùng')).toHaveValue('')
    fireEvent.click(screen.getByRole('button', { name: 'Dùng 40 như bản X_01' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lập bản' }))
    await waitFor(() => expect(state.create).toHaveBeenCalledWith(expect.objectContaining({ carton_qty: 40 })))
  })

  it('without a fixed product it asks for one first, then uses its unit and its last carton number', async () => {
    state.create.mockResolvedValue({ id: 42 })
    renderDialog({ productId: undefined, productLabel: undefined })
    expect(screen.getByRole('button', { name: 'Lập bản' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'chọn TP9' }))
    expect(screen.getByText('1 thùng xếp mấy Chai? Chưa biết thì để trống.')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Dùng 24 như bản TP9_01' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lập bản' }))
    await waitFor(() => expect(state.create).toHaveBeenCalledWith(expect.objectContaining({ product_id: 9, carton_qty: 24 })))
  })

  it('double-clicking Lập bản creates exactly one bom', async () => {
    state.create.mockResolvedValue({ id: 1 })
    renderDialog()
    const button = screen.getByRole('button', { name: 'Lập bản' })
    for (let i = 0; i < 5; i++) fireEvent.click(button)
    await waitFor(() => expect(state.navigate).toHaveBeenCalled())
    expect(state.create).toHaveBeenCalledTimes(1)
  })

  it('shows the server sentence and does not navigate when creation fails (duplicate code)', async () => {
    state.create.mockRejectedValue({ response: { status: 400, data: { message: 'Mã định mức đã có', error: { message: 'Mã định mức đã có' } } } })
    renderDialog()
    fireEvent.click(screen.getByRole('button', { name: 'Lập bản' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Mã định mức đã có'))
    expect(state.navigate).not.toHaveBeenCalled()
  })
})
