import { beforeEach, describe, expect, it } from 'vitest'

import { getMockDb, resetMockDb } from '../mock/mock-db'
import { MockApiError } from '../mock/mock-util'
import { getOrderPrefill, getProductionOrder, saveProductionOrder } from './production-order-api'

import { DATA_SOURCE } from './data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


beforeEach(() => resetMockDb())

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

async function saveError(promise: Promise<unknown>): Promise<MockApiError> {
  try {
    await promise
  } catch (error) {
    return error as MockApiError
  }
  throw new Error('lẽ ra phải lỗi')
}

describe('Trang tạo, sửa đơn (dữ liệu mẫu, mục 6.3)', () => {
  it('điền sẵn: gợi ý nơi gia công, công ty của dòng đầu; bỏ qua mã dòng không có', async () => {
    const prefill = await getOrderPrefill([2701, 999999, 2702])
    expect(prefill.lines.map((line) => line.request_code)).toEqual(['YCSX00027', 'YCSX00027'])
    expect(prefill.suggested_company_id).toBe(prefill.lines[0].company_id)
    expect(prefill.lines[0]).toMatchObject({ product_code: 'HH-C', unit_name: expect.any(String) })
    expect((await getOrderPrefill([999999])).lines).toEqual([])
  })

  it('tạo đơn: mã DHSX + id 5 chữ số, cảnh báo vượt số mà vẫn lưu, điền sẵn trả số thô âm 100', async () => {
    const [line] = (await getOrderPrefill([2701])).lines
    const remaining = Number(line.qty_remaining)
    const saved = await saveProductionOrder(null, {
      company_id: line.company_id,
      processor_id: 2,
      order_date: '2026-12-26',
      note: '',
      lines: [{ request_line_id: 2701, product_id: line.product_id, qty_ordered: String(remaining + 100), qty_sample: '0' }],
    })
    expect(saved).toMatchObject({ id: 53, code: 'DHSX00053' })
    expect(saved.warnings?.map((w) => w.code)).toContain('over_request')
    const detail = await getProductionOrder(53)
    expect(detail).toMatchObject({ status: 10, approval_state: 1, requests: [{ code: 'YCSX00027' }] })
    expect(detail.actions).toMatchObject({ can_edit: true, can_submit: true, split_disabled_reason: 'Đơn chỉ có một dòng' })
    expect(Number((await getOrderPrefill([2701])).lines[0].qty_remaining)).toBe(-100)
  })

  it('khác công ty, khác nơi đề xuất, mã trùng: cảnh báo, không chặn', async () => {
    const [line] = (await getOrderPrefill([2701])).lines
    const otherCompany = getMockDb().companies.find((c) => c.id !== line.company_id)!.id
    const saved = await saveProductionOrder(null, {
      company_id: otherCompany,
      processor_id: 3,
      order_date: '2026-12-26',
      note: '',
      lines: [
        { request_line_id: 2701, product_id: line.product_id, qty_ordered: '1', qty_sample: '0' },
        { request_line_id: null, product_id: line.product_id, qty_ordered: '1', qty_sample: '0' },
      ],
    })
    const codes = saved.warnings?.map((w) => w.code) ?? []
    expect(codes).toEqual(expect.arrayContaining(['company_mismatch', 'duplicate_product']))
  })

  it('lỗi theo ô trả hết một lần, không tạo đơn', async () => {
    const error = await saveError(
      saveProductionOrder(null, {
        company_id: 999,
        processor_id: 0,
        order_date: '2026-12-26',
        note: '',
        lines: [{ request_line_id: null, product_id: 0, qty_ordered: '0', qty_sample: '-1' }],
      }),
    )
    expect(error).toBeInstanceOf(MockApiError)
    expect(error.message).toBe('Chọn công ty và 4 lỗi khác')
    expect(error.response.data.errors.map((e) => e.field)).toEqual([
      'company_id',
      'processor_id',
      'lines[1].product_id',
      'lines[1].qty_ordered',
      'lines[1].qty_sample',
    ])
    expect(getMockDb().orders).toHaveLength(22)
  })

  it('sửa đơn bị trả lại: đổi nơi gia công thì bảy bộ phận duyệt lại từ đầu; sửa số thì không', async () => {
    order(50).approval_state = 4
    order(50).branches[0] = { ...order(50).branches[0], state: 3, by_name: 'Người duyệt Pháp lý', at: '2026-12-25' }
    const lines = order(50).lines.map((l) => ({ id: l.id, request_line_id: l.request_line_id, product_id: l.product_id, qty_ordered: '100', qty_sample: '0' }))
    const same = await saveProductionOrder(50, { company_id: 1, processor_id: 2, order_date: '2026-12-24', note: 'x', lines })
    expect(same.approval_reset).toBe(false)
    expect(order(50).branches[0].state).toBe(3)
    const moved = await saveProductionOrder(50, { company_id: 1, processor_id: 3, order_date: '2026-12-24', note: 'x', lines })
    expect(moved.approval_reset).toBe(true)
    expect(order(50).branches.every((b) => b.state === 1)).toBe(true)
    expect(order(50).lines.map((l) => l.qty_ordered)).toEqual([100, 100])
  })

  it('sửa: thêm dòng mới, bỏ dòng cũ; dòng đã có lần nhập thì không bỏ được; đơn đã duyệt thì không sửa cả đơn', async () => {
    const saved = await saveProductionOrder(50, {
      company_id: 1,
      processor_id: 2,
      order_date: '2026-12-24',
      note: '',
      lines: [
        { id: 5002, request_line_id: 2702, product_id: 4, qty_ordered: '720', qty_sample: '0' },
        { request_line_id: null, product_id: 1, qty_ordered: '10', qty_sample: '0' },
      ],
    })
    expect(saved.code).toBe('DHSX00050')
    expect(order(50).lines.map((l) => [l.id, l.line_no])).toEqual([[5002, 1], [5003, 2]])

    expect((await saveError(saveProductionOrder(31, { company_id: 1, processor_id: 1, order_date: '', note: '', lines: [] }))).response.status).toBe(400)
    const full = { company_id: 1, processor_id: 1, order_date: '', note: '', lines: [{ request_line_id: null, product_id: 2, qty_ordered: '1', qty_sample: '0' }] }
    expect((await saveError(saveProductionOrder(31, full))).response.status).toBe(409)
    order(31).approval_state = 4
    expect(order(31).receipts.some((r) => r.order_line_id === 3101 && !r.is_cancelled)).toBe(true)
    expect((await saveError(saveProductionOrder(31, full))).message).toBe('Dòng HH-A đã có lần nhập, không bỏ được')
  })
})
