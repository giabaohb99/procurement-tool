import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ModuleLandingRedirect } from './module-landing-redirect'

const permissionState: { readable: string[] } = { readable: [] }

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => action === 'read' && permissionState.readable.includes(entity),
  }),
  useNavContext: () => ({}),
}))

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname}</div>
}

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/inventory" element={<ModuleLandingRedirect />} />
        <Route path="*" element={<LocationProbe />} />
      </Routes>
    </MemoryRouter>,
  )
}

//  bao-CR-810, 21/12/2026: gốc Kho mất trang Tổng quan; phân hệ mở cho năm khóa nên mỗi người đáp một chỗ khác nhau.
describe('ModuleLandingRedirect on the inventory module root', () => {
  beforeEach(() => {
    permissionState.readable = []
  })

  it('sends a warehouse keeper who only receives goods to the receiving list', async () => {
    permissionState.readable = ['goods_receipt']
    renderAt('/inventory')
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/receiving$/)
  })

  it('sends someone who only manages the warehouse catalog to the warehouse list', async () => {
    permissionState.readable = ['warehouse']
    renderAt('/inventory')
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/warehouses$/)
  })

  it('sends a stock reader to the total stock screen, never back to the root', async () => {
    permissionState.readable = ['stock', 'inventory']
    renderAt('/inventory')
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/inventory\/total$/)
  })

  it('falls back to the module launcher when nothing in the module is readable, instead of looping on the root', async () => {
    permissionState.readable = ['inventory']
    renderAt('/inventory')
    expect(await screen.findByTestId('location')).toHaveTextContent(/^\/$/)
  })
})
