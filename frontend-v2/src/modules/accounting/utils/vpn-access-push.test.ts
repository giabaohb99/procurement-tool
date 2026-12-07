import { describe, expect, it } from 'vitest'

import { VPN_SYNC_STATE_CODE } from '@/shared/constants/statuses'
import type { VpnAccessPush } from '../types/vpn'
import { VPN_OUT_OF_SCOPE_CODE, decideVpnAccessPush, getVpnSyncDot } from './vpn-access-push'

const ctx = { allowed: true, serverName: 'MISA', personName: 'An', canApprove: false, forcedOutOfScope: false }
const push = (over: Partial<VpnAccessPush>): VpnAccessPush => ({ status: 'applied', code: '', message: '', ...over })

describe('decideVpnAccessPush', () => {
  it('says what was switched when webvpn applied it (or nothing needed sending)', () => {
    expect(decideVpnAccessPush(push({}), ctx)).toEqual({ kind: 'success', message: 'Đã bật quyền MISA cho An' })
    expect(decideVpnAccessPush(push({ status: 'skipped' }), { ...ctx, allowed: false }).message).toBe(
      'Đã tắt quyền MISA cho An',
    )
    //  Máy chủ cũ chưa trả `push`: không được coi là lỗi.
    expect(decideVpnAccessPush(undefined, ctx).kind).toBe('success')
  })

  it('warns, not errors, when the change is saved but webvpn was unreachable', () => {
    expect(decideVpnAccessPush(push({ status: 'failed', message: 'timeout' }), ctx)).toEqual({
      kind: 'warning',
      message: 'Đã lưu, chưa gửi được sang webvpn — hệ thống sẽ gửi lại',
    })
  })

  it('asks an approver before granting outside the server scope', () => {
    const out = push({ status: 'rejected', code: VPN_OUT_OF_SCOPE_CODE, message: 'ngoài phạm vi' })
    const asked = decideVpnAccessPush(out, { ...ctx, canApprove: true })
    expect(asked.kind).toBe('confirm-out-of-scope')
    expect(asked.message).toContain('máy chủ MISA')
  })

  it('never loops the out-of-scope question and never offers it to non-approvers', () => {
    const out = push({ status: 'rejected', code: VPN_OUT_OF_SCOPE_CODE, message: 'ngoài phạm vi' })
    expect(decideVpnAccessPush(out, ctx)).toEqual({ kind: 'error', message: 'Webvpn từ chối: ngoài phạm vi' })
    expect(decideVpnAccessPush(out, { ...ctx, canApprove: true, forcedOutOfScope: true }).kind).toBe('error')
    //  Tắt quyền thì không có chuyện "vẫn cấp" — câu hỏi đó vô nghĩa.
    expect(decideVpnAccessPush(out, { ...ctx, allowed: false, canApprove: true }).kind).toBe('error')
  })

  it('always gives a readable reason for other refusals, even an empty one', () => {
    expect(decideVpnAccessPush(push({ status: 'rejected', code: 'x', message: 'máy đã ngừng' }), ctx).message).toBe(
      'Webvpn từ chối: máy đã ngừng',
    )
    expect(decideVpnAccessPush(push({ status: 'rejected', code: 'server_inactive', message: '  ' }), ctx).message).toBe(
      'Webvpn từ chối: server_inactive',
    )
    expect(decideVpnAccessPush(push({ status: 'rejected' }), ctx).message).toBe('Webvpn từ chối: không rõ lý do')
  })
})

describe('getVpnSyncDot', () => {
  it('marks waiting and failed sends amber, refusals red, synced cells nothing', () => {
    expect(getVpnSyncDot(VPN_SYNC_STATE_CODE.PENDING_PUSH)?.tone).toBe('pending')
    expect(getVpnSyncDot(VPN_SYNC_STATE_CODE.PUSH_FAILED)).toEqual({ tone: 'pending', label: 'Chờ gửi sang webvpn' })
    expect(getVpnSyncDot(VPN_SYNC_STATE_CODE.PUSH_REJECTED)).toEqual({
      tone: 'rejected',
      label: 'Webvpn đã từ chối lần đổi gần nhất',
    })
    for (const state of [VPN_SYNC_STATE_CODE.SYNCED, 0, 99, null, undefined]) expect(getVpnSyncDot(state)).toBeNull()
  })
})
