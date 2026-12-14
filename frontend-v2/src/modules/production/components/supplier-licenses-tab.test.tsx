import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { SupplierLicense } from '../types/processor'
import type { Supplier } from '../types/supplier'
import { showLicensesTab } from '../utils/processor-documents'
import { SupplierLicensesTab } from './supplier-licenses-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  licenses: [] as unknown[],
  update: vi.fn(),
  renew: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({
  DocumentAttachmentsCard: () => <div>Tệp quét</div>,
}))
vi.mock('../hooks/use-processor-docs', () => {
  const mutation = (fn: () => ReturnType<typeof vi.fn>) => ({
    get mutate() {
      return fn()
    },
    isPending: false,
  })
  return {
    useSupplierLicenses: () => ({ data: state.licenses, isLoading: false, isError: false, refetch: vi.fn() }),
    useProcessorCheck: () => ({ data: { level: 'warn', items: [{ group: 'license', level: 'warn', code: 'x', message: 'Giấy sắp hết hạn' }] } }),
    useLicenseMutations: () => ({
      create: mutation(() => vi.fn()),
      update: mutation(() => state.update),
      renew: mutation(() => state.renew),
      deactivate: mutation(() => vi.fn()),
      remove: mutation(() => vi.fn()),
    }),
  }
})

const lic = (patch: Partial<SupplierLicense> = {}): SupplierLicense => ({
  id: 11,
  supplier_id: 3,
  license_type: 2,
  license_type_label: 'Giấy chứng nhận đủ điều kiện sản xuất phân bón',
  display_name: 'Giấy chứng nhận đủ điều kiện sản xuất phân bón',
  license_name: '',
  license_no: 'GP-77',
  issuer: 'Cục BVTV',
  issued_date: '2024-01-01',
  valid_to: '2026-12-01',
  is_perpetual: false,
  is_renewing: false,
  renewal_note: '',
  replaces_id: null,
  replaced_by_id: null,
  replaced_by_no: '',
  note: '',
  is_active: true,
  expiry_state: 5,
  expiry_label: 'Hết hạn',
  days_left: -13,
  days_text: 'đã quá 13 ngày',
  file_count: 2,
  ...patch,
})

const supplier = { id: 3, code: 'NGC', name: 'Nơi gia công A', is_processor: true } as Supplier

function renderTab() {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <SupplierLicensesTab supplier={supplier} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('showLicensesTab', () => {
  const canRead = (e: string, a: string) => e === 'supplier_license' && a === 'read'
  it('shows only for processors or suppliers that already have papers, and only with supplier_license.read', () => {
    expect(showLicensesTab({ ...supplier, is_processor: false, license_count: 0 }, canRead)).toBe(false)
    expect(showLicensesTab({ ...supplier, is_processor: false, license_count: 1 }, canRead)).toBe(true)
    expect(showLicensesTab(supplier, canRead)).toBe(true)
    expect(showLicensesTab(supplier, () => false)).toBe(false)
  })
})

describe('SupplierLicensesTab', () => {
  beforeEach(() => {
    state.perms = new Set(['supplier_license.read'])
    state.licenses = [lic()]
    state.update = vi.fn()
    state.renew = vi.fn()
  })

  it('shows the status strip and a table without any button column', () => {
    renderTab()
    expect(screen.getByText('Giấy sắp hết hạn')).toBeInTheDocument()
    const row = screen.getByText('GP-77').closest('tr') as HTMLElement
    expect(within(row).queryByRole('button')).toBeNull()
    expect(screen.queryByText('Thao tác')).toBeNull()
    expect(screen.getByText('đã quá 13 ngày')).toBeInTheDocument()
  })

  it('opens the detail panel on row click; read-only without supplier_license.write', () => {
    renderTab()
    fireEvent.click(screen.getByText('GP-77'))
    expect(screen.getByText('Chi tiết giấy phép')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Gia hạn' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Sửa' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Thêm giấy phép' })).toBeNull()
  })

  it('mark-renewing sends only the flag and the note', () => {
    state.perms.add('supplier_license.write')
    renderTab()
    fireEvent.click(screen.getByText('GP-77'))
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu đang gia hạn' }))
    fireEvent.change(screen.getByLabelText('Ghi chú gia hạn'), { target: { value: 'đã nộp hồ sơ' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(state.update).toHaveBeenCalledWith(
      { id: 11, body: { is_renewing: true, renewal_note: 'đã nộp hồ sơ' } },
      expect.anything(),
    )
  })

  it('renew sends a new paper with type and issuer kept and number empty', () => {
    state.perms.add('supplier_license.write')
    renderTab()
    fireEvent.click(screen.getByText('GP-77'))
    fireEvent.click(screen.getByRole('button', { name: 'Gia hạn' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu giấy mới' }))
    expect(state.renew).toHaveBeenCalledWith(
      { id: 11, body: expect.objectContaining({ license_type: 2, issuer: 'Cục BVTV', license_no: '', valid_to: null }) },
      expect.anything(),
    )
  })

  it('a replaced paper opens read-only even with write permission', () => {
    state.perms.add('supplier_license.write')
    state.licenses = [lic({ is_active: false, replaced_by_id: 12, replaced_by_no: 'GP-78' })]
    renderTab()
    fireEvent.click(screen.getByText('GP-77'))
    expect(screen.getAllByText(/GP-78/).length).toBeGreaterThan(0)
    expect(screen.queryByRole('button', { name: 'Gia hạn' })).toBeNull()
  })
})
