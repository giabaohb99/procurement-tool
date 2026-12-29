import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes, useNavigate } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { makeDoc, makeName, makeRecord } from '../utils/legal-test-fixtures'
import { LegalNameDetailPage } from './legal-name-detail-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), name: null as unknown, enabledSeen: [] as Array<boolean | undefined>, idsSeen: [] as Array<number | null> }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../hooks/use-legal-names', () => ({
  useLegalName: (id: number | null, enabled?: boolean) => {
    state.idsSeen.push(id)
    state.enabledSeen.push(enabled)
    return { data: enabled === false ? undefined : state.name, isLoading: false, isError: false }
  },
  useLegalNameProducts: () => ({ data: { items: [], total: 0 }, isLoading: false, isError: false, refetch: vi.fn() }),
}))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({ brandOptions: [], companyOptions: [], canBrands: true, canCompanies: true }),
  useLegalProcessorOptions: () => ({ options: [], isError: false }),
}))
vi.mock('./../components/product-history-timeline', () => ({ ProductHistoryTimeline: () => <div>lịch sử</div> }))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({ DocumentAttachmentsCard: () => <div>thẻ bản quét</div> }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn() } }))

function GoTo({ to }: { to: string }) {
  const navigate = useNavigate()
  return <button type="button" onClick={() => void navigate(to)}>đi {to}</button>
}

const renderPage = (path = '/production/legal-names/5') =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[path]}>
        <GoTo to="/production/legal-names/6" />
        <Routes>
          <Route path="/production/legal-names/:id" element={<LegalNameDetailPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.perms = new Set(['legal_name.read'])
  state.name = makeName()
  state.enabledSeen = []
  state.idsSeen = []
})

describe('LegalNameDetailPage', () => {
  it('read-only viewer sees no edit, stop, delete, add or renew button anywhere', () => {
    renderPage()
    for (const label of [/^Sửa$/, /Sửa hồ sơ/, /^Ngưng$/, /^Xóa$/, /Thêm hồ sơ/, /Thêm giấy/, /Sửa các bên/, /Sửa phạm vi/]) {
      expect(screen.queryByRole('button', { name: label })).not.toBeInTheDocument()
    }
    expect(screen.getByText('Tên pháp lý thử')).toBeInTheDocument()
    expect(screen.getByText('UQ-1')).toBeInTheDocument()
  })

  it('without legal_name.read it shows the permission sentence and never asks the server for the name', () => {
    state.perms = new Set(['product.read'])
    renderPage()
    expect(screen.getByText('Bạn chưa được cấp quyền xem tên pháp lý.')).toBeInTheDocument()
    expect(state.enabledSeen.every((e) => e === false)).toBe(true)
  })

  it('writer sees the edit buttons, creator Thêm giấy, deleter Xóa; Thêm hồ sơ only while there is no record', () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write', 'legal_name.create', 'legal_name.delete'])
    const { unmount } = renderPage()
    expect(screen.getByRole('button', { name: /Sửa hồ sơ/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thêm hồ sơ/ })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Thêm giấy/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /^Xóa$/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Sửa phạm vi/ })).toBeInTheDocument()
    unmount()
    state.name = makeName({ records: [] })
    renderPage()
    expect(screen.getByRole('button', { name: /Thêm hồ sơ/ })).toBeInTheDocument()
  })

  it('stopped papers are hidden until the switch is turned on', () => {
    state.name = makeName({ records: [makeRecord({ documents: [makeDoc({ id: 1, doc_no: 'DANG-DUNG' }), makeDoc({ id: 2, doc_no: 'DA-NGUNG', is_active: false })] })] })
    renderPage()
    expect(screen.getByText('DANG-DUNG')).toBeInTheDocument()
    expect(screen.queryByText('DA-NGUNG')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('switch', { name: /Hiện giấy đã ngưng \(1\)/ }))
    expect(screen.getByText('DA-NGUNG')).toBeInTheDocument()
  })

  it('an empty scope says every code with this name may use it, and a record with no paper says so', () => {
    state.name = makeName({ records: [makeRecord({ scopes: [], documents: [] })] })
    renderPage()
    expect(screen.getByText('Mọi mã mang tên này')).toBeInTheDocument()
    expect(screen.getByText('Hồ sơ chưa có giấy tờ nào.')).toBeInTheDocument()
  })

  it('shows #id when an older server sends no names for scope and party targets (BE-9 missing)', () => {
    state.name = makeName({
      records: [makeRecord({
        scopes: [{ id: 1, brand_id: 9, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '' }],
        parties: [{ id: 1, party_role: 1, party_role_label: 'Bên cho thuê, ủy quyền', party_name: '', company_id: 3, supplier_id: null, note: '' }],
      })],
    })
    renderPage()
    expect(screen.getByText('#9')).toBeInTheDocument()
    expect(screen.getByText('#3')).toBeInTheDocument()
  })

  it('splits 200 papers of one record into pages', () => {
    const docs = Array.from({ length: 200 }, (_, i) => makeDoc({ id: i + 1, doc_no: `S-${i + 1}` }))
    state.name = makeName({ records: [makeRecord({ documents: docs })] })
    renderPage()
    expect(screen.getByText('S-1')).toBeInTheDocument()
    expect(screen.queryByText('S-11')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Trang 20' }))
    expect(screen.getByText('S-200')).toBeInTheDocument()
  })

  it('a non-http document link is shown as plain text, never as a clickable href (javascript: from old data)', () => {
    state.name = makeName({ records: [makeRecord({ document_url: 'javascript:alert(1)' })] })
    renderPage()
    expect(screen.getByText('javascript:alert(1)').closest('a')).toBeNull()
  })

  it('changing :id resets an open dialog instead of carrying it to the other name', () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    renderPage()
    fireEvent.click(screen.getByRole('button', { name: /^Sửa$/ }))
    expect(screen.getByRole('heading', { name: 'Sửa tên pháp lý' })).toBeInTheDocument()
    act(() => fireEvent.click(screen.getByRole('button', { name: /đi \/production\/legal-names\/6/, hidden: true })))
    expect(screen.queryByRole('heading', { name: 'Sửa tên pháp lý' })).not.toBeInTheDocument()
    expect(state.idsSeen).toContain(6)
  })

  it('renew: only create shows a greyed entry with the reason, create + write shows the plain one, read-only has none', () => {
    state.perms = new Set(['legal_name.read', 'legal_name.create'])
    const { unmount } = renderPage()
    fireEvent.keyDown(screen.getAllByRole('button', { name: /Thao tác giấy/ })[0], { key: 'Enter' })
    const greyed = screen.getByRole('menuitem', { name: /Gia hạn \(cần thêm quyền sửa/ })
    expect(greyed).toHaveAttribute('aria-disabled', 'true')
    unmount()
    state.perms = new Set(['legal_name.read', 'legal_name.create', 'legal_name.write'])
    const second = renderPage()
    fireEvent.keyDown(screen.getAllByRole('button', { name: /Thao tác giấy/ })[0], { key: 'Enter' })
    expect(screen.getByRole('menuitem', { name: 'Gia hạn' })).not.toHaveAttribute('aria-disabled', 'true')
    second.unmount()
    state.perms = new Set(['legal_name.read'])
    renderPage()
    fireEvent.keyDown(screen.getAllByRole('button', { name: /Thao tác giấy/ })[0], { key: 'Enter' })
    expect(screen.queryByRole('menuitem', { name: /Gia hạn/ })).not.toBeInTheDocument()
  })

  it('an unknown ?tab= falls back to the Hồ sơ tab instead of a blank page', () => {
    renderPage('/production/legal-names/5?tab=bogus')
    expect(screen.getByText('UQ-1')).toBeInTheDocument()
  })

  it('an invoice company the viewer may not read shows a labelled placeholder, not a bare id', () => {
    state.name = makeName({ records: [makeRecord({ invoice_in_company_id: 4 })] })
    renderPage()
    expect(screen.getByText('Công ty #4 (không đủ quyền xem tên)')).toBeInTheDocument()
  })

  describe('on a phone', () => {
    const original = window.matchMedia
    beforeEach(() => {
      window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia
    })
    afterEach(() => { window.matchMedia = original })

    it('name actions live in one menu, and each still follows its own permission', () => {
      state.perms = new Set(['legal_name.read', 'legal_name.write'])
      const { unmount } = renderPage()
      expect(screen.queryByRole('button', { name: /^(Xóa|Ngưng)$/ })).not.toBeInTheDocument()
      fireEvent.keyDown(screen.getByRole('button', { name: 'Thao tác tên pháp lý' }), { key: 'Enter' })
      expect(screen.getAllByRole('menuitem').map((m) => m.textContent)).toEqual(['Sửa', 'Ngưng'])
      unmount()
      state.perms = new Set(['legal_name.read'])
      renderPage()
      expect(screen.queryByRole('button', { name: 'Thao tác tên pháp lý' })).not.toBeInTheDocument()
      expect(screen.queryByRole('button', { name: /Sửa/ })).not.toBeInTheDocument()
    })

    it('exactly one Sửa hồ sơ button remains and it opens the record form', () => {
      state.perms = new Set(['legal_name.read', 'legal_name.write'])
      renderPage()
      fireEvent.click(screen.getByRole('button', { name: 'Sửa hồ sơ' }))
      expect(screen.getByRole('dialog')).toBeInTheDocument()
    })

    it('papers keep number, state and menu; an empty record says so', () => {
      state.name = makeName({ records: [makeRecord({ documents: [makeDoc({ id: 1, doc_no: 'SO-1' })] }), makeRecord({ id: 99, record_no: 2, documents: [] })] })
      renderPage()
      expect(screen.getByText(/SO-1/)).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Thao tác giấy SO-1' })).toBeInTheDocument()
      expect(screen.getByText('Hồ sơ chưa có giấy tờ nào.')).toBeInTheDocument()
    })
  })

  it('the stopped-paper switch is not drawn when no paper is stopped', () => {
    state.name = makeName({ records: [makeRecord({ documents: [makeDoc({ id: 1 })] })] })
    renderPage()
    expect(screen.queryByRole('switch')).not.toBeInTheDocument()
  })

  it('invalid id in the URL shows a sentence and asks for nothing', () => {
    renderPage('/production/legal-names/abc')
    expect(screen.getByText('Đường dẫn tên pháp lý không hợp lệ.')).toBeInTheDocument()
    expect(state.idsSeen.every((i) => i === null)).toBe(true)
  })
})

