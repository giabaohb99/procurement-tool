import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductScanButton } from './product-scan-button'

const state = vi.hoisted(() => ({ canCreate: true, get: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => state.canCreate }) }))
vi.mock('@/core/api', () => ({ apiGet: state.get }))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => false }))

async function scan(value: string) {
  render(
    <MemoryRouter initialEntries={['/production/products']}>
      <Routes>
        <Route path="/production/products" element={<ProductScanButton />} />
        <Route path="/production/products/:id" element={<p>Trang mã</p>} />
      </Routes>
    </MemoryRouter>,
  )
  await userEvent.click(screen.getByRole('button', { name: 'Quét mã' }))
  await userEvent.type(screen.getByLabelText('Mã vừa quét hoặc gõ tay'), `${value}{Enter}`)
}

describe('ProductScanButton', () => {
  beforeEach(() => {
    state.canCreate = true
    state.get.mockReset()
  })

  it('opens the product that owns the scanned code', async () => {
    state.get.mockResolvedValue({ id: 5, code: 'CHT01', name: 'Chai', matched_by: 'code' })
    await scan('CHT01')
    expect(await screen.findByText('Trang mã')).toBeInTheDocument()
    expect(state.get).toHaveBeenCalledWith('/api/products/scan', { params: { value: 'CHT01' } })
  })

  it('offers to create a product with an unknown barcode', async () => {
    state.get.mockResolvedValue(null)
    await scan('893&6')
    expect(await screen.findByRole('alert')).toHaveTextContent('893&6')
    expect(screen.getByRole('link', { name: 'Tạo sản phẩm với mã vạch này' })).toHaveAttribute('href', '/production/products/new?barcode=893%266')
  })

  it('hides the create link from people who cannot create', async () => {
    state.canCreate = false
    state.get.mockResolvedValue(null)
    await scan('111')
    expect(await screen.findByRole('alert')).toBeInTheDocument()
    expect(screen.queryByRole('link')).toBeNull()
  })

  it('stays open for another try when the lookup fails', async () => {
    state.get.mockRejectedValue(new Error('mạng'))
    await scan('111')
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })
})
