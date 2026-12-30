import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { createMemoryRouter, Link, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail, BomLine } from '../types/bom'
import { BomEditor } from './bom-editor'

const state = vi.hoisted(() => ({
  updateHeader: vi.fn(),
  saveLines: vi.fn(),
  confirm: vi.fn(),
  mobile: false,
  labels: undefined as unknown,
}))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => state.mobile }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn(), info: vi.fn() } }))
vi.mock('../api/bom-api', () => ({
  bomApi: {
    updateHeader: (...a: unknown[]) => state.updateHeader(...a),
    saveLines: (...a: unknown[]) => state.saveLines(...a),
    list: () => Promise.resolve({ items: [], total: 0 }),
  },
}))
vi.mock('../hooks/use-bom-ref-options', () => ({
  useBomRefOptions: () => ({ unitOptions: [{ value: '3', label: 'kg' }], processorOptions: [], companyOptions: [], canUnits: true, canProcessors: true, canCompanies: true }),
}))
vi.mock('../hooks/use-bom-label-check', () => ({ useBomLabelCheck: () => ({ data: state.labels }) }))
vi.mock('../hooks/use-bom-component-search', () => ({ useBomComponentSearch: () => ({ products: [], isFetching: false, isError: false }) }))

const line = (id: number, patch: Partial<BomLine> = {}): BomLine =>
  ({
    id, bom_id: 1, line_no: id, line_role: 9, line_role_label: 'Nguyên liệu', component_id: 100 + id, component_code: `NL-${id}`, component_name: `Nguyên liệu ${id}`,
    component_text: '', component_bom_id: null, qty: 0.5, qty_basis: 1, qty_basis_label: '', unit_id: 3, unit_name: 'kg', density: null, loss_pct: null,
    supplied_by: 1, supplied_by_label: '', same_as_product_id: null, note: '', ...patch,
  }) as BomLine

const makeBom = (lines: BomLine[] = [line(1), line(2)], patch: Partial<BomDetail> = {}): BomDetail =>
  ({
    id: 1, code: 'BDM_X_01', product_id: 7, product_code: 'X', product_name: 'Sản phẩm X', version_no: 1, replaces_bom_id: null, status: 1, status_label: 'Nháp',
    is_default: false, processor_id: null, processor_name: '', carton_qty: 24, box_qty: 0, base_qty: 1, base_unit_id: 3, base_unit_name: 'kg', density: null,
    purpose: 1, purpose_label: 'Nội bộ', company_id: null, company_name: '', valid_from: null, valid_to: null, note: '', lines, warnings: [],
    lines_signature: 'sig1', updated_by_name: 'Người A', updated_at: '2026-12-15 03:00:00', ...patch,
  }) as BomDetail

const httpError = (status: number, message: string, details?: unknown) => ({ response: { status, data: { success: false, message, error: { message, details } } } })

function setup(bom: BomDetail = makeBom(), reload = vi.fn(() => Promise.resolve<BomDetail | undefined>(undefined))) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const router = createMemoryRouter(
    [
      { path: '/', element: <><BomEditor bom={bom} reload={reload} onExit={vi.fn()} /><Link to="/other">sang trang khác</Link></> },
      { path: '/other', element: <div>trang khác</div> },
    ],
    { initialEntries: ['/'] },
  )
  const view = render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  return { router, reload, view }
}

const qtyInputs = () => screen.getAllByLabelText('Lượng cần') as HTMLInputElement[]
const type = (el: HTMLElement, value: string) => fireEvent.change(el, { target: { value } })
const save = () => fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))

beforeEach(() => {
  state.updateHeader.mockReset()
  state.saveLines.mockReset()
  state.confirm.mockReset()
  state.mobile = false
  state.labels = undefined
  localStorage.clear()
})

describe('BomEditor label check', () => {
  const labels = { expected_names: ['Nhãn Alpha'], expected_bom_code: 'BDM_X_09', matching_bom_codes: ['BDM_X_09'], items: [] }

  it('warns at the label line itself, before saving, and never blocks saving', () => {
    state.labels = labels
    setup(makeBom([line(1), line(2, { line_role: 3, component_name: 'Nhãn Beta' })]))
    const row = screen.getByText(/Nhãn khác tên, phải là: Nhãn Alpha \(bản BDM_X_09\)/).closest('tr')
    expect(row).toHaveTextContent('Nhãn Beta')
    type(qtyInputs()[0], '2')
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeEnabled()
  })

  it('says so above the lines when a bom has no label line', () => {
    state.labels = labels
    setup(makeBom([line(1)]))
    expect(screen.getByText(/chưa có dòng Nhãn, cần có: Nhãn Alpha/)).toBeInTheDocument()
  })
})

describe('BomEditor saving', () => {
  it('ghi lượng cần tính cho cái gì: đơn vị gốc, thùng, và lượng gốc khác 1', () => {
    setup(makeBom([line(1), line(2, { qty_basis: 2 })]))
    expect(screen.getByText('kg / kg')).toBeInTheDocument()
    expect(screen.getByText('kg / thùng')).toBeInTheDocument()
    type(screen.getByLabelText('Lượng gốc'), '100')
    expect(screen.getByText('kg / 100 kg')).toBeInTheDocument()
    expect(screen.getByText('kg / thùng')).toBeInTheDocument()
  })

  it('a revision edits header and lines, with the three scope fields locked', async () => {
    const revision = { replaces_bom_id: 9 }
    state.updateHeader.mockResolvedValue(makeBom([line(1), line(2)], { ...revision, base_qty: 100 }))
    state.saveLines.mockResolvedValue(makeBom([line(1), line(2)], { ...revision, base_qty: 100, lines_signature: 'sig2' }))
    setup(makeBom([line(1), line(2)], revision))
    expect(screen.queryByLabelText('Làm tại')).toBeNull()
    expect(screen.queryByLabelText('Mục đích')).toBeNull()
    type(screen.getByLabelText('Lượng gốc'), '100')
    type(qtyInputs()[0], '0,75')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    expect(state.updateHeader).toHaveBeenCalledWith(1, { base_qty: '100' })
    expect(state.saveLines.mock.calls[0][0]).toBe(1)
  })

  it('lines only: no PATCH, one PUT with the opening signature and exactly 14 keys per line', async () => {
    state.saveLines.mockResolvedValue(makeBom([line(1, { qty: 0.75 }), line(2)], { lines_signature: 'sig2' }))
    setup()
    type(qtyInputs()[0], '0,75')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    const [id, items, signature] = state.saveLines.mock.calls[0]
    expect(id).toBe(1)
    expect(signature).toBe('sig1')
    expect(items).toHaveLength(2)
    expect(Object.keys(items[0])).toHaveLength(14)
    expect(items[0].qty).toBe('0.75')
    expect(state.updateHeader).not.toHaveBeenCalled()
  })

  it('header only: PATCH carries just the changed key and PUT is never called', async () => {
    state.updateHeader.mockResolvedValue(makeBom([line(1), line(2)], { note: 'ghi chú mới' }))
    setup()
    type(screen.getByLabelText('Ghi chú'), 'ghi chú mới')
    save()
    await waitFor(() => expect(state.updateHeader).toHaveBeenCalledTimes(1))
    expect(state.updateHeader).toHaveBeenCalledWith(1, { note: 'ghi chú mới' })
    expect(state.saveLines).not.toHaveBeenCalled()
  })

  it('opening and pressing Lưu without any change makes no call at all', async () => {
    setup()
    save()
    await waitFor(() => expect(screen.getByRole('button', { name: 'Lưu' })).toBeEnabled())
    expect(state.updateHeader).not.toHaveBeenCalled()
    expect(state.saveLines).not.toHaveBeenCalled()
  })

  it('five rapid clicks on Lưu produce a single request (ref lock, not isPending)', async () => {
    let resolve!: (v: BomDetail) => void
    state.saveLines.mockReturnValue(new Promise<BomDetail>((r) => (resolve = r)))
    setup()
    type(qtyInputs()[0], '2')
    const button = screen.getByRole('button', { name: 'Lưu' })
    for (let i = 0; i < 5; i++) fireEvent.click(button)
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    await act(async () => resolve(makeBom([line(1, { qty: 2 }), line(2)], { lines_signature: 'sig2' })))
    expect(state.saveLines).toHaveBeenCalledTimes(1)
  })

  it('after a successful save the next save sends the NEW signature and real ids (no self 409, no duplicate lines)', async () => {
    state.saveLines.mockResolvedValueOnce(makeBom([line(1, { qty: 2 }), line(2)], { lines_signature: 'sig2' }))
    state.saveLines.mockResolvedValueOnce(makeBom([line(1, { qty: 3 }), line(2)], { lines_signature: 'sig3' }))
    setup()
    type(qtyInputs()[0], '2')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    await waitFor(() => expect(screen.getByRole('button', { name: 'Lưu' })).toBeEnabled())
    type(qtyInputs()[0], '3')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(2))
    expect(state.saveLines.mock.calls[1][2]).toBe('sig2')
    expect(state.saveLines.mock.calls[1][1].map((i: { id: number }) => i.id)).toEqual([1, 2])
  })

  it('Lưu is disabled when the loaded bom has no lines_signature (never save blind)', () => {
    setup(makeBom([line(1)], { lines_signature: undefined }))
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeDisabled()
    expect(screen.getByText(/chưa có chữ ký dòng/)).toBeInTheDocument()
  })
})

describe('BomEditor hostile input', () => {
  //  Lỗi thật (rà mã B1): ô sai chỉ hiện chữ đỏ, bản nháp giữ số cũ; sửa ô KHÁC rồi Lưu từng gửi số cũ của ô sai và báo "Đã lưu".
  //  Bài cũ chỉ chạy khi KHÔNG đổi ô nào khác (khi đó Lưu ra "không có thay đổi") nên xanh giả.
  it.each(['1e30', 'abc', '-1', '1,2,3', '1,1234567'])('a wrong number (%s) in one cell plus an edit in another cell blocks Lưu: no request, bar says how many cells are wrong', (bad) => {
    setup()
    type(qtyInputs()[0], bad)
    type(qtyInputs()[1], '2')
    const saveButton = screen.getByRole('button', { name: 'Lưu' })
    expect(saveButton).toBeDisabled()
    expect(screen.getByText(/Còn 1 ô nhập sai/)).toBeInTheDocument()
    fireEvent.click(saveButton)
    expect(state.saveLines).not.toHaveBeenCalled()
    expect(state.updateHeader).not.toHaveBeenCalled()
  })

  it('a wrong number blocks a header-only change too, and Đến ô sai focuses the first wrong cell', () => {
    setup()
    type(screen.getByLabelText('Lượng gốc'), 'abc')
    type(screen.getByLabelText('Ghi chú'), 'đổi ghi chú')
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'Đến ô sai' }))
    expect(document.activeElement).toBe(screen.getByLabelText('Lượng gốc'))
    expect(state.updateHeader).not.toHaveBeenCalled()
  })

  it('fixing the wrong cell (or removing its row) re-enables Lưu and counts several wrong cells', async () => {
    state.saveLines.mockResolvedValue(makeBom([line(1, { qty: 3 }), line(2)], { lines_signature: 'sig2' }))
    setup()
    type(qtyInputs()[0], 'abc')
    type(qtyInputs()[1], 'x')
    expect(screen.getByText(/Còn 2 ô nhập sai/)).toBeInTheDocument()
    type(qtyInputs()[0], '3')
    expect(screen.getByText(/Còn 1 ô nhập sai/)).toBeInTheDocument()
    fireEvent.click(screen.getAllByRole('button', { name: 'Xóa dòng' })[1])
    await waitFor(() => expect(screen.queryByText(/ô nhập sai/)).toBeNull())
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    expect(state.saveLines.mock.calls[0][1]).toHaveLength(1)
    expect(state.saveLines.mock.calls[0][1][0].qty).toBe('3')
  })

  it('"Hủy thay đổi" drops a half-typed wrong number from the cell as well', async () => {
    state.confirm.mockResolvedValue(true)
    setup()
    type(qtyInputs()[0], 'abc')
    type(qtyInputs()[1], '2')
    fireEvent.click(screen.getByRole('button', { name: 'Hủy thay đổi' }))
    await waitFor(() => expect(qtyInputs()[0].value).toBe('0,5'))
    expect(screen.queryByText(/ô nhập sai/)).toBeNull()
  })

  it('a pasted 500-digit number never reaches the server: validation blocks it', async () => {
    setup()
    type(qtyInputs()[0], '9'.repeat(500))
    save()
    await waitFor(() => expect(screen.getAllByText(/lượng quá lớn/).length).toBeGreaterThan(0))
    expect(state.saveLines).not.toHaveBeenCalled()
  })

  it('quantity 0 is not blank: blocked with a clear message', async () => {
    setup()
    type(qtyInputs()[0], '0')
    save()
    await waitFor(() => expect(screen.getAllByText(/lượng phải lớn hơn 0/).length).toBeGreaterThan(0))
    expect(state.saveLines).not.toHaveBeenCalled()
  })

  it('Enter inside a cell does not save and does not submit anything', () => {
    setup()
    type(qtyInputs()[0], '2')
    fireEvent.keyDown(qtyInputs()[0], { key: 'Enter' })
    fireEvent.keyDown(screen.getByLabelText('Ghi chú'), { key: 'Enter' })
    expect(state.saveLines).not.toHaveBeenCalled()
    expect(state.updateHeader).not.toHaveBeenCalled()
  })

  it('200 lines: renders, and Thêm dòng is disabled at the cap', { timeout: 60000 }, () => {
    const lines = Array.from({ length: 200 }, (_, i) => line(i + 1))
    const started = performance.now()
    setup(makeBom(lines))
    const elapsed = performance.now() - started
    expect(qtyInputs()).toHaveLength(200)
    expect(screen.getByRole('button', { name: /Thêm dòng/ })).toBeDisabled()
    //  Số đo ghi ở reports/ra-do-200-dong.md; ở đây chỉ chặn hỏng nặng (jsdom chậm hơn trình duyệt).
    expect(elapsed).toBeLessThan(15000)
  })
})

describe('BomEditor server errors', () => {
  it('400 shows the server sentence verbatim and keeps every typed line', async () => {
    state.saveLines.mockRejectedValue(httpError(400, 'Định mức bị vòng lặp: A -> B -> A'))
    setup()
    type(qtyInputs()[1], '7')
    save()
    expect(await screen.findByText(/Định mức bị vòng lặp: A -> B -> A/)).toBeInTheDocument()
    expect(qtyInputs()[1].value).toBe('7')
  })

  it('"Dòng N:" 400 flags that line; 422 loc flags the right line', async () => {
    state.saveLines.mockRejectedValueOnce(httpError(400, 'Dòng 2: mã thành phần không có'))
    setup()
    type(qtyInputs()[0], '1')
    save()
    await screen.findByText(/Dòng 2: mã thành phần không có/)
    expect(screen.getAllByLabelText('Dòng có lỗi')).toHaveLength(1)

    state.saveLines.mockRejectedValueOnce(httpError(422, 'Ô "Lượng" không hợp lệ', [{ loc: ['body', 'items', 0, 'qty'], msg: 'x' }]))
    save()
    await waitFor(() => expect(screen.getByText(/Ô "Lượng" không hợp lệ/)).toBeInTheDocument())
    expect(screen.getAllByLabelText('Dòng có lỗi')).toHaveLength(1)
  })

  it('header saved but lines rejected: says so, keeps lines, and does not PATCH the header again', async () => {
    state.updateHeader.mockResolvedValue(makeBom([line(1), line(2)], { note: 'n' }))
    state.saveLines.mockRejectedValue(httpError(400, 'Dòng 1: thiếu lượng'))
    setup()
    type(screen.getByLabelText('Ghi chú'), 'n')
    type(qtyInputs()[0], '9')
    save()
    expect(await screen.findByText(/Đã lưu đầu phiếu, dòng chưa lưu/)).toBeInTheDocument()
    expect(qtyInputs()[0].value).toBe('9')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(2))
    expect(state.updateHeader).toHaveBeenCalledTimes(1)
  })

  it('409 stale: asks, "Giữ bản đang gõ" keeps the draft and never re-sends over the other person', async () => {
    state.saveLines.mockRejectedValue(httpError(409, 'Nháp này vừa được Người B sửa lúc 10:42 15/12'))
    state.confirm.mockResolvedValue(false)
    const { reload } = setup()
    type(qtyInputs()[0], '5')
    save()
    await waitFor(() => expect(state.confirm).toHaveBeenCalledTimes(1))
    expect(state.confirm.mock.calls[0][0].message).toContain('Nháp này vừa được Người B')
    expect(qtyInputs()[0].value).toBe('5')
    expect(reload).not.toHaveBeenCalled()
    expect(state.saveLines).toHaveBeenCalledTimes(1)
  })

  it('409 stale + "Mở lại bản mới" reloads from the server and drops my edit', async () => {
    state.saveLines.mockRejectedValue(httpError(409, 'Nháp này vừa được Người B sửa lúc 10:42 15/12'))
    state.confirm.mockResolvedValue(true)
    const fresh = makeBom([line(1, { qty: 8 }), line(2), line(3)], { lines_signature: 'sigB' })
    const { reload } = setup(makeBom(), vi.fn(() => Promise.resolve<BomDetail | undefined>(fresh)))
    type(qtyInputs()[0], '5')
    save()
    await waitFor(() => expect(reload).toHaveBeenCalled())
    await waitFor(() => expect(qtyInputs()).toHaveLength(3))
    expect(qtyInputs()[0].value).toBe('8')
  })

  it('409 busy offers Thử lại, which re-sends the same payload', async () => {
    state.saveLines.mockRejectedValueOnce(httpError(409, 'Đang có người khác lưu định mức, thử lại sau ít giây'))
    state.saveLines.mockResolvedValueOnce(makeBom([line(1, { qty: 2 }), line(2)], { lines_signature: 'sig2' }))
    setup()
    type(qtyInputs()[0], '2')
    save()
    fireEvent.click(await screen.findByRole('button', { name: 'Thử lại' }))
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(2))
    expect(state.saveLines.mock.calls[1][1]).toEqual(state.saveLines.mock.calls[0][1])
  })

  it('network loss mid-save: shows a message, keeps the draft, and a later save works', async () => {
    state.saveLines.mockRejectedValueOnce(new Error('Network Error'))
    state.saveLines.mockResolvedValueOnce(makeBom([line(1, { qty: 4 }), line(2)], { lines_signature: 'sig2' }))
    setup()
    type(qtyInputs()[0], '4')
    save()
    expect(await screen.findByText(/Network Error/)).toBeInTheDocument()
    expect(qtyInputs()[0].value).toBe('4')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(2))
  })
})

describe('BomEditor draft stability and leaving', () => {
  it('a refreshed bom prop (query refetch / setQueryData) while dirty does not wipe the typed lines', async () => {
    const client = new QueryClient()
    let push!: (b: BomDetail) => void
    function Harness() {
      const [bom, setBom] = useState(makeBom())
      push = setBom
      return <BomEditor bom={bom} reload={() => Promise.resolve(undefined)} onExit={vi.fn()} />
    }
    const router = createMemoryRouter([{ path: '/', element: <Harness /> }])
    render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
    type(qtyInputs()[0], '6')
    await act(async () => push(makeBom([line(1, { qty: 99 })], { lines_signature: 'refetched', note: 'đổi từ nơi khác' })))
    expect(qtyInputs()).toHaveLength(2)
    expect(qtyInputs()[0].value).toBe('6')
  })

  it('leaving with unsaved changes asks first; "Ở lại" keeps the page and the draft', async () => {
    state.confirm.mockResolvedValue(false)
    const { router } = setup()
    type(qtyInputs()[0], '6')
    fireEvent.click(screen.getByText('sang trang khác'))
    await waitFor(() => expect(state.confirm).toHaveBeenCalled())
    expect(router.state.location.pathname).toBe('/')
    expect(qtyInputs()[0].value).toBe('6')
  })

  it('leaving a clean editor never asks', async () => {
    const { router } = setup()
    fireEvent.click(screen.getByText('sang trang khác'))
    await waitFor(() => expect(router.state.location.pathname).toBe('/other'))
    expect(state.confirm).not.toHaveBeenCalled()
  })
})

describe('BomEditor on mobile (390)', () => {
  it('renders one card per line instead of the table, and a card opens the line dialog', () => {
    state.mobile = true
    setup()
    expect(screen.queryAllByLabelText('Lượng cần')).toHaveLength(0)
    fireEvent.click(screen.getByText(/NL-1 · Nguyên liệu 1/))
    expect(screen.getByRole('dialog')).toBeInTheDocument()
    expect(screen.getAllByLabelText('Lượng cần').length).toBeGreaterThan(0)
  })
})

describe('BomEditor review fixes', () => {
  it('N1: both inputs stay disabled for the whole two-step save (PATCH done, PUT pending)', async () => {
    let resolveLines!: (v: BomDetail) => void
    state.updateHeader.mockResolvedValue(makeBom([line(1), line(2)], { note: 'n' }))
    state.saveLines.mockReturnValue(new Promise<BomDetail>((r) => (resolveLines = r)))
    setup()
    type(screen.getByLabelText('Ghi chú'), 'n')
    type(qtyInputs()[0], '9')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalledTimes(1))
    expect(qtyInputs()[0]).toBeDisabled()
    expect(screen.getByLabelText('Ghi chú')).toBeDisabled()
    await act(async () => resolveLines(makeBom([line(1, { qty: 9 }), line(2)], { note: 'n', lines_signature: 'sig2' })))
    expect(qtyInputs()[0]).toBeEnabled()
  })

  it('N6: a note with trailing spaces is not "unsaved" forever after saving', async () => {
    state.updateHeader.mockResolvedValue(makeBom([line(1), line(2)], { note: 'abc' }))
    setup()
    type(screen.getByLabelText('Ghi chú'), 'abc   ')
    save()
    await waitFor(() => expect(state.updateHeader).toHaveBeenCalledWith(1, { note: 'abc' }))
    await waitFor(() => expect(screen.getByText('Chưa có thay đổi')).toBeInTheDocument())
  })

  it('N2: "Mở lại bản mới" with a failed reload keeps the typed draft and does not pretend it reopened', async () => {
    state.saveLines.mockRejectedValue(httpError(409, 'Nháp này vừa được Người B sửa lúc 10:42 15/12'))
    state.confirm.mockResolvedValue(true)
    const { reload } = setup(makeBom(), vi.fn(() => Promise.resolve<BomDetail | undefined>(undefined)))
    type(qtyInputs()[0], '5')
    save()
    await waitFor(() => expect(reload).toHaveBeenCalled())
    expect(qtyInputs()[0].value).toBe('5')
    expect(screen.getAllByText(/Nháp này vừa được Người B/).length).toBeGreaterThan(0)
  })

  it('N5: a processor / unit missing from the option lists shows its NAME, not the raw id', () => {
    setup(makeBom([line(1, { unit_id: 77, unit_name: 'Thùng cũ' })], { processor_id: 51, processor_name: 'Nơi gia công số 51' }))
    expect(screen.getByRole('combobox', { name: 'Làm tại' })).toHaveTextContent('Nơi gia công số 51')
    expect(screen.getByRole('button', { name: 'Đơn vị' })).toHaveTextContent('Thùng cũ')
  })

  it('N8: heavy cells are plain buttons until touched; hovering or tapping mounts the real control', async () => {
    setup()
    expect(screen.queryAllByRole('combobox', { name: 'Mã thành phần' })).toHaveLength(0)
    expect(screen.getAllByRole('button', { name: 'Mã thành phần' })).toHaveLength(2)
    fireEvent.pointerEnter(screen.getAllByRole('button', { name: 'Mã thành phần' })[0])
    expect(await screen.findAllByRole('combobox', { name: 'Mã thành phần' })).toHaveLength(1)
    //  Cảm ứng: bấm thẳng, không rê chuột trước, vẫn mở được ô thật.
    fireEvent.click(screen.getAllByRole('button', { name: 'Mã thành phần' })[0])
    expect(await screen.findByPlaceholderText(/Tìm mã hoặc tên/)).toBeInTheDocument()
  })

  it("G4: the visible row count is capped so blank rows cannot be added forever", { timeout: 60000 }, () => {
    setup(makeBom(Array.from({ length: 3 }, (_, i) => line(i + 1))))
    const add = screen.getByRole('button', { name: /Thêm dòng/ })
    for (let i = 0; i < 300; i++) if (!(add as HTMLButtonElement).disabled) fireEvent.click(add)
    expect(add).toBeDisabled()
  })

  it('G3: the carton field can be cleared while typing (empty is treated as 0, no forced "0")', () => {
    setup()
    const carton = screen.getByLabelText('Quy cách thùng') as HTMLInputElement
    type(carton, '')
    expect(carton.value).toBe('')
    type(carton, '5')
    expect(carton.value).toBe('5')
  })
})

describe('BomEditor with view-only parts (duoc-CR-933)', () => {
  const locked = line(1, { line_role: 8, component_code: 'BTP-1', component_name: 'Ruột 1', can_edit: false })
  const own = line(2, { line_role: 1, can_edit: true })
  const bom = makeBom([locked, own], { editable_types: ['bom'], content_hidden: true, hidden_parts: ['nguyên liệu, phụ gia'], density: '1.2' })

  it('shows a view-only line as text, without inputs or a delete button', () => {
    setup(bom)
    expect(screen.getByText('BTP-1 · Ruột 1')).toBeInTheDocument()
    expect(qtyInputs()).toHaveLength(1)
    expect(screen.getAllByRole('button', { name: 'Xóa dòng' })).toHaveLength(1)
    expect(screen.getByLabelText('Dòng chỉ xem')).toBeInTheDocument()
    expect(screen.queryByLabelText('Tỷ trọng')).not.toBeInTheDocument()
    expect(screen.getByText('1,2')).toBeInTheDocument()
  })

  it('names the hidden part', () => {
    setup(bom)
    expect(screen.getByText('Bản này còn phần nguyên liệu, phụ gia, bạn chưa được cấp quyền xem.')).toBeInTheDocument()
  })

  it('sends the view-only line back unchanged when another line is edited', async () => {
    state.saveLines.mockResolvedValue(bom)
    setup(bom)
    type(qtyInputs()[0], '3')
    save()
    await waitFor(() => expect(state.saveLines).toHaveBeenCalled())
    const items = state.saveLines.mock.calls[0].flat(3).flatMap((a: unknown) => (a && typeof a === 'object' && 'items' in a ? (a as { items: unknown[] }).items : [a])) as Array<Record<string, unknown>>
    const sent = items.find((i) => i && typeof i === 'object' && i.id === 1)
    expect(sent).toMatchObject({ line_no: 1, line_role: 8, component_id: 101, qty: '0.5' })
    expect(sent).not.toHaveProperty('locked')
  })

  it('has no delete button in the dialog of a view-only line', () => {
    setup(bom)
    fireEvent.click(screen.getAllByRole('button', { name: 'Mở chi tiết dòng' })[0])
    expect(screen.getByText('Dòng này bạn chỉ được xem, chưa được cấp quyền sửa.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Xóa dòng' })).not.toBeInTheDocument()
  })
})
