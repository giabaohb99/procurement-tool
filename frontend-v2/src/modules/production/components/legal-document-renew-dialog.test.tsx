import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { makeDoc, makeRecord } from '../utils/legal-test-fixtures'
import { LegalDocumentFormDialog } from './legal-document-form-dialog'
import { LegalDocumentRenewDialog } from './legal-document-renew-dialog'

const state = vi.hoisted(() => ({ create: vi.fn(), update: vi.fn(), error: vi.fn(), success: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: { createDocument: (...a: unknown[]) => state.create(...a), updateDocument: (...a: unknown[]) => state.update(...a) },
}))
vi.mock('sonner', () => ({ toast: { success: (m: string) => state.success(m), error: (m: string) => state.error(m), warning: vi.fn() } }))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({
  DocumentAttachmentsCard: (p: { entity: string; entityId: number; canManage: boolean }) => <div>quét {p.entity} #{p.entityId} {p.canManage ? 'ghi' : 'xem'}</div>,
}))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({ brandOptions: [], companyOptions: [], canBrands: true, canCompanies: true }),
  useLegalProcessorOptions: () => ({ options: [], isError: false }),
}))

const wrap = (node: React.ReactNode) => render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
const old = makeDoc({ id: 7, legal_record_id: 10, doc_type: 2, doc_type_label: 'Giấy đăng ký, lưu hành', doc_no: 'GCN-9', supplier_id: 4, supplier_name: 'Nơi A' })

beforeEach(() => {
  state.create.mockReset()
  state.update.mockReset()
  state.error.mockReset()
  state.success.mockReset()
})

describe('LegalDocumentRenewDialog', () => {
  it('sends replaces_id once, keeps the old type and processor, then moves to the scan step for the NEW paper', async () => {
    state.create.mockResolvedValue(makeDoc({ id: 99, doc_no: 'GCN-10' }))
    const onClose = vi.fn()
    wrap(<LegalDocumentRenewDialog old={old} onClose={onClose} />)
    fireEvent.change(screen.getByLabelText('Số giấy'), { target: { value: 'GCN-10' } })
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    fireEvent.click(screen.getByRole('button', { name: /Lưu giấy mới, ngưng giấy cũ/ }))
    expect(await screen.findByText('quét legal_document #99 ghi')).toBeInTheDocument()
    expect(state.create).toHaveBeenCalledWith(10, expect.objectContaining({ doc_type: 2, doc_no: 'GCN-10', supplier_id: 4, replaces_id: 7 }))
    expect(onClose).not.toHaveBeenCalled()
    fireEvent.click(screen.getByRole('button', { name: 'Xong' }))
    expect(onClose).toHaveBeenCalled()
  })

  it('refuses a renewal with no expiry date and no Vô hạn (the old paper would stop and the record lose its warning)', async () => {
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /Lưu giấy mới/ }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith(expect.stringMatching(/Gia hạn phải có ngày hết hạn hoặc bật Vô hạn/)))
    expect(state.create).not.toHaveBeenCalled()
  })

  it('a renewal with Vô hạn ticked is accepted without a date', async () => {
    state.create.mockResolvedValue(makeDoc({ id: 98 }))
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    fireEvent.click(screen.getByRole('button', { name: /Lưu giấy mới/ }))
    await screen.findByText(/quét legal_document #98/)
    expect(state.create.mock.calls[0][1]).toMatchObject({ is_perpetual: true, valid_to: null, replaces_id: 7 })
  })

  it('says in the box that saving stops the old paper right away (explicit confirmation sentence)', () => {
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    expect(screen.getByText(/giấy cũ .* chuyển sang/)).toBeInTheDocument()
  })

  it('does not let the type change on renewal', () => {
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    expect(screen.getByRole('combobox', { name: 'Loại giấy' })).toBeDisabled()
  })

  it('double-click saves exactly one renewal (the second paper would otherwise stop a paper that is already stopped)', async () => {
    state.create.mockResolvedValue(makeDoc({ id: 99 }))
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    const button = screen.getByRole('button', { name: /Lưu giấy mới/ })
    for (let i = 0; i < 5; i++) fireEvent.click(button)
    await screen.findByText(/quét legal_document/)
    expect(state.create).toHaveBeenCalledTimes(1)
  })

  it('renewing the same paper a second time shows the server sentence verbatim and stays on step 1', async () => {
    state.create.mockRejectedValue({ response: { status: 400, data: { message: 'Giấy được gia hạn đã ngưng dùng', error: { message: 'Giấy được gia hạn đã ngưng dùng' } } } })
    wrap(<LegalDocumentRenewDialog old={old} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    fireEvent.click(screen.getByRole('button', { name: /Lưu giấy mới/ }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Giấy được gia hạn đã ngưng dùng'))
    expect(screen.getByRole('button', { name: /Lưu giấy mới/ })).toBeInTheDocument()
    expect(screen.queryByText(/quét legal_document/)).not.toBeInTheDocument()
  })
})

describe('LegalDocumentFormDialog', () => {
  const record = makeRecord()

  it('Vô hạn disables the Đến box and the saved body carries valid_to null', async () => {
    state.create.mockResolvedValue(makeDoc({ id: 3 }))
    wrap(<LegalDocumentFormDialog record={record} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    expect(screen.getByText('Vô hạn', { selector: 'button *, button' })).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Thêm giấy' }))
    await waitFor(() => expect(state.create).toHaveBeenCalled())
    expect(state.create.mock.calls[0][1]).toMatchObject({ is_perpetual: true, valid_to: null })
  })

  it('blocks an over-long paper number (101 chars, pasted past maxLength) before calling the server', async () => {
    wrap(<LegalDocumentFormDialog record={record} onClose={vi.fn()} />)
    fireEvent.change(screen.getByLabelText('Số giấy'), { target: { value: 'x'.repeat(101) } })
    fireEvent.click(screen.getByRole('button', { name: 'Thêm giấy' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Số giấy tối đa 100 ký tự'))
    expect(state.create).not.toHaveBeenCalled()
  })

  it('edit sends only what changed and nothing when nothing changed', async () => {
    const onClose = vi.fn()
    wrap(<LegalDocumentFormDialog record={record} document={makeDoc()} onClose={onClose} />)
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(state.update).not.toHaveBeenCalled()
  })

  it('edit: toggling Vô hạn on a dated paper PATCHes valid_to null explicitly', async () => {
    state.update.mockResolvedValue(makeDoc())
    wrap(<LegalDocumentFormDialog record={record} document={makeDoc()} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('switch', { name: /Vô hạn/ }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.update).toHaveBeenCalledWith(1, { is_perpetual: true, valid_to: null }))
  })

  it('shows the server sentence for a duplicate or bad date and keeps the dialog open', async () => {
    state.create.mockRejectedValue({ response: { status: 400, data: { message: 'Ngày hết hạn không được trước ngày bắt đầu hiệu lực', error: { message: 'Ngày hết hạn không được trước ngày bắt đầu hiệu lực' } } } })
    const onClose = vi.fn()
    wrap(<LegalDocumentFormDialog record={record} onClose={onClose} />)
    fireEvent.click(screen.getByRole('button', { name: 'Thêm giấy' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Ngày hết hạn không được trước ngày bắt đầu hiệu lực'))
    expect(onClose).not.toHaveBeenCalled()
  })
})
