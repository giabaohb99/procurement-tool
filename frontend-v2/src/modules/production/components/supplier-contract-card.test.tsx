import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { Contract } from '../types/contract'
import { SupplierContractCard } from './supplier-contract-card'

const contract = (patch: Partial<Contract> = {}): Contract => ({
  id: 1,
  code: 'HD-01/2026',
  party_type: 'supplier',
  party_code: 'MEKONG',
  party_name: 'Mekong',
  company_id: 1,
  title: 'Hợp đồng nguyên tắc mua chai',
  contract_type: '',
  start_date: '2026-01-05',
  end_date: '2027-01-05',
  signed: true,
  status: 'active',
  note: '',
  expiry: 'expiring_soon',
  party_type_label: '',
  status_label: 'Đang hiệu lực',
  expiry_label: 'Sắp hết hạn',
  contract_type_label: '',
  days_left: 14,
  ...patch,
})

describe('SupplierContractCard', () => {
  it('shows number, title, dates with days left, status and signing company', () => {
    render(<SupplierContractCard contract={contract()} companyName="DEGO" />)
    expect(screen.getByText('HD-01/2026')).toBeInTheDocument()
    expect(screen.getByText('Hợp đồng nguyên tắc mua chai')).toBeInTheDocument()
    expect(screen.getByText('Ký 05/01/2026')).toBeInTheDocument()
    expect(screen.getByText(/^Hết hạn 05\/01\/2027/)).toBeInTheDocument()
    expect(screen.getByText('còn 14 ngày')).toBeInTheDocument()
    expect(screen.getByText('Đang hiệu lực')).toBeInTheDocument()
    expect(screen.getByText('DEGO')).toBeInTheDocument()
  })

  it('tags only the exceptions: unsigned and processing contracts', () => {
    const { unmount } = render(<SupplierContractCard contract={contract()} />)
    expect(screen.queryByText('Chưa ký')).toBeNull()
    expect(screen.queryByText('Gia công')).toBeNull()
    unmount()
    render(<SupplierContractCard contract={contract({ signed: false, is_processing: true })} />)
    expect(screen.getByText('Chưa ký')).toBeInTheDocument()
    expect(screen.getByText('Gia công')).toBeInTheDocument()
  })

  it('drops empty fields and never nests a link (the whole card is a button)', () => {
    const { container } = render(
      <SupplierContractCard contract={contract({ start_date: '', end_date: '', days_left: null, expiry: '', title: '' })} />,
    )
    expect(screen.queryByText(/^Ký /)).toBeNull()
    expect(screen.queryByText(/^Hết hạn /)).toBeNull()
    expect(container.querySelector('a, button')).toBeNull()
  })
})
