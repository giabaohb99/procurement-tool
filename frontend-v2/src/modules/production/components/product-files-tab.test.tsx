import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductFilesTab } from './product-files-tab'

const state = vi.hoisted(() => ({ perms: new Set<string>(), cards: [] as Array<Record<string, unknown>> }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({
  DocumentAttachmentsCard: (props: { entity: string; entityId: number; canManage: boolean; title: string }) => {
    state.cards.push(props)
    return <div data-testid={props.entity}>{props.title} {props.canManage ? 'sửa được' : 'chỉ xem'}</div>
  },
}))

describe('ProductFilesTab', () => {
  beforeEach(() => {
    state.cards = []
    state.perms = new Set(['product.read'])
  })

  it('hai thẻ: tệp thiết kế và tệp chứng nhận, gắn đúng id mã', () => {
    render(<ProductFilesTab productId={42} />)
    expect(screen.getByTestId('product_artwork')).toHaveTextContent('Tệp thiết kế (file in, bản duyệt mẫu)')
    expect(screen.getByTestId('product_certificate')).toHaveTextContent('Tệp chứng nhận')
    expect(state.cards.map((c) => c.entityId)).toEqual([42, 42])
  })

  it('thiếu product.write thì chỉ xem (không tải lên, không xóa)', () => {
    render(<ProductFilesTab productId={1} />)
    expect(state.cards.every((c) => c.canManage === false)).toBe(true)
  })

  it('có product.write thì được quản lý tệp', () => {
    state.perms = new Set(['product.read', 'product.write'])
    render(<ProductFilesTab productId={1} />)
    expect(state.cards.every((c) => c.canManage === true)).toBe(true)
  })
})
