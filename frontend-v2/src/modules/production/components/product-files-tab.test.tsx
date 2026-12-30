import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Product } from '../types/product'
import { ProductFilesTab } from './product-files-tab'

const state = vi.hoisted(() => ({ perms: new Set<string>(), cards: [] as Array<Record<string, unknown>>, files: {} as Record<string, unknown[] | undefined> }))
vi.mock('@/modules/procurement/hooks/use-purchase-request-support', () => ({
  usePurchaseRequestAttachments: (entity: string) => ({ data: state.files[entity] }),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({
  DocumentAttachmentsCard: (props: { entity: string; entityId: number; canManage: boolean; title: string }) => {
    state.cards.push(props)
    return <div data-testid={props.entity}>{props.title} {props.canManage ? 'sửa được' : 'chỉ xem'}</div>
  },
}))

const wrap = (client: QueryClient, productId: number, designStatus = 0) => <QueryClientProvider client={client}><ProductFilesTab product={{ id: productId, code: 'SP', name: 'A', is_active: true, item_role: 1, design_status: designStatus } as Product} /></QueryClientProvider>

describe('ProductFilesTab', () => {
  beforeEach(() => {
    state.cards = []
    state.files = {}
    state.perms = new Set(['product.read'])
  })

  it('hai thẻ: tệp thiết kế và tệp chứng nhận, gắn đúng id mã', () => {
    render(wrap(new QueryClient(), 42))
    expect(screen.getByTestId('product_artwork')).toHaveTextContent('Tệp thiết kế (file in, bản duyệt mẫu)')
    expect(screen.getByTestId('product_certificate')).toHaveTextContent('Tệp chứng nhận')
    expect(state.cards.map((c) => c.entityId)).toEqual([42, 42])
    //  Mỗi mục chọn sẵn đúng loại của nó, không rơi vào Khác.
    expect(state.cards.map((c) => c.defaultDocType)).toEqual(['product_design', 'product_certification'])
  })

  it('thiếu product_file.write thì chỉ xem (không tải lên, không xóa)', () => {
    render(wrap(new QueryClient(), 1))
    expect(state.cards.every((c) => c.canManage === false)).toBe(true)
  })

  it('có product_file.write thì được quản lý tệp', () => {
    state.perms = new Set(['product.read', 'product_file.write'])
    render(wrap(new QueryClient(), 1))
    expect(state.cards.every((c) => c.canManage === true)).toBe(true)
  })

  it('holds the design status and its change button, moved here from the page header', () => {
    state.perms = new Set(['product.write'])
    const view = render(wrap(new QueryClient(), 1))
    expect(screen.getByRole('button', { name: 'Đặt trạng thái thiết kế' })).toBeInTheDocument()
    view.unmount()
    state.perms = new Set(['product.read'])
    render(wrap(new QueryClient(), 1, 3))
    expect(screen.getByText('Thiết kế: Đã duyệt')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Đổi thiết kế' })).toBeNull()
  })

  it('refreshes the count on the section header after a file is added, not on the first load', () => {
    const client = new QueryClient()
    const invalidate = vi.spyOn(client, 'invalidateQueries')
    const view = render(wrap(client, 1))
    state.files = { product_artwork: [{}], product_certificate: [] }
    view.rerender(wrap(client, 1))
    expect(invalidate).not.toHaveBeenCalled()
    state.files = { product_artwork: [{}], product_certificate: [{}] }
    view.rerender(wrap(client, 1))
    expect(invalidate).toHaveBeenCalledWith({ queryKey: ['production', 'product-section-summary', 1] })
  })
})
