import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { STOCK_DOC_STATUS_CODE, TRANSFER_KIND_CODE, TRANSIT_STATE_CODE } from '@/shared/constants/statuses'
import type { StockDoc, TransitFollowup } from '../types/stock-doc'
import { TransitSteps } from './transit-steps'

function receive(id: number, name: string, postedAt: string, status: number = STOCK_DOC_STATUS_CODE.POSTED): TransitFollowup {
  return { id, doc_no: `PC${id}`, doc_type: 3, transfer_kind: TRANSFER_KIND_CODE.RECEIVE, to_warehouse_name: name, doc_date: '2026-12-15', posted_at: postedAt, status }
}

function sendDoc(followups: TransitFollowup[], remaining = '30'): StockDoc {
  return {
    id: 20167,
    code: 'PC20167',
    doc_no: 'PC20167',
    doc_type: 3,
    status: STOCK_DOC_STATUS_CODE.POSTED,
    transfer_kind: TRANSFER_KIND_CODE.SEND,
    reverses_doc_id: null,
    warehouse_name: 'Bao bì',
    warehouse_site_name: 'Dego Cần Thơ',
    dest_warehouse_name: 'Kho Lab Dego',
    transit: {
      state: TRANSIT_STATE_CODE.IN_TRANSIT,
      days: 0,
      dest_site_id: 19,
      dest_site_name: 'Kho Lab Dego',
      lines: [{ line_id: 1, sent_qty: '90', received_qty: '50', defect_qty: '10', lost_qty: '0', remaining_qty: remaining }],
      followups,
      can_receive: true,
    },
  } as StockDoc
}

function renderSteps(doc: StockDoc) {
  return render(
    <MemoryRouter>
      <TransitSteps doc={doc} />
    </MemoryRouter>,
  )
}

describe('TransitSteps receive count', () => {
  //  Bấm thử 15/12: một lần nhận 50 dùng được + 10 lỗi lập hai phiếu, dải bước ghi *đã nhận 2 lần*.
  it('counts one receive that made a usable and a defect doc as one time', () => {
    renderSteps(sendDoc([receive(20168, 'Bao bì', '2026-12-15T07:21:21'), receive(20169, 'Lỗi', '2026-12-15T07:21:21')]))
    expect(screen.getByText(/đã nhận 1 lần, còn 30/)).toBeInTheDocument()
  })

  it('counts two separate receives as two and leaves cancelled ones out', () => {
    renderSteps(
      sendDoc([
        receive(20168, 'Bao bì', '2026-12-15T07:21:21'),
        receive(20170, 'Bao bì', '2026-12-15T08:00:00'),
        receive(20171, 'Bao bì', '2026-12-15T09:00:00', STOCK_DOC_STATUS_CODE.CANCELLED),
      ]),
    )
    expect(screen.getByText(/đã nhận 2 lần/)).toBeInTheDocument()
  })

  it('keeps receives without a posted time apart by id', () => {
    renderSteps(sendDoc([receive(1, 'Bao bì', ''), receive(2, 'Bao bì', '')]))
    expect(screen.getByText(/đã nhận 2 lần/)).toBeInTheDocument()
  })
})

describe('TransitSteps warehouse names', () => {
  it('names the physical sites on a draft, which has no transit block yet', () => {
    renderSteps({
      ...sendDoc([]),
      status: STOCK_DOC_STATUS_CODE.DRAFT,
      transit: null,
      warehouse_name: 'Hàng DEGO',
      warehouse_kind: 1,
      dest_warehouse_name: 'Hàng DEGO',
      dest_warehouse_site_name: 'AGRI',
      dest_warehouse_kind: 1,
    } as StockDoc)
    expect(screen.getByText('2. Đã xuất khỏi Dego Cần Thơ')).toBeInTheDocument()
    expect(screen.getByText('4. AGRI đã nhận')).toBeInTheDocument()
    expect(screen.queryByText(/Hàng DEGO/)).not.toBeInTheDocument()
  })

  it('calls the usable bin of a receive Dùng được', () => {
    renderSteps(sendDoc([{ ...receive(20168, 'Hàng DEGO', '2026-12-15T07:21:21'), to_warehouse_kind: 1 }]))
    expect(screen.getByRole('link', { name: 'PC20168' }).getAttribute('title')).toMatch(/^Dùng được · /)
  })
})
