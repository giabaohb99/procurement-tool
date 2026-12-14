import { describe, expect, it } from 'vitest'

import type { SupplierLicense } from '../types/processor'
import { initialLicenseValues, toLicensePayload, validateLicense } from '../utils/license-form'

const license = {
  id: 5,
  license_type: 2,
  license_name: '',
  license_no: 'GP-01',
  issuer: 'Sở NN',
  issued_date: '2024-01-01',
  valid_to: '2026-12-31',
  is_perpetual: false,
  note: 'cũ',
} as SupplierLicense

describe('initialLicenseValues', () => {
  it('renew keeps type, name and issuer but leaves number and dates empty for the new paper', () => {
    expect(initialLicenseValues('renew', license)).toMatchObject({
      license_type: 2,
      issuer: 'Sở NN',
      license_no: '',
      issued_date: null,
      valid_to: null,
      note: '',
    })
  })

  it('edit loads every field of the paper', () => {
    expect(initialLicenseValues('edit', license)).toMatchObject({ license_no: 'GP-01', valid_to: '2026-12-31', note: 'cũ' })
  })
})

describe('validateLicense', () => {
  const ok = { ...initialLicenseValues('create'), license_type: 2 }

  it('asks for a type, and a name when the type is Khác', () => {
    expect(validateLicense(initialLicenseValues('create')).license_type).toBeTruthy()
    expect(validateLicense({ ...ok, license_type: 9, license_name: '  ' }).license_name).toBeTruthy()
    expect(validateLicense({ ...ok, license_type: 9, license_name: 'Giấy X' })).toEqual({})
  })

  it('rejects an end date before the issue date unless the paper has no end date', () => {
    const bad = { ...ok, issued_date: '2025-05-01', valid_to: '2025-01-01' }
    expect(validateLicense(bad).valid_to).toBeTruthy()
    expect(validateLicense({ ...bad, is_perpetual: true })).toEqual({})
  })
})

describe('toLicensePayload', () => {
  it('drops the end date of a perpetual paper and trims text', () => {
    expect(
      toLicensePayload({ ...initialLicenseValues('create'), license_type: 1, is_perpetual: true, valid_to: '2030-01-01', license_no: ' A ' }),
    ).toMatchObject({ valid_to: null, license_no: 'A', is_perpetual: true })
  })
})
