import { describe, expect, it } from 'vitest'

//  Mã nguồn dạng chữ của mọi tệp giao diện (trừ bài kiểm), để soát cả cây một lượt.
const sources = import.meta.glob(['/src/**/*.{ts,tsx}', '!/src/**/*.test.{ts,tsx}'], {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>

describe('creating a warehouse (bao-CR-810 part B)', () => {
  //  Phần A cho POST /api/warehouses từ chối tạo kho mới (kho vật lý tạo qua POST /api/stock/sites, kho con qua
  //  POST /api/stock/sites/{id}/subs). Màn danh mục cũ dựng form CRUD khai báo với endpoint đó; màn đã gỡ, bài này
  //  canh không ai dựng lại một nút Thêm kho gọi đường cũ.
  it('has no screen that posts to the old /api/warehouses route or builds a CRUD form on it', () => {
    expect(Object.keys(sources).length).toBeGreaterThan(100)
    const oldRoute = String.raw`['"\x60]/api/warehouses['"\x60]`
    const postOld = new RegExp(String.raw`apiPost\s*(<[^>]*>)?\s*\(\s*` + oldRoute)
    const crudOnOld = new RegExp(String.raw`endpoint\s*:\s*` + oldRoute)
    const offenders = Object.entries(sources)
      .filter(([, code]) => postOld.test(code) || crudOnOld.test(code))
      .map(([path]) => path)
    expect(offenders).toEqual([])
  })
})
