import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as ReactQuery from '@tanstack/react-query'
import type * as Router from 'react-router-dom'

import type { DueItem } from '../types/processor'
import { buildLegalDueParams, describeDueDocument, kindOptions, legalRowTarget, withStateCounts } from '../utils/processor-documents'
import { ProcessorDocumentsPage } from './processor-documents-page'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  dueCalls: [] as Record<string, unknown>[],
  legalEnabled: [] as boolean[],
  legalParams: [] as Record<string, unknown>[],
  warnDays: 90 as number | undefined,
  dueError: false,
  items: [] as unknown[],
  navigate: vi.fn(),
}))

vi.mock('react-router-dom', async (orig) => ({
  ...(await orig<typeof Router>()),
  useNavigate: () => state.navigate,
}))
vi.mock('@tanstack/react-query', async (orig) => ({
  ...(await orig<typeof ReactQuery>()),
  useQuery: () => ({ data: undefined }),
}))
vi.mock('@/shared/crud', () => ({ useCrudSourceOptions: () => ({ data: [] }) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))

const licenseRow: DueItem = {
  kind: 'license',
  id: 21,
  supplier_id: 3,
  supplier_code: 'NGC',
  supplier_name: 'Nơi gia công B',
  type_label: 'Giấy phép môi trường',
  doc_label: 'GPMT-9',
  company_id: null,
  company_name: '',
  end_date: '2026-12-01',
  days_left: -13,
  days_text: 'đã quá 13 ngày',
  state: 5,
  state_label: 'Hết hạn',
  renewal_note: '',
  is_renewing: false,
  link: '',
}

vi.mock('../components/due-license-sheet', () => ({ DueLicenseSheet: ({ row }: { row: DueItem }) => <div role="dialog">Khung giấy {row.id}</div> }))
vi.mock('../components/due-contract-sheet', () => ({
  DueContractSheet: ({ row, backTo }: { row: DueItem; backTo: string }) => <div role="dialog">Khung hợp đồng {row.id} {backTo}</div>,
}))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({ DocumentAttachmentsCard: () => null }))
vi.mock('../hooks/use-processor-docs', () => ({
  useProcessorDue: (params: Record<string, unknown>) => {
    state.dueCalls.push(params)
    return {
      data: {
        total: 1,
        items: state.items,
        counts: { soon: 2, missing_date: 1, renewing: 0, expired: 4 },
        warn_days: state.warnDays,
      },
      isLoading: false,
      isError: state.dueError,
      refetch: vi.fn(),
    }
  },
  useLegalExpiring: (p: Record<string, unknown>, enabled: boolean) => {
    state.legalEnabled.push(enabled)
    state.legalParams.push(p)
    return {
      data: {
        total: 1,
        counts: { soon: 1, missing_date: 3, renewing: 0, expired: 9 },
        items: [
          { id: 2, doc_type: 3, doc_type_label: 'Quyết định công nhận', legal_name: 'Phân bón Y', record_no: 'R2', state: 5, state_label: 'Hết hạn' },
        ],
      },
      isLoading: false,
      isError: false,
      refetch: vi.fn(),
    }
  },
}))

function renderPage(url = '/production/processor-documents') {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[url]}>
        <ProcessorDocumentsPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('ProcessorDocumentsPage', () => {
  beforeEach(() => {
    state.perms = new Set(['supplier_license.read'])
    state.dueCalls = []
    state.legalEnabled = []
    state.legalParams = []
    state.warnDays = 90
    state.dueError = false
    state.items = [licenseRow]
    state.navigate = vi.fn()
  })

  it('V1: hidden filters do not send their URL value', () => {
    state.perms = new Set(['contract.read'])
    renderPage('/production/processor-documents?supplier=5&company=2&kind=license')
    const sent = state.dueCalls.at(-1)
    expect(sent?.supplier_id).toBeUndefined()
    expect(sent?.company_id).toBeUndefined()
    expect(sent?.kind).toBeUndefined()
  })

  it('V1: visible filters still send their URL value', () => {
    state.perms = new Set(['contract.read', 'supplier_license.read', 'supplier.read', 'company.read'])
    renderPage('/production/processor-documents?supplier=5&company=2&kind=license')
    expect(state.dueCalls.at(-1)).toMatchObject({ supplier_id: 5, company_id: 2, kind: 'license' })
  })

  it('V2: main table failed -> legal group still loads with the default window', () => {
    state.perms.add('legal_name.read')
    state.warnDays = undefined
    state.dueError = true
    renderPage()
    expect(state.legalEnabled.at(-1)).toBe(true)
    expect(state.legalParams.at(-1)).toMatchObject({ within_days: 90 })
  })

  it('reads filters and page from the URL, and keeps them in the way back (N2)', () => {
    state.items = [{ ...licenseRow, kind: 'contract', id: 41 }]
    renderPage('/production/processor-documents?state=expired&kind=license&page=2')
    expect(state.dueCalls.at(-1)).toMatchObject({ state: 'expired', kind: 'license', page: 2 })
    fireEvent.click(screen.getByText('GPMT-9'))
    //  Hợp đồng cũng mở khung tại chỗ như giấy phép, không dòng thì nhảy trang dòng thì mở khung.
    expect(screen.getByRole('dialog')).toHaveTextContent('Khung hợp đồng 41 /production/processor-documents?state=expired&kind=license&page=2')
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('changing a filter goes back to page 1 (N2)', () => {
    renderPage('/production/processor-documents?page=3')
    expect(state.dueCalls.at(-1)?.page).toBe(3)
    fireEvent.click(screen.getByRole('button', { name: /Đã hết hạn/ }))
    expect(state.dueCalls.at(-1)).toMatchObject({ state: 'expired', page: 1 })
  })

  it('legal group uses the same reminder window as the main table, and waits for it (N1)', () => {
    state.perms.add('legal_name.read')
    state.warnDays = undefined
    const { unmount } = renderPage()
    expect(state.legalEnabled.every((e) => e === false)).toBe(true)
    unmount()
    state.warnDays = 120
    renderPage()
    expect(state.legalParams.at(-1)).toMatchObject({ within_days: 120 })
    renderPage('/production/processor-documents?within=30')
    expect(state.legalParams.at(-1)).toMatchObject({ within_days: 30 })
  })

  it('legal list keeps the shared processor filter and has its own brand and paper type', () => {
    state.perms = new Set(['legal_name.read', 'supplier.read', 'product.read'])
    renderPage('/production/processor-documents?view=legal&supplier=5&q=so-7&brand=3&dtype=2&state=valid')
    //  `valid` không có ở danh sách pháp lý nên bị bỏ, vẫn xin đủ bốn tình trạng.
    expect(state.legalParams.at(-1)).toMatchObject({ processor_id: 5, brand_id: 3, doc_type: 2, q: 'so-7', state: ['expired', 'soon', 'renewing', 'missing_date'] })
    expect(screen.getByLabelText('Thương hiệu')).toBeInTheDocument()
  })

  it('no ID column in the merged table (N7)', () => {
    renderPage()
    expect(screen.queryByRole('columnheader', { name: 'ID' })).toBeNull()
  })

  it('hides the processor and company filters without supplier.read / company.read (N6)', () => {
    renderPage()
    expect(screen.queryByLabelText('Nơi gia công')).toBeNull()
    expect(screen.queryByLabelText('Công ty ký')).toBeNull()
  })

  it('starts with the attention list (no state sent) and filters when a count tile is clicked', () => {
    renderPage()
    expect(state.dueCalls[0].state).toBeUndefined()
    fireEvent.click(screen.getByRole('button', { name: /Đã hết hạn/ }))
    expect(state.dueCalls.at(-1)).toMatchObject({ state: 'expired', page: 1 })
    fireEvent.click(screen.getByRole('button', { name: /Đã hết hạn/ }))
    expect(state.dueCalls.at(-1)?.state).toBeUndefined()
  })

  it('opens the license detail in place, without leaving the page (duoc-CR-917)', () => {
    renderPage()
    fireEvent.click(screen.getByText('GPMT-9'))
    expect(screen.getByRole('dialog')).toHaveTextContent('Khung giấy 21')
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('opens a product legal paper in place, with a link to its record (duoc-CR-917)', () => {
    state.perms.add('legal_name.read')
    renderPage('/production/processor-documents?view=legal')
    fireEvent.click(screen.getByText('Phân bón Y'))
    expect(screen.getByRole('dialog')).toHaveTextContent('Quyết định công nhận của Phân bón Y')
    expect(screen.getByRole('link', { name: 'Mở hồ sơ pháp lý' })).toBeInTheDocument()
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('hides the legal list without legal_name.read, even from a shared link', () => {
    renderPage('/production/processor-documents?view=legal')
    expect(screen.queryByRole('group', { name: 'Danh sách đang xem' })).toBeNull()
    expect(screen.getByText('GPMT-9')).toBeInTheDocument()
    expect(state.legalEnabled.every((e) => e === false)).toBe(true)
  })

  it('shows one list at a time, with the attention count on each button', () => {
    state.perms.add('legal_name.read')
    renderPage('/production/processor-documents?state=expired&page=2&within=30')
    expect(screen.getAllByRole('table')).toHaveLength(1)
    expect(screen.queryByText('Phân bón Y')).toBeNull()
    expect(screen.getByRole('radio', { name: 'Giấy của nơi gia công 7' })).toBeChecked()
    fireEvent.click(screen.getByRole('radio', { name: 'Giấy pháp lý sản phẩm 13' }))
    expect(screen.getAllByRole('table')).toHaveLength(1)
    expect(screen.getByText('Phân bón Y')).toBeInTheDocument()
    expect(screen.queryByText('GPMT-9')).toBeNull()
    //  Bộ lọc riêng và trang của danh sách cũ bị bỏ, mốc nhắc giữ lại.
    expect(state.legalParams.at(-1)).toMatchObject({ within_days: 30, page: 1, state: ['expired', 'soon', 'renewing', 'missing_date'] })
  })

  it('count tiles filter the legal list too', () => {
    state.perms.add('legal_name.read')
    renderPage('/production/processor-documents?view=legal')
    fireEvent.click(screen.getByRole('button', { name: 'Đã hết hạn: 9' }))
    expect(state.legalParams.at(-1)).toMatchObject({ state: ['expired'], page: 1 })
  })
})

describe('kindOptions (N6)', () => {
  it('offers only what the viewer can read', () => {
    const values = (c: boolean, l: boolean) => kindOptions(c, l).map((o) => o.value)
    expect(values(true, false)).toEqual(['all', 'contract'])
    expect(values(false, true)).not.toContain('contract')
    expect(values(false, true)).toContain('license')
    expect(values(true, true)).toEqual(expect.arrayContaining(['contract', 'license']))
  })
})

describe('due list helpers', () => {
  it('opens the exact legal paper inside its record', () => {
    const row = { id: 9, legal_record_id: 4, legal_name_id: 2 } as Parameters<typeof legalRowTarget>[0]
    expect(legalRowTarget(row)).toBe('/production/legal-names/2?doc=9#record-4')
  })

  it('does not repeat the paper type when the paper name already says it', () => {
    expect(describeDueDocument({ ...licenseRow, doc_label: 'Giấy phép môi trường số 9' })).toBe('')
    expect(describeDueDocument(licenseRow)).toBe('Giấy phép môi trường')
    expect(describeDueDocument({ ...licenseRow, type_label: 'Hợp đồng gia công', doc_label: 'HD-1', company_name: 'Công ty A' })).toBe('Hợp đồng gia công · ký với Công ty A')
  })

  it('writes the count next to each state, the attention entry being the sum', () => {
    const options = ['all', 'expired', 'renewing', 'valid'].map((value) => ({ value, label: value }))
    const counts = { soon: 3, missing_date: 1, renewing: 0, expired: 2 }
    expect(withStateCounts(options, counts).map((o) => o.label)).toEqual(['all (6)', 'expired (2)', 'renewing (0)', 'valid'])
    expect(withStateCounts(options)).toEqual(options)
  })

  it('asks for all four states and leaves out type-7 papers', () => {
    expect(buildLegalDueParams(90, 5)).toEqual({
      within_days: 90, processor_id: 5, state: ['expired', 'soon', 'renewing', 'missing_date'], exclude_doc_type: 7, with_counts: true,
    })
    expect(buildLegalDueParams(90, undefined, 'soon').state).toEqual(['soon'])
  })
})
