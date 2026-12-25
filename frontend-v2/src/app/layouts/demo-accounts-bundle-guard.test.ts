import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'

/**
 * Lớp canh lọt mật khẩu `scripts/kiem-bundle-khong-lo-mat-khau.mjs` chỉ quét những chuỗi ghi trong mảng `CAM`. Thêm nhóm tài
 * khoản demo mà quên ghi vào `CAM` thì bản build lỡ mang danh sách theo cũng không ai biết (nhiều nhóm có mật khẩu chính là
 * mã). Bài này đọc thẳng hai tệp, chỉ so TÊN ĐĂNG NHẬP, không đọc, không in mật khẩu.
 */

//  `admin` là chữ thường gặp trong bản build (tên quyền, đường dẫn): quét là báo nhầm. Mật khẩu của nó không theo mã.
const NOT_SCANNED = new Set(['admin'])

const root = process.cwd()

function usernames(): string[] {
  const source = readFileSync(join(root, 'src/app/layouts/demo-accounts.ts'), 'utf8')
  return [...source.matchAll(/username:\s*'([^']+)'/g)].map((match) => match[1])
}

function guardedStrings(): Set<string> {
  const source = readFileSync(join(root, 'scripts/kiem-bundle-khong-lo-mat-khau.mjs'), 'utf8')
  const block = /const CAM = \[([\s\S]*?)\n\]/.exec(source)?.[1] ?? ''
  return new Set([...block.matchAll(/^\s*'([^']+)',/gm)].map((match) => match[1]))
}

describe('lớp canh lọt mật khẩu demo', () => {
  it('reads a real list from both files', () => {
    expect(usernames().length).toBeGreaterThan(40)
    expect(guardedStrings().size).toBeGreaterThan(40)
  })

  it('every demo username is in CAM of the bundle check, so a new group cannot be forgotten', () => {
    const cam = guardedStrings()
    const missing = usernames().filter((name) => !NOT_SCANNED.has(name) && !cam.has(name))
    expect(missing, 'thêm các tên đăng nhập này vào CAM ở scripts/kiem-bundle-khong-lo-mat-khau.mjs').toEqual([])
  })

  it('the not-scanned list only names accounts that still exist', () => {
    const names = new Set(usernames())
    expect([...NOT_SCANNED].filter((name) => !names.has(name))).toEqual([])
  })
})
