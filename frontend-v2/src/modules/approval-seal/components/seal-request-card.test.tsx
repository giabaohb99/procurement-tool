import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { SEAL_STATUS, type SealRequest } from '../types/seal-request'
import { SealRequestCard } from './seal-request-card'

function makeRequest(patch: Partial<SealRequest> = {}): SealRequest {
  return {
    id: 872,
    code: 'DD872',
    title: '',
    purpose: 'HĐ 20261205',
    status: SEAL_STATUS.pending,
    status_label: 'Chờ duyệt',
    copies: 2,
    companies: [{ id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', tax_code: '', logo: '' }],
    requester: 'Nhân viên',
    created_at: '2026-12-05T07:53:00',
    approval_summary: 'Đang ở chặng 1/2 · Trần Trưởng Phòng',
    ...patch,
  } as SealRequest
}

//  duoc-CR-806: bảng Duyệt dấu trên điện thoại cuộn ngang, Trạng thái nằm sau lượt cuộn.
describe('SealRequestCard', () => {
  it('shows purpose, status, code, company, copies, requester and stage on one card', () => {
    render(<SealRequestCard request={makeRequest()} />)
    expect(screen.getByText('HĐ 20261205')).toBeInTheDocument()
    expect(screen.getByText('Chờ duyệt')).toBeInTheDocument()
    expect(screen.getByText('DD872')).toBeInTheDocument()
    expect(screen.getByText(/2 bản/)).toBeInTheDocument()
    expect(screen.getByText('Người tạo: Nhân viên')).toBeInTheDocument()
    expect(screen.getByText(/Đang ở chặng 1\/2/)).toBeInTheDocument()
  })

  it('prefers the document title over the purpose as the heading', () => {
    render(<SealRequestCard request={makeRequest({ title: 'Hợp đồng đại lý' })} />)
    expect(screen.getByText('Hợp đồng đại lý')).toBeInTheDocument()
    expect(screen.queryByText('HĐ 20261205')).not.toBeInTheDocument()
  })

  it('collapses extra companies into +N', () => {
    render(
      <SealRequestCard
        request={makeRequest({
          companies: [
            { id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', tax_code: '', logo: '' },
            { id: 2, name: 'CÔNG TY TNHH NÔNG NGHIỆP AGRIPLANT', tax_code: '', logo: '' },
            { id: 3, name: 'CÔNG TY TNHH SẢN XUẤT HÓA CHẤT ABA', tax_code: '', logo: '' },
          ],
        })}
      />,
    )
    expect(screen.getByText(/\+2$/)).toBeInTheDocument()
  })

  it('draws no empty rows for a draft with no company, copies or requester', () => {
    render(
      <SealRequestCard
        request={makeRequest({ companies: [], copies: 0, requester: '', approval_summary: '', status: SEAL_STATUS.draft, status_label: 'Nháp' })}
      />,
    )
    expect(screen.queryByText(/bản$/)).not.toBeInTheDocument()
    expect(screen.queryByText(/Người tạo/)).not.toBeInTheDocument()
    expect(screen.queryByText(/chặng/)).not.toBeInTheDocument()
  })
})
