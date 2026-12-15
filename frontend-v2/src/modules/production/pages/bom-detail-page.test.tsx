import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomDetailPage } from './bom-detail-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), bom: null as unknown, useBom: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-boms', () => ({
  useBom: (...args: unknown[]) => {
    state.useBom(...args)
    return { data: state.bom }
  },
}))
vi.mock('../components/bom-detail-panel', () => ({ BomDetailPanel: ({ bomId }: { bomId: number }) => <div>thân bản {bomId}</div> }))

function renderAt(url: string) {
  render(
    <MemoryRouter initialEntries={[url]}>
      <Routes>
        <Route path="/production/boms/:id" element={<BomDetailPage />} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  state.perms = new Set(['bom.read'])
  state.bom = { id: 7, code: 'BDM_TP1_01', product_id: 42, product_code: 'TP1', product_name: 'Thành phẩm một' }
  state.useBom.mockReset()
})

describe('BomDetailPage', () => {
  it('có quyền: hiện tiêu đề theo mã bản, link về mã sản phẩm và thân bản', () => {
    renderAt('/production/boms/7')
    expect(screen.getByText('Định mức BDM_TP1_01')).toBeTruthy()
    expect(screen.getByText('thân bản 7')).toBeTruthy()
    expect(screen.getByRole('link', { name: /TP1 · Thành phẩm một/ })).toHaveAttribute('href', '/production/products/42')
    expect(screen.getByLabelText('Về trang mã sản phẩm')).toHaveAttribute('href', '/production/products/42?tab=bom&bom=7')
  })

  it('thiếu bom.read: báo thiếu quyền, không dựng thân bản và không gọi tải', () => {
    state.perms = new Set(['product.read'])
    renderAt('/production/boms/7')
    expect(screen.getByText('Bạn chưa được cấp quyền xem định mức.')).toBeTruthy()
    expect(screen.queryByText(/thân bản/)).toBeNull()
    expect(state.useBom).toHaveBeenCalledWith(7, { enabled: false })
  })

  it('id không phải số dương: báo đường dẫn sai, không tải', () => {
    state.bom = undefined
    renderAt('/production/boms/abc')
    expect(screen.getByText('Đường dẫn bản định mức không hợp lệ.')).toBeTruthy()
    expect(state.useBom).toHaveBeenCalledWith(null, { enabled: true })
  })
})
