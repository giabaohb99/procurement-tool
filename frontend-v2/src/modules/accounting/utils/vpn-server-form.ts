import { VPN_ORG_KIND_CODE } from '@/shared/constants/statuses'
import type { VpnServer, VpnServerCreateBody, VpnServerUpdateBody } from '../types/vpn'

/** Cổng mặc định khi thêm máy chủ — máy kế toán chạy SQL Server (MISA). */
export const VPN_DEFAULT_PORT = '1433'

/** Giá trị ô nhập của biểu mẫu máy chủ. `port` giữ dạng CHUỖI như người gõ; trống = không khai cổng. */
export interface VpnServerFormValues {
  name: string
  host: string
  port: string
  description: string
  companyIds: number[]
  departmentIds: number[]
}

export function emptyVpnServerForm(): VpnServerFormValues {
  return { name: '', host: '', port: VPN_DEFAULT_PORT, description: '', companyIds: [], departmentIds: [] }
}

/** Tách phạm vi của máy chủ thành hai danh sách id theo loại (1 công ty · 2 phòng ban), bỏ trùng, giữ thứ tự gặp. */
export function splitVpnServerScopes(scopes: VpnServer['scopes'] | null | undefined) {
  const companyIds: number[] = []
  const departmentIds: number[] = []
  for (const s of scopes ?? []) {
    const bucket =
      s.kind === VPN_ORG_KIND_CODE.COMPANY ? companyIds : s.kind === VPN_ORG_KIND_CODE.DEPARTMENT ? departmentIds : null
    if (bucket && s.id > 0 && !bucket.includes(s.id)) bucket.push(s.id)
  }
  return { companyIds, departmentIds }
}

/** Dựng giá trị biểu mẫu SỬA từ một dòng bảng máy chủ. */
export function vpnServerToForm(server: VpnServer): VpnServerFormValues {
  return {
    name: server.name,
    host: server.host,
    port: server.port ? String(server.port) : '',
    description: server.description ?? '',
    ...splitVpnServerScopes(server.scopes),
  }
}

/** Trống = `null`; chuỗi không phải số nguyên 1..65535 = `NaN` (để `validate` bắt). */
function parsePort(raw: string): number | null {
  const text = raw.trim()
  if (!text) return null
  if (!/^\d+$/.test(text)) return Number.NaN
  const port = Number(text)
  return port >= 1 && port <= 65535 ? port : Number.NaN
}

/** Câu lỗi đầu tiên của biểu mẫu, rỗng = hợp lệ. Trần độ dài khớp schema backend (255). */
export function validateVpnServerForm(v: VpnServerFormValues): string {
  if (!v.name.trim()) return 'Nhập tên máy chủ.'
  if (v.name.trim().length > 255) return 'Tên máy chủ tối đa 255 ký tự.'
  if (!v.host.trim()) return 'Nhập địa chỉ (IP hoặc tên máy).'
  if (v.host.trim().length > 255) return 'Địa chỉ tối đa 255 ký tự.'
  if (Number.isNaN(parsePort(v.port))) return 'Cổng phải là số nguyên từ 1 đến 65535.'
  if (v.description.trim().length > 255) return 'Mô tả tối đa 255 ký tự.'
  if (v.companyIds.length === 0) return 'Chọn ít nhất một công ty.'
  return ''
}

export function toVpnServerCreateBody(v: VpnServerFormValues): VpnServerCreateBody {
  return {
    name: v.name.trim(),
    host: v.host.trim(),
    port: parsePort(v.port),
    description: v.description.trim(),
    company_ids: [...v.companyIds],
    department_ids: [...v.departmentIds],
  }
}

const sameIds = (a: number[], b: number[]) => a.length === b.length && [...a].sort().join() === [...b].sort().join()

/**
 * Thân PATCH khi SỬA: chỉ trường đã đổi. Phạm vi gửi lên là THAY TOÀN BỘ nên đổi một bên (công ty / phòng ban) thì gửi
 * cả hai — khỏi để webvpn hiểu nhầm. Không đổi gì = `{}` (nơi gọi bỏ qua, khỏi gửi lệnh rỗng sang webvpn).
 */
export function toVpnServerUpdateBody(v: VpnServerFormValues, before: VpnServerFormValues): VpnServerUpdateBody {
  const next = toVpnServerCreateBody(v)
  const prev = toVpnServerCreateBody(before)
  const body: VpnServerUpdateBody = {}
  if (next.name !== prev.name) body.name = next.name
  if (next.host !== prev.host) body.host = next.host
  if (next.port !== prev.port) body.port = next.port
  if (next.description !== prev.description) body.description = next.description
  if (!sameIds(next.company_ids, prev.company_ids) || !sameIds(next.department_ids, prev.department_ids)) {
    body.company_ids = next.company_ids
    body.department_ids = next.department_ids
  }
  return body
}

/**
 * Câu lỗi của nhãn tên miền, rỗng = hợp lệ. Webvpn nhận NHÃN (`misa`) rồi tự ghép vùng DNS, nên chặn sẵn tên miền đầy
 * đủ / ký tự lạ ở đây — đỡ một vòng gửi sang webvpn chỉ để bị từ chối. Luật nhãn DNS: 1..63 ký tự a-z 0-9 và gạch
 * ngang, không mở / đóng bằng gạch ngang.
 */
export function validateVpnDomainLabel(raw: string): string {
  const label = raw.trim().toLowerCase()
  if (!label) return 'Nhập nhãn tên miền.'
  if (label.includes('.')) return 'Chỉ nhập nhãn (vd misa), không nhập tên miền đầy đủ.'
  if (label.length > 63) return 'Nhãn tối đa 63 ký tự.'
  if (!/^[a-z0-9]([a-z0-9-]*[a-z0-9])?$/.test(label)) {
    return 'Nhãn chỉ gồm chữ không dấu, số và gạch ngang, không bắt đầu / kết thúc bằng gạch ngang.'
  }
  return ''
}
