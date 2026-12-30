import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomActionBar } from './bom-action-bar'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  revise: vi.fn(),
  duplicate: vi.fn(),
  activate: vi.fn(),
  remove: vi.fn(),
  confirm: vi.fn(),
  navigate: vi.fn(),
  toast: vi.fn(),
  error: vi.fn(),
  exportFile: vi.fn(),
}))
vi.mock('react-router-dom', async (orig) => ({ ...(await orig<Record<string, unknown>>()), useNavigate: () => state.navigate }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { success: (m: string) => state.toast(m), error: (m: string) => state.error(m), warning: vi.fn() } }))
vi.mock('../api/bom-api', () => ({
  bomApi: {
    duplicate: (...a: unknown[]) => state.duplicate(...a),
    revise: (...a: unknown[]) => state.revise(...a),
    activate: (...a: unknown[]) => state.activate(...a),
    remove: (...a: unknown[]) => state.remove(...a),
    exportFile: (...a: unknown[]) => state.exportFile(...a),
  },
}))

const bom = (status: number, patch: Partial<BomDetail> = {}): BomDetail =>
  ({ id: 3, code: 'BDM_X_02', product_id: 7, version_no: 2, status, is_default: false, replaces_bom_id: null, updated_by_name: 'Người A', updated_at: '2026-12-15 03:00:00', ...patch }) as BomDetail

const renderBar = (b: BomDetail, onEdit = vi.fn()) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <BomActionBar bom={b} onEdit={onEdit} exportScope={null} />
      </MemoryRouter>
    </QueryClientProvider>,
  )

const openMenu = async () => userEvent.click(screen.getByRole('button', { name: 'Thao tác khác' }))

beforeEach(() => {
  state.perms = new Set()
  Object.values(state).forEach((v) => typeof v === 'function' && 'mockReset' in v && v.mockReset())
})

describe('BomActionBar', () => {
  it('without permissions no button shows and no API is called', () => {
    state.perms = new Set(['bom.read'])
    renderBar(bom(1))
    expect(screen.queryByRole('button')).toBeNull()
    expect(state.revise).not.toHaveBeenCalled()
  })

  it('active bom: "Lập bản sửa" is in the menu; an existing replacement (200) is reported and opened in edit mode', async () => {
    state.perms = new Set(['bom.create', 'bom.write', 'bom.delete'])
    state.revise.mockResolvedValue({ bom: { id: 9, status: 1, updated_by_name: 'Người B', updated_at: '2026-12-15 03:00:00' }, created: false, message: 'Đã có bản sửa đang mở' })
    renderBar(bom(3))
    expect(screen.queryByRole('button', { name: /^Sửa$/ })).toBeNull()
    await openMenu()
    await userEvent.click(screen.getByRole('menuitem', { name: 'Lập bản sửa' }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/boms/9?edit=1'))
    expect(state.revise).toHaveBeenCalledTimes(1)
    expect(state.toast.mock.calls[0][0]).toContain('Đã có bản sửa đang mở')
    expect(state.toast.mock.calls[0][0]).toContain('Người B')
  })

  it('active bom: even an approver has no "Sửa" and no note edit', async () => {
    state.perms = new Set(['read', 'write', 'create', 'approve', 'export'].map((a) => `bom.${a}`))
    renderBar(bom(3))
    expect(screen.queryByRole('button', { name: /^Sửa$/ })).toBeNull()
    expect(screen.getAllByRole('button').map((b) => b.textContent || b.getAttribute('aria-label'))).toEqual(['Đổi trạng thái', 'Thao tác khác'])
    await openMenu()
    expect(screen.getAllByRole('menuitem').map((m) => m.textContent?.trim())).toEqual(['Lập bản sửa', 'Nhân bản', 'Đặt mặc định', 'Xuất Excel'])
  })

  it('"Nhân bản" makes one copy, then opens it for editing', async () => {
    state.perms = new Set(['bom.create'])
    state.duplicate.mockResolvedValue({ id: 12, code: 'BDM_X_05', status: 1 })
    renderBar(bom(4))
    await openMenu()
    await userEvent.click(screen.getByRole('menuitem', { name: 'Nhân bản' }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/boms/12?edit=1'))
    expect(state.duplicate).toHaveBeenCalledTimes(1)
    expect(state.toast).toHaveBeenCalledWith('Đã nhân bản BDM_X_02 thành bản nháp BDM_X_05')
  })

  it('a refused copy shows the server sentence and stays', async () => {
    state.perms = new Set(['bom.create'])
    state.duplicate.mockRejectedValue({ response: { status: 400, data: { error: { message: 'Mã được làm ra đã ngưng dùng' } } } })
    renderBar(bom(3))
    await openMenu()
    await userEvent.click(screen.getByRole('menuitem', { name: 'Nhân bản' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Mã được làm ra đã ngưng dùng'))
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('an author without the right sees no status control on any status', async () => {
    state.perms = new Set(['read', 'write', 'create', 'delete', 'export'].map((a) => `bom.${a}`))
    for (const status of [1, 2, 3, 4]) {
      const { unmount } = renderBar(bom(status))
      expect(screen.queryByRole('button', { name: /Đổi trạng thái/ })).toBeNull()
      unmount()
    }
  })

  it('draft: the only target is "Hiệu lực", asked once, and cancelling changes nothing', async () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    renderBar(bom(1))
    state.confirm.mockResolvedValueOnce(false)
    await userEvent.click(screen.getByRole('button', { name: /Đổi trạng thái/ }))
    expect(screen.getAllByRole('menuitem').map((m) => m.textContent)).toEqual(['Hiệu lực'])
    await userEvent.click(screen.getByRole('menuitem', { name: 'Hiệu lực' }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalledTimes(1))
    expect(state.activate).not.toHaveBeenCalled()
    state.confirm.mockResolvedValueOnce(true)
    state.activate.mockResolvedValue({ is_default: true })
    await userEvent.click(screen.getByRole('button', { name: /Đổi trạng thái/ }))
    await userEvent.click(await screen.findByRole('menuitem', { name: 'Hiệu lực' }))
    await waitFor(() => expect(state.toast).toHaveBeenCalledWith('Đã đổi sang Hiệu lực, là bản mặc định'))
    expect(state.activate).toHaveBeenCalledTimes(1)
  })

  it('draft: "Xóa nháp" sits in the menu, asks first; cancelling deletes nothing; confirming returns to the product tab', async () => {
    state.perms = new Set(['bom.delete', 'bom.write'])
    state.confirm.mockResolvedValueOnce(false)
    renderBar(bom(1))
    expect(screen.queryByRole('button', { name: /Xóa nháp/ })).toBeNull()
    await openMenu()
    await userEvent.click(await screen.findByRole('menuitem', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalled())
    expect(state.confirm.mock.calls[0][0].message).toContain('BDM_X_02')
    expect(state.remove).not.toHaveBeenCalled()
    state.confirm.mockResolvedValueOnce(true)
    state.remove.mockResolvedValue(null)
    await openMenu()
    await userEvent.click(await screen.findByRole('menuitem', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/products/7?tab=bom'))
  })

  it('a delete refused by the server (pinned by another bom) shows its sentence and stays', async () => {
    state.perms = new Set(['bom.delete'])
    state.confirm.mockResolvedValue(true)
    state.remove.mockRejectedValue({ response: { status: 400, data: { message: 'Bản đang bị bản khác ghim', error: { message: 'Bản đang bị bản khác ghim' } } } })
    renderBar(bom(1))
    await openMenu()
    await userEvent.click(await screen.findByRole('menuitem', { name: /Xóa nháp/ }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Bản đang bị bản khác ghim'))
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('page mode: main buttons share the row width on mobile, no oversized 44px buttons (CR-860)', () => {
    state.perms = new Set(['bom.read', 'bom.write'])
    renderBar(bom(1))
    expect(screen.getByRole('button', { name: /Sửa$/ }).className).toContain('max-md:flex-1')
    expect(screen.getByRole('button', { name: /Sửa$/ }).className).not.toContain('max-md:h-11')
  })

  it('"Sửa" turns on editing in place', () => {
    state.perms = new Set(['bom.write', 'bom.read'])
    const onEdit = vi.fn()
    renderBar(bom(1), onEdit)
    fireEvent.click(screen.getByRole('button', { name: /^Sửa$/ }))
    expect(onEdit).toHaveBeenCalledTimes(1)
  })

  it('active: "Hết hiệu lực" is a status target and needs a reason; "Xuất Excel" lives in the menu', async () => {
    state.perms = new Set(['bom.read', 'bom.approve', 'bom.export'])
    renderBar(bom(3))
    await openMenu()
    await userEvent.click(await screen.findByRole('menuitem', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.exportFile).toHaveBeenCalledTimes(1))
    await userEvent.click(screen.getByRole('button', { name: /Đổi trạng thái/ }))
    expect(screen.getAllByRole('menuitem').map((m) => m.textContent)).toEqual(['Hết hiệu lực'])
    await userEvent.click(screen.getByRole('menuitem', { name: 'Hết hiệu lực' }))
    const dialog = await screen.findByRole('dialog')
    const confirmButton = Array.from(dialog.querySelectorAll('button')).find((b) => b.textContent === 'Hết hiệu lực') as HTMLButtonElement
    expect(confirmButton).toBeDisabled()
    expect(screen.getByRole('textbox')).toHaveAttribute('maxlength', '200')
  })

  //  duoc-CR-824 đợt 2b: lối vào B08 (so với bản trước) và B04 (in).
  it('"So với bản trước" links to the compare page only when the bom replaces another one and the viewer has bom.read', async () => {
    state.perms = new Set(['bom.read'])
    const { unmount } = renderBar(bom(1, { replaces_bom_id: 2 }))
    await openMenu()
    expect(screen.getByRole('menuitem', { name: /So với bản trước/ })).toHaveAttribute('href', '/production/boms/compare?a=2&b=3')
    unmount()
    renderBar(bom(1))
    expect(screen.queryByRole('button', { name: 'Thao tác khác' })).toBeNull()
  })

  it('"In phiếu" needs bom.print and opens the choice dialog, not the sheet itself', async () => {
    state.perms = new Set(['bom.read'])
    const { unmount } = renderBar(bom(3))
    expect(screen.queryByRole('button', { name: 'Thao tác khác' })).toBeNull()
    unmount()
    state.perms = new Set(['bom.read', 'bom.print'])
    const open = vi.fn()
    vi.stubGlobal('open', open)
    renderBar(bom(3))
    await openMenu()
    await userEvent.click(screen.getByRole('menuitem', { name: 'In phiếu' }))
    expect(await screen.findByRole('dialog')).toBeInTheDocument()
    expect(open).not.toHaveBeenCalled()
    vi.unstubAllGlobals()
  })
})
