import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { LegalDocument } from '../types/legal'
import { LegalDocumentTable, type LegalDocumentActions } from './legal-document-table'

const actions: LegalDocumentActions = { canWrite: false, canCreate: false, canDelete: false, onEdit: vi.fn(), onRenew: vi.fn(), onToggleActive: vi.fn(), onScan: vi.fn(), onDelete: vi.fn() }
const papers = (count: number) =>
  Array.from({ length: count }, (_, i) => ({ id: i + 1, doc_type: 1, doc_type_label: 'Ủy quyền', doc_no: `SO-${i + 1}`, valid_from: null, valid_to: null, is_perpetual: true, is_renewing: false, renewal_note: '', note: '', supplier_id: null, is_active: true, state: 1, state_label: 'Còn hạn' }) as unknown as LegalDocument)
const client = new QueryClient()
const ui = (documents: LegalDocument[], highlightId?: number) => <QueryClientProvider client={client}><MemoryRouter><LegalDocumentTable documents={documents} actions={actions} highlightId={highlightId} /></MemoryRouter></QueryClientProvider>

describe('LegalDocumentTable paging', () => {
  it('shows ten papers per page and moves to the next ones', () => {
    render(ui(papers(12)))
    expect(screen.getByText('SO-10')).toBeInTheDocument()
    expect(screen.queryByText('SO-11')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Trang sau' }))
    expect(screen.getByText('SO-12')).toBeInTheDocument()
    expect(screen.queryByText('SO-1')).not.toBeInTheDocument()
  })

  it('opens on the page of the highlighted paper', () => {
    render(ui(papers(25), 22))
    expect(screen.getByText('SO-22')).toBeInTheDocument()
  })

  it('falls back to the last page when the current one disappears', () => {
    const view = render(ui(papers(11)))
    fireEvent.click(screen.getByRole('button', { name: 'Trang 2' }))
    view.rerender(ui(papers(10)))
    expect(screen.getByText('SO-10')).toBeInTheDocument()
    expect(screen.getByText(/Tổng 10 giấy/)).toBeInTheDocument()
  })
})
