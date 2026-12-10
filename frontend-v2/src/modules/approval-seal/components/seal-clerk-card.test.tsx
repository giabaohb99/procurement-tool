import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { SealClerkGroup } from '../types/seal-clerk'
import { SealClerkCard } from './seal-clerk-card'

function makeClerk(patch: Partial<SealClerkGroup> = {}): SealClerkGroup {
  return {
    employee_id: 9,
    anchor_id: 3,
    employee_name: 'Văn thư DEGOHOLDING',
    employee_code: 'VTDEGOHOLDING',
    company_count: 1,
    companies: [{ id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', logo: '' }],
    is_head: false,
    status: 1,
    status_label: 'Đang hoạt động',
    ...patch,
  }
}

describe('SealClerkCard', () => {
  it('shows name, status, code and companies in charge', () => {
    render(<SealClerkCard clerk={makeClerk()} />)
    expect(screen.getByText('Văn thư DEGOHOLDING')).toBeInTheDocument()
    expect(screen.getByText('Đang hoạt động')).toBeInTheDocument()
    expect(screen.getByText('Mã: VTDEGOHOLDING')).toBeInTheDocument()
    expect(screen.getByText(/^Phụ trách:/)).toBeInTheDocument()
    expect(screen.queryByText('Văn thư tổng')).not.toBeInTheDocument()
  })

  it('marks the head clerk and collapses companies beyond two into +N', () => {
    const companies = [1, 2, 3, 4].map((id) => ({ id, name: `CÔNG TY TNHH SỐ ${id}`, logo: '' }))
    render(<SealClerkCard clerk={makeClerk({ is_head: true, companies, company_count: 4 })} />)
    expect(screen.getByText('Văn thư tổng')).toBeInTheDocument()
    expect(screen.getByText(/\+2$/)).toBeInTheDocument()
  })

  it('falls back to the employee id and says when no company is assigned', () => {
    render(<SealClerkCard clerk={makeClerk({ employee_name: null, employee_code: null, companies: [], company_count: 0 })} />)
    expect(screen.getByText('#9')).toBeInTheDocument()
    expect(screen.getByText('Chưa phụ trách công ty nào')).toBeInTheDocument()
  })
})
