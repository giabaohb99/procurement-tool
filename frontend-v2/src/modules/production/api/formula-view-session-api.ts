import { isAxiosError } from 'axios'

import { apiGet, apiPost, tokenStorage } from '@/core/api'
import { env } from '@/core/config/env'
import type {
  FormulaViewBeatBody,
  FormulaViewBeatOutcome,
  FormulaViewOpenResult,
  FormulaViewStats,
} from '../types/formula-view-session'

const BASE = '/api/formula-view-sessions'

interface BeatPayload {
  accepted?: boolean
  beat_count?: number
  closed?: boolean
}

function conflictOf(details: { code?: string; beat_count?: number } | undefined): FormulaViewBeatOutcome {
  const code = details?.code
  if (code === 'closed' || code === 'seq_gap' || code === 'conflict') {
    return { kind: 'conflict', code, beatCount: Number(details?.beat_count) || 0 }
  }
  return { kind: 'error' }
}

/** Gộp trả lời HTTP (cả axios lẫn fetch) về một kết quả; không bao giờ ném. */
function outcomeOf(status: number, data: unknown): FormulaViewBeatOutcome {
  const body = (data ?? {}) as { data?: BeatPayload; error?: { details?: { code?: string; beat_count?: number } } }
  if (status === 404) return { kind: 'gone' }
  if (status === 409) return conflictOf(body.error?.details)
  if (status >= 200 && status < 300) {
    const d = body.data ?? {}
    return { kind: 'ok', accepted: d.accepted !== false, beatCount: Number(d.beat_count) || 0, closed: d.closed === true }
  }
  return { kind: 'error' }
}

/** Nhịp thường: đi qua `httpClient` (làm mới token được), nuốt mọi lỗi, không toast. */
async function postViaClient(url: string, body: FormulaViewBeatBody): Promise<FormulaViewBeatOutcome> {
  try {
    const data = await apiPost<BeatPayload>(url, body, { _silent: true } as never)
    return outcomeOf(200, { data })
  } catch (error) {
    if (isAxiosError(error) && error.response) return outcomeOf(error.response.status, error.response.data)
    return { kind: 'error' }
  }
}

/**
 * `fetch keepalive` kèm Bearer (cùng cách `core/telemetry/telemetry-queue.ts`; KHÔNG `sendBeacon` vì token không nằm trong cookie).
 * Dùng khi tab ẩn và khi rời trang: thân vài chục byte, nằm xa trần 64 KB của keepalive.
 */
async function postKeepalive(url: string, body: FormulaViewBeatBody): Promise<FormulaViewBeatOutcome> {
  const token = tokenStorage.getAccessToken()
  if (!token) return { kind: 'error' }
  try {
    const res = await fetch(`${env.apiUrl}${url}`, {
      method: 'POST',
      keepalive: true,
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify(body),
    })
    return outcomeOf(res.status, await res.json().catch(() => null))
  } catch {
    return { kind: 'error' }
  }
}

export const formulaViewSessionApi = {
  /** Mở phiên. Lỗi ném ra để bộ điều khiển bỏ im lặng (không đo). */
  open: (bomId: number) =>
    apiPost<FormulaViewOpenResult>(BASE, { bom_id: bomId }, { _silent: true } as never),
  beat: (sessionId: number, body: FormulaViewBeatBody, keepalive: boolean) =>
    (keepalive ? postKeepalive : postViaClient)(`${BASE}/${sessionId}/beat`, body),
  /** Đóng luôn bằng keepalive: người dùng đang rời trang. */
  end: (sessionId: number, body: FormulaViewBeatBody) => postKeepalive(`${BASE}/${sessionId}/end`, body),
  /** Chỉ người có `bom.read` + `bom.approve` trong phạm vi duyệt (403 / 404 ngoài phạm vi). */
  stats: (bomId: number, days: number) =>
    apiGet<FormulaViewStats>('/api/formula-view-stats', { params: { bom_id: bomId, days } }),
}

export type FormulaViewSessionApi = typeof formulaViewSessionApi
