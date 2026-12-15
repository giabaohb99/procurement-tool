import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { LegalProductLinkDialog } from './legal-product-link-dialog'
import { LegalRefPicker } from './legal-ref-picker'

const state = vi.hoisted(() => ({ link: vi.fn(), found: [] as unknown[], error: vi.fn(), warning: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../api/legal-api', () => ({ legalApi: { linkProducts: (...a: unknown[]) => state.link(...a) } }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m), warning: (m: string) => state.warning(m) } }))
vi.mock('../hooks/use-bom-component-search', () => ({ useBomComponentSearch: () => ({ products: state.found, isFetching: false, isError: false }) }))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({ brandOptions: [{ value: '3', label: 'Thương hiệu 3' }, { value: '4', label: 'Thương hiệu 4' }], companyOptions: [], canBrands: true, canCompanies: true }),
  useLegalProcessorOptions: () => ({ options: [], isError: false }),
}))

const wrap = (node: React.ReactNode) => render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)

beforeEach(() => {
  state.link.mockReset()
  state.error.mockReset()
  state.warning.mockReset()
  state.found = [{ id: 1, code: 'A1', name: 'Mã một' }, { id: 2, code: 'A2', name: 'Mã hai' }]
})

describe('LegalProductLinkDialog', () => {
  it('links the ticked products in ONE call and reports the server warning (name is stopped)', async () => {
    state.link.mockResolvedValue({ changed: 2, unchanged: 0, warning: 'Tên pháp lý "X" đang ngưng dùng, vẫn gắn được' })
    const onClose = vi.fn()
    wrap(<LegalProductLinkDialog legalNameId={5} legalName="Tên X" onClose={onClose} />)
    fireEvent.change(screen.getByLabelText('Tìm mã'), { target: { value: 'A' + '1' } })
    fireEvent.click(screen.getByRole('checkbox', { name: 'Chọn A1 · Mã một' }))
    fireEvent.click(screen.getByRole('checkbox', { name: 'Chọn A2 · Mã hai' }))
    const button = screen.getByRole('button', { name: 'Gắn 2 mã' })
    for (let i = 0; i < 4; i++) fireEvent.click(button)
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(state.link).toHaveBeenCalledTimes(1)
    expect(state.link).toHaveBeenCalledWith([1, 2], 5)
    expect(state.warning).toHaveBeenCalledWith('Tên pháp lý "X" đang ngưng dùng, vẫn gắn được')
  })

  it('nothing ticked means the button is disabled and no request goes out', () => {
    wrap(<LegalProductLinkDialog legalNameId={5} legalName="Tên X" onClose={vi.fn()} />)
    expect(screen.getByRole('button', { name: 'Gắn 0 mã' })).toBeDisabled()
  })

  it('untick removes the chip; a server 400 stays on screen verbatim', async () => {
    state.link.mockRejectedValue({ response: { status: 400, data: { message: 'Mã hoặc tên pháp lý vừa bị xóa, hãy tải lại rồi thử lại', error: { message: 'Mã hoặc tên pháp lý vừa bị xóa, hãy tải lại rồi thử lại' } } } })
    const onClose = vi.fn()
    wrap(<LegalProductLinkDialog legalNameId={5} legalName="Tên X" onClose={onClose} />)
    fireEvent.click(screen.getByRole('checkbox', { name: 'Chọn A1 · Mã một' }))
    fireEvent.click(screen.getByRole('button', { name: 'Gắn 1 mã' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Mã hoặc tên pháp lý vừa bị xóa, hãy tải lại rồi thử lại'))
    expect(onClose).not.toHaveBeenCalled()
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ A1 · Mã một' }))
    expect(screen.getByRole('button', { name: 'Gắn 0 mã' })).toBeDisabled()
  })
})

describe('LegalRefPicker', () => {
  it('picking the value that is ALREADY selected does nothing (it used to wipe the target, review 1b B2)', () => {
    const onPick = vi.fn()
    wrap(<LegalRefPicker kind="brand" value={3} currentLabel="Thương hiệu 3" onPick={onPick} ariaLabel="Thương hiệu" />)
    fireEvent.click(screen.getByRole('combobox', { name: 'Thương hiệu' }))
    //  Dòng đang chọn có ở cả nút ô chọn lẫn danh sách; bấm vào dòng trong danh sách (phần tử cuối).
    expect(screen.getAllByText('Thương hiệu 3').length).toBeGreaterThan(1)
    fireEvent.click(screen.getAllByText('Thương hiệu 3').at(-1) as HTMLElement)
    expect(onPick).not.toHaveBeenCalled()
  })

  it('picking another value reports its id and label; the current one stays in the list even when missing from the options', () => {
    const onPick = vi.fn()
    wrap(<LegalRefPicker kind="brand" value={99} currentLabel="Thương hiệu cũ" onPick={onPick} ariaLabel="Thương hiệu" />)
    fireEvent.click(screen.getByRole('combobox', { name: 'Thương hiệu' }))
    expect(screen.getAllByText('Thương hiệu cũ').length).toBeGreaterThan(1)
    fireEvent.click(screen.getByText('Thương hiệu 4'))
    expect(onPick).toHaveBeenCalledWith(4, 'Thương hiệu 4')
  })
})
