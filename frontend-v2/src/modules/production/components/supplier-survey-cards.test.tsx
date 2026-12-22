import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { SupplierSurveyLine, SupplierSurveyProductLine } from '../types/supplier-survey'
import { SupplierSurveyCard, SupplierSurveyProductCard } from './supplier-survey-cards'

const base = { survey_id: 1, survey_code: 'KS001', line_id: 1, supplier_code: 'A', line_approve: 'Chờ duyệt', note: '' }
const supplierLine = (patch: Partial<SupplierSurveyLine> = {}): SupplierSurveyLine => ({
  ...base, supplier_name: 'Công ty A', tax_code: '0316', contact_date: '2026-03-05', contact_person: 'Lan', contact_phone: '0909', ...patch,
})
const productLine = (patch: Partial<SupplierSurveyProductLine> = {}): SupplierSurveyProductLine => ({
  ...base, internal_code: 'NAP0001', product_name: 'Nắp 500ml', quote_unit: 'cái', price_by_volume: 1250.5, moq: 5000, ...patch,
})

describe('supplier survey cards', () => {
  it('supplier line shows code, approval, name, contact date with tax code, and contact', () => {
    render(<SupplierSurveyCard line={supplierLine()} />)
    expect(screen.getByText('KS001')).toBeInTheDocument()
    expect(screen.getByText('Chờ duyệt')).toBeInTheDocument()
    expect(screen.getByText('Liên hệ 05/03/2026 · MST 0316')).toBeInTheDocument()
    expect(screen.getByText('Lan · 0909')).toBeInTheDocument()
  })

  it('product line keeps the decimals of the unit price', () => {
    render(<SupplierSurveyProductCard line={productLine()} />)
    expect(screen.getByText('1.250,5')).toBeInTheDocument()
    expect(screen.getByText('NAP0001 · MOQ 5.000')).toBeInTheDocument()
  })

  it('drops blanks, says a missing price instead of 0, and nests no link or button', () => {
    const { container } = render(
      <>
        <SupplierSurveyCard line={supplierLine({ tax_code: '', contact_date: '', contact_person: '', contact_phone: '' })} />
        <SupplierSurveyProductCard line={productLine({ price_by_volume: 0, moq: 0 })} />
      </>,
    )
    expect(screen.queryByText(/MST|Liên hệ|MOQ/)).toBeNull()
    expect(screen.getByText('Chưa có giá')).toBeInTheDocument()
    expect(container.querySelector('a, button')).toBeNull()
  })
})
