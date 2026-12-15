import { describe, expect, it } from 'vitest'

import { extractErrorMessage } from '@/core/api'
import { humanizePermissionMessage } from './permission-message'

describe('humanizePermissionMessage (N6)', () => {
  it('turns the keeper confirm 403 into a plain sentence', () => {
    //  Chạy lại nghiệp vụ kho 15/12: thủ kho bấm Xác nhận gặp *Không có quyền: approve stock_doc*.
    expect(humanizePermissionMessage('Không có quyền: approve stock_doc')).toBe(
      'Bạn chưa được giao quyền xác nhận phiếu kho. Nhờ quản trị hệ thống cấp quyền nếu cần.',
    )
  })

  it('joins several alternatives the server accepts with hoặc', () => {
    expect(humanizePermissionMessage('Không có quyền: read stock / read stock_doc')).toBe(
      'Bạn chưa được giao quyền xem tồn kho hoặc xem phiếu kho. Nhờ quản trị hệ thống cấp quyền nếu cần.',
    )
  })

  it('still says something useful for an entity it has no name for', () => {
    expect(humanizePermissionMessage('Không có quyền: export some_new_entity')).toBe(
      'Bạn chưa được giao quyền xuất Excel ở mục này. Nhờ quản trị hệ thống cấp quyền nếu cần.',
    )
  })

  it('leaves every other message, and anything not shaped like action entity, untouched', () => {
    expect(humanizePermissionMessage('Không đủ tồn ở Agama › Bao bì')).toBe('Không đủ tồn ở Agama › Bao bì')
    expect(humanizePermissionMessage('Không có quyền: chỉ thủ kho kho đến mới nhận')).toBe(
      'Không có quyền: chỉ thủ kho kho đến mới nhận',
    )
    expect(humanizePermissionMessage('Không có quyền:')).toBe('Không có quyền:')
    expect(humanizePermissionMessage('')).toBe('')
  })

  it('is applied to every API error message shown in toasts and dialogs', () => {
    const error = { response: { data: { success: false, error: { code: 'http_403', message: 'Không có quyền: approve stock_doc' } } } }
    expect(extractErrorMessage(error)).toBe('Bạn chưa được giao quyền xác nhận phiếu kho. Nhờ quản trị hệ thống cấp quyền nếu cần.')
  })
})
