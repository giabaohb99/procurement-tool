import { getMockDb } from '../mock/mock-db'
import type { MockComment, MockEntity, MockFile } from '../mock/mock-types'
import { MockApiError, mockDelay } from '../mock/mock-util'

/**
 * Dữ liệu mẫu cho bốn thẻ chung (Trao đổi, Tệp đính kèm). Khi nối API thật, các thẻ chuyển sang component có
 * sẵn của hệ (DocumentComments, DocumentAttachmentsCard) đọc đường chung theo loại chứng từ (hợp đồng 8.4), nên
 * ở đây chỉ có nhánh mẫu.
 */
const MOCK_ME = 'Chuyên viên Sản xuất 1'

export async function listMockComments(entity: MockEntity, entityId: number): Promise<MockComment[]> {
  await mockDelay()
  return getMockDb().comments.filter((c) => c.entity === entity && c.entity_id === entityId)
}

export async function addMockComment(entity: MockEntity, entityId: number, body: string): Promise<void> {
  await mockDelay()
  if (!body.trim()) throw new MockApiError('Nội dung trao đổi đang trống')
  const db = getMockDb()
  const id = db.comments.reduce((max, c) => Math.max(max, c.id), 0) + 1
  db.comments.push({ id, entity, entity_id: entityId, by_name: MOCK_ME, at: new Date().toISOString().slice(0, 19), body: body.trim() })
}

export async function listMockFiles(entity: MockEntity, entityId: number): Promise<MockFile[]> {
  await mockDelay()
  return getMockDb().files.filter((f) => f.entity === entity && f.entity_id === entityId)
}

/** Nhãn loại tệp (hợp đồng 8.4). */
export const FILE_TYPE_LABEL: Record<string, string> = {
  processor_order: 'Đơn gửi nơi gia công',
  invoice: 'Hóa đơn',
  handover: 'Biên bản giao nhận',
  stock_receipt: 'Phiếu nhập kho',
  mockup: 'Mockup',
  other: 'Khác',
}
