import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import type { StockDocGroup } from '../types/stock-doc'
import { StockDocGroupBanner } from './stock-doc-group-banner'

const GROUP: StockDocGroup = {
  root_id: 101,
  docs: [
    { id: 101, doc_no: 'PN00101', status: 2, warehouse_id: 11, warehouse_name: 'Nguyên liệu', sub_kind: 1, is_root: true, line_count: 2 },
    { id: 102, doc_no: 'PN00102', status: 2, warehouse_id: 12, warehouse_name: 'Bao bì', sub_kind: 1, is_root: false, line_count: 2 },
    { id: 105, doc_no: 'PN00105', status: 2, warehouse_id: 13, warehouse_name: 'Lỗi', sub_kind: 3, is_root: false, line_count: 1 },
  ],
}

function renderBanner(group: StockDocGroup, currentId: number) {
  return render(
    <MemoryRouter>
      <StockDocGroupBanner group={group} currentId={currentId} />
    </MemoryRouter>,
  )
}

describe('StockDocGroupBanner (bản phác 16/12 mục 2)', () => {
  it('lists every doc of the receipt with its sub, linking the others and not the one on screen', () => {
    renderBanner(GROUP, 101)
    expect(screen.getByText(/Lần nhập này gồm 3 phiếu/)).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /PN00101/ })).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: /PN00102/ })).toHaveAttribute('href', '/inventory/docs/102')
    expect(screen.getByRole('link', { name: /PN00105.*Lỗi/ })).toHaveAttribute('href', '/inventory/docs/105')
    expect(screen.getByText(/Hủy một phiếu thì cả 3 phiếu cùng hủy/)).toBeInTheDocument()
  })

  it('calls the only usable bin Dùng được, and keeps the names when there are several', () => {
    const [root, , defect] = GROUP.docs
    const { unmount } = renderBanner({ ...GROUP, docs: [{ ...root, warehouse_name: 'Hàng DEGO' }, defect] }, 101)
    expect(screen.getByText('Dùng được')).toBeInTheDocument()
    expect(screen.queryByText('Hàng DEGO')).not.toBeInTheDocument()
    unmount()
    renderBanner(GROUP, 101)
    expect(screen.getByText('Nguyên liệu')).toBeInTheDocument()
    expect(screen.getByText('Bao bì')).toBeInTheDocument()
  })

  it('from a split doc, points to the root doc that carries the review and the print', () => {
    renderBanner(GROUP, 102)
    expect(screen.getByRole('link', { name: /PN00101/ })).toBeInTheDocument()
    expect(screen.getByText(/ở phiếu gốc PN00101/)).toBeInTheDocument()
  })

  it('says the whole receipt is cancelled once every doc is cancelled', () => {
    renderBanner({ ...GROUP, docs: GROUP.docs.map((doc) => ({ ...doc, status: 3 })) }, 101)
    expect(screen.getByText('Cả lần nhập đã hủy.')).toBeInTheDocument()
  })

  it('shows nothing for a one-doc group (every line went to the same sub)', () => {
    const { container } = renderBanner({ root_id: 101, docs: GROUP.docs.slice(0, 1) }, 101)
    expect(container).toBeEmptyDOMElement()
  })

  it('falls back to the id when a doc has no number yet', () => {
    renderBanner({ ...GROUP, docs: [GROUP.docs[0], { ...GROUP.docs[1], doc_no: '' }] }, 101)
    expect(screen.getByRole('link', { name: /#102/ })).toBeInTheDocument()
  })
})
