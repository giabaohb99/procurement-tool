import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as ReactQuery from '@tanstack/react-query'
import type * as Router from 'react-router-dom'

import type { DueItem } from '../types/processor'
import { dueRowTarget, withoutProcessorContractDocs } from '../utils/processor-documents'
import { ProcessorDocumentsPage } from './processor-documents-page'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  dueCalls: [] as Record<string, unknown>[],
  legalEnabled: [] as boolean[],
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

vi.mock('../hooks/use-processor-docs', () => ({
  useProcessorDue: (params: Record<string, unknown>) => {
    state.dueCalls.push(params)
    return {
      data: { total: 1, items: [licenseRow], counts: { soon: 2, missing_date: 1, renewing: 0, expired: 4 }, warn_days: 90 },
      isLoading: false,
      isError: false,
      refetch: vi.fn(),
    }
  },
  useLegalExpiring: (_p: unknown, enabled: boolean) => {
    state.legalEnabled.push(enabled)
    return {
      data: {
        total: 2,
        items: [
          { id: 1, doc_type: 7, doc_type_label: 'Hợp đồng với nơi gia công', legal_name: 'Phân bón X', record_no: 'R1', state: 2, state_label: 'Sắp hết hạn' },
          { id: 2, doc_type: 3, doc_type_label: 'Quyết định công nhận', legal_name: 'Phân bón Y', record_no: 'R2', state: 5, state_label: 'Hết hạn' },
        ],
      },
      isLoading: false,
      isError: false,
      refetch: vi.fn(),
    }
  },
}))

function renderPage() {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/production/processor-documents']}>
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
    state.navigate = vi.fn()
  })

  it('starts with the attention list (no state sent) and filters when a count tile is clicked', () => {
    renderPage()
    expect(state.dueCalls[0].state).toBeUndefined()
    fireEvent.click(screen.getByRole('button', { name: /Đã hết hạn/ }))
    expect(state.dueCalls.at(-1)).toMatchObject({ state: 'expired', page: 1 })
    fireEvent.click(screen.getByRole('button', { name: /Đã hết hạn/ }))
    expect(state.dueCalls.at(-1)?.state).toBeUndefined()
  })

  it('opens the license detail straight from a license row and remembers the way back', () => {
    renderPage()
    fireEvent.click(screen.getByText('GPMT-9'))
    expect(state.navigate).toHaveBeenCalledWith('/production/suppliers/3?tab=licenses&license=21', {
      state: { backTo: '/production/processor-documents' },
    })
  })

  it('hides the product legal group without legal_name.read', () => {
    renderPage()
    expect(screen.queryByText('Giấy pháp lý sản phẩm')).toBeNull()
    expect(state.legalEnabled.every((e) => e === false)).toBe(true)
  })

  it('shows the product legal group without type-7 papers', () => {
    state.perms.add('legal_name.read')
    renderPage()
    expect(screen.getByText('Giấy pháp lý sản phẩm')).toBeInTheDocument()
    expect(screen.getByText('Phân bón Y')).toBeInTheDocument()
    expect(screen.queryByText('Phân bón X')).toBeNull()
  })
})

describe('dueRowTarget / withoutProcessorContractDocs', () => {
  it('sends contract rows to the contract detail', () => {
    expect(dueRowTarget({ ...licenseRow, kind: 'contract', id: 41 })).toBe('/production/contracts/41')
  })

  it('drops only doc_type 7', () => {
    const rows = [{ doc_type: 7 }, { doc_type: 1 }] as Parameters<typeof withoutProcessorContractDocs>[0]
    expect(withoutProcessorContractDocs(rows)).toHaveLength(1)
  })
})
