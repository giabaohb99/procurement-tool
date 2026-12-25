import { describe, expect, it } from 'vitest'

import type { ModuleNavItem } from '@/app/router/module-definition'
import { allModules } from '@/app/router/module-registry'
import { appRoutes } from '@/shared/constants/app-routes'
import { REPORT_KEY } from '@/shared/constants/statuses'

import { reportModule } from '../routes'
import { REPORT_CATALOG } from './report-catalog'

/**
 * Dàn phẳng menu (kể cả mục con) của mọi phân hệ trừ Báo cáo, kèm khóa quyền
 * THỰC SỰ gác mục đó: mục không khai `entity` (vd "Văn bản" — cố ý, xem
 * `modules/document/routes.tsx`) thì chỉ còn khóa của PHÂN HỆ gác.
 */
function flattenSourceNav(): (ModuleNavItem & { gates: (string | undefined)[] })[] {
  return allModules
    .filter((m) => m.id !== 'report')
    .flatMap((m) => {
      //  Mục mở cho NHIỀU khóa (`entities`, vd Chi tiết YC mua hàng: `report` HOẶC `purchase_request`,
      //  bao-CR-739) thì khóa của báo cáo chỉ cần nằm trong số đó.
      const walk = (items: ModuleNavItem[]): (ModuleNavItem & { gates: (string | undefined)[] })[] =>
        items.flatMap((i) => [{ ...i, gates: i.entity ? [i.entity] : i.entities ?? [m.entity] }, ...walk(i.children ?? [])])
      return walk(m.nav)
    })
}

/**
 * Báo cáo mà trang BẢNG gốc gác bằng khóa KHÁC khóa của báo cáo — chỉ khi phân hệ gốc
 * không có màn danh sách riêng cho dữ liệu đó. Hợp đồng lao động (khóa 17) nằm ở tab của
 * hồ sơ nhân sự, nên "Xem bảng chi tiết" mở danh sách nhân sự (`employee`) còn báo cáo
 * gác `labor_contract` như `/api/labor-contracts/summary`. Quỹ lương (khóa 21) từng nằm đây; từ
 * duoc-CR-693 nó đọc ô lương hồ sơ và gác `employee` nên không còn là ngoại lệ. Thêm dòng mới phải có lý do.
 */
const SOURCE_GATE_EXCEPTIONS: Record<number, string> = { 17: 'employee' }

describe('REPORT_CATALOG', () => {
  it('each report path lives under /report and is unique', () => {
    const paths = REPORT_CATALOG.map((r) => r.path)
    expect(new Set(paths).size).toBe(paths.length)
    for (const p of paths) expect(p.startsWith(`${appRoutes.report.root}/`)).toBe(true)
  })

  //  Cùng một trang gắn hai đường: khóa quyền bên Báo cáo lệch khóa bên phân hệ
  //  gốc là người bị chặn ở Thu mua vẫn vào được qua cửa Báo cáo (hoặc ngược lại).
  it('permission key matches the source module menu item for the same page', () => {
    const sourceNav = flattenSourceNav()
    for (const r of REPORT_CATALOG) {
      //  Mục CHA và mục CON có thể chung đường dẫn (vd "Nghỉ phép" gom 4 khóa ›
      //  "Đơn nghỉ phép" khai `leave_request`) — lấy mục khai khóa RIÊNG, nó mới
      //  là khóa gác thật của trang đó.
      const matches = sourceNav.filter((i) => i.path === r.sourcePath && !i.crossModule)
      const src = matches.find((i) => i.entity || i.entities) ?? matches[0]
      expect(src, `thiếu mục menu gốc cho ${r.sourcePath}`).toBeDefined()
      expect(src?.gates).toContain(SOURCE_GATE_EXCEPTIONS[r.key] ?? r.entity)
    }
  })

  it('every report has a menu item and a route in the Report module', () => {
    const navPaths = reportModule.nav.map((i) => i.path)
    const routePaths = reportModule.routes.map((r) => r.path)
    for (const r of REPORT_CATALOG) {
      expect(navPaths).toContain(r.path)
      expect(routePaths).toContain(r.path)
    }
  })

  it('overview is gated by the union of every report key, so no report leaves it hidden', () => {
    const overview = reportModule.nav.find((i) => i.path === appRoutes.report.root)
    expect(new Set(overview?.entities)).toEqual(new Set(REPORT_CATALOG.map((r) => r.entity)))
  })

  it('every loader resolves to a real component', async () => {
    for (const r of REPORT_CATALOG) expect(typeof (await r.load())).toBe('function')
  }, 120_000) //  Nạp hết mọi trang báo cáo: lượt biên dịch đầu (chạy cả bộ, máy chậm) vượt 5 giây mặc định.

  //  Khóa `ReportKey` sinh từ backend (`REPORT_KEY` trong `statuses.ts`) phải
  //  khớp 1-1 với `key` khai trong danh mục FE — thiếu/thừa một khóa ở bên nào
  //  thì gác kép mở sai cửa (ẩn báo cáo có thật, hoặc hiện báo cáo không tồn tại
  //  ở backend) mà không có lỗi biên dịch nào bắt được, vì cả hai đều là số.
  describe('key (ReportKey backend) đồng bộ với statuses.ts', () => {
    it('mỗi key duy nhất trong danh mục, không trùng/không tái dùng', () => {
      const keys = REPORT_CATALOG.map((r) => r.key)
      expect(new Set(keys).size).toBe(keys.length)
    })

    it('tập key khớp hệt tập REPORT_KEY sinh từ backend (không thiếu, không thừa)', () => {
      const catalogKeys = new Set(REPORT_CATALOG.map((r) => String(r.key)))
      const backendKeys = new Set(REPORT_KEY.map((o) => o.value))
      expect(catalogKeys).toEqual(backendKeys)
    })

    it('nhãn khớp nhãn REPORT_KEY — hai nơi đặt tên lệch thì người gán báo cáo đọc nhãn sai', () => {
      for (const r of REPORT_CATALOG) {
        const backendLabel = REPORT_KEY.find((o) => o.value === String(r.key))?.label
        expect(backendLabel, `thiếu ReportKey ${r.key} ở statuses.ts`).toBeDefined()
        expect(r.label).toBe(backendLabel)
      }
    })

    it('mục menu của MỖI báo cáo gác đúng một khóa reportKeys == [key]', () => {
      for (const r of REPORT_CATALOG) {
        const item = reportModule.nav.find((i) => i.path === r.path)
        expect(item?.reportKeys).toEqual([r.key])
      }
    })

    it('mục Tổng quan mang đủ mọi khóa (union) để không ai bị chặn oan khỏi cả trang', () => {
      const overview = reportModule.nav.find((i) => i.path === appRoutes.report.root)
      expect(new Set(overview?.reportKeys)).toEqual(new Set(REPORT_CATALOG.map((r) => r.key)))
    })
  })
})
