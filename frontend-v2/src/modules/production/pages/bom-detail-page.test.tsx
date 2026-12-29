import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomDetailPage } from './bom-detail-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), bom: null as unknown, refetch: vi.fn(), error: vi.fn(), timing: false, timingIds: [] as number[] }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('sonner', () => ({ toast: { error: (m: string) => state.error(m), success: vi.fn() } }))
vi.mock('../hooks/use-boms', () => ({ useBom: () => ({ data: state.bom, refetch: state.refetch }) }))
vi.mock('../components/bom-detail-panel', () => ({
  BomDetailPanel: ({ onEdit }: { onEdit: () => void }) => <button type="button" onClick={onEdit}>Sửa</button>,
}))
vi.mock('../components/bom-editor', () => ({ BomEditor: ({ timing }: { timing?: boolean }) => <div>biểu mẫu sửa {timing ? '(đang đo)' : '(không đo)'}</div> }))
vi.mock('../hooks/use-formula-view-timing', () => ({
  hasFormulaLines: () => true,
  useFormulaViewTiming: (id: number) => {
    state.timingIds.push(id)
    return state.timing
  },
}))

const bom = (status: number) => ({ id: 5, code: 'BDM_X_01', product_id: 7, product_code: 'X', product_name: 'SP', status })

const renderPage = (url: string) =>
  render(
    <MemoryRouter initialEntries={[url]}>
      <Link to="/production/boms/6">sang bản 6</Link>
      <Routes><Route path="/production/boms/:id" element={<BomDetailPage />} /></Routes>
    </MemoryRouter>,
  )

beforeEach(() => {
  state.perms = new Set(['bom.read', 'bom.write'])
  state.bom = bom(1)
  state.refetch.mockReset().mockImplementation(() => Promise.resolve({ data: state.bom }))
  state.error.mockReset()
  state.timing = false
  state.timingIds = []
})

describe('BomDetailPage edit mode', () => {
  it('?edit=1 with bom.write reloads the bom first, then opens the editor once', async () => {
    renderPage('/production/boms/5?edit=1')
    expect(await screen.findByText(/biểu mẫu sửa/)).toBeInTheDocument()
    expect(state.refetch).toHaveBeenCalledTimes(1)
  })

  it('?edit=1 without bom.write stays in view mode and never reloads', () => {
    state.perms = new Set(['bom.read'])
    renderPage('/production/boms/5?edit=1')
    expect(screen.getByRole('button', { name: 'Sửa' })).toBeInTheDocument()
    expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull()
    expect(state.refetch).not.toHaveBeenCalled()
  })

  it('an active or retired bom cannot be opened for editing, with an explanation', async () => {
    for (const status of [3, 4]) {
      state.bom = bom(status)
      state.error.mockReset()
      const { unmount } = renderPage('/production/boms/5?edit=1')
      await waitFor(() => expect(state.error).toHaveBeenCalled())
      expect(state.error.mock.calls[0][0]).toContain('lập bản sửa')
      expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull()
      unmount()
    }
  })

  it('an active bom with no open production order opens for users who can also approve', async () => {
    state.perms.add('bom.approve')
    state.bom = { ...bom(3), in_production: false }
    renderPage('/production/boms/5')
    fireEvent.click(screen.getByRole('button', { name: 'Sửa' }))
    expect(await screen.findByText(/biểu mẫu sửa/)).toBeInTheDocument()
  })

  it('an active bom still used by an open production order stays closed and says why', async () => {
    state.perms.add('bom.approve')
    state.bom = { ...bom(3), in_production: true }
    renderPage('/production/boms/5')
    fireEvent.click(screen.getByRole('button', { name: 'Sửa' }))
    await waitFor(() => expect(state.error).toHaveBeenCalled())
    expect(state.error.mock.calls[0][0]).toContain('đơn sản xuất')
    expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull()
  })

  it('the Sửa button in view mode switches to the editor', async () => {
    renderPage('/production/boms/5')
    fireEvent.click(screen.getByRole('button', { name: 'Sửa' }))
    expect(await screen.findByText(/biểu mẫu sửa/)).toBeInTheDocument()
  })

  it('a failed reload does not open the editor on stale data', async () => {
    state.refetch.mockResolvedValue({ data: undefined })
    renderPage('/production/boms/5?edit=1')
    await waitFor(() => expect(state.error).toHaveBeenCalled())
    expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull()
  })

  it('a malformed id shows the invalid-link message and edits nothing', () => {
    renderPage('/production/boms/abc?edit=1')
    expect(screen.getByText(/không hợp lệ/)).toBeInTheDocument()
    expect(state.refetch).not.toHaveBeenCalled()
  })

  //  Rà mã N2: `refetch` lỗi mạng vẫn trả dữ liệu cũ trong bộ nhớ đệm; coi đó là bản mới thì biểu mẫu khởi từ chữ ký cũ.
  it('N2: a refetch that failed (but still carries cached data) is NOT treated as a fresh bom', async () => {
    state.refetch.mockResolvedValue({ data: state.bom, isError: true, isRefetchError: true })
    renderPage('/production/boms/5?edit=1')
    await waitFor(() => expect(state.error).toHaveBeenCalled())
    expect(state.error.mock.calls[0][0]).toContain('kiểm tra mạng')
    expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull()
  })

  //  Rà mã N3: chế độ sửa từng mất đo thời lượng xem công thức và dòng thông báo của CR-818.
  it('N3: the page owns the formula-view timing (by bom id) and tells the editor it is being timed', async () => {
    state.timing = true
    renderPage('/production/boms/5?edit=1')
    expect(await screen.findByText('biểu mẫu sửa (đang đo)')).toBeInTheDocument()
    expect(state.timingIds.every((id) => id === 5)).toBe(true)
  })

  //  Rà mã N4: `editing` từng sống sót khi `:id` đổi, mở biểu mẫu sửa trên một bản khác (có thể là bản hiệu lực).
  it('N4: moving to another bom id leaves edit mode', async () => {
    renderPage('/production/boms/5?edit=1')
    expect(await screen.findByText(/biểu mẫu sửa/)).toBeInTheDocument()
    state.bom = bom(3)
    fireEvent.click(screen.getByText('sang bản 6'))
    await waitFor(() => expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull())
    expect(screen.getByRole('button', { name: 'Sửa' })).toBeInTheDocument()
  })

  it('N4: an active bom never gets the editor even if the page state says editing', async () => {
    renderPage('/production/boms/5')
    fireEvent.click(screen.getByRole('button', { name: 'Sửa' }))
    expect(await screen.findByText(/biểu mẫu sửa/)).toBeInTheDocument()
    state.bom = bom(3)
    state.refetch.mockResolvedValue({ data: state.bom })
    fireEvent.click(screen.getByText('sang bản 6'))
    await waitFor(() => expect(screen.queryByText(/biểu mẫu sửa/)).toBeNull())
  })
})
