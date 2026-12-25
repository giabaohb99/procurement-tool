import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HELP_ARTICLES, helpArticleUrl, helpCenterBase, slugify, type HelpArticleKey } from './help-articles'

/**
 * Nút Hướng dẫn chỉ đúng khi ba thứ khớp nhau: tiêu đề ghi ở `HELP_ARTICLES`, tiêu đề bài trong
 * `seed_help_kho.py`, và slug Help Center sinh từ tiêu đề đó. Lệch một ký tự là liên kết chết.
 */

function seedTitles(): Map<string, string> {
  //  Bài chạy ở thư mục frontend-v2, seed nằm ở backend/ ngay cạnh.
  const source = readFileSync(join(process.cwd(), '../backend/scripts/seed_help_kho.py'), 'utf8')
  return new Map([...source.matchAll(/^([A-Z_]+) = "([^"]+)"$/gm)].map((m) => [m[1], m[2]]))
}

/**
 * Slug do `slugify()` của seed (Python) sinh cho đúng các tiêu đề trên, chép từ kết quả chạy thật.
 * Giữ cả tên hằng ở seed để biết dòng nào ứng với bài nào.
 */
const SEED_SLUGS: Record<HelpArticleKey, [string, string]> = {
  receiving: ['NHAN', 'kho-nhan-hang-theo-don-mua-hang-dmh'],
  stockDoc: ['LAP', 'kho-lap-phieu-nhap-xuat-chuyen-dieu-chinh'],
  stock: ['XEM_TON', 'kho-xem-ton-kho-tong-ton-kho-va-man-mot-kho'],
  stockItem: ['MOT_MA', 'kho-chi-tiet-mot-ma-va-bieu-do-hang-vao-ra'],
  unitSuggestion: ['DON_VI', 'kho-dien-don-vi-cho-ma-chua-co-don-vi'],
  stockReport: ['BAO_CAO', 'kho-man-bao-cao-kho-va-o-chon-mau-bao-cao'],
  warehouse: ['THIET_LAP', 'kho-them-kho-ngan-rieng-giao-thu-kho-muc-toi-thieu'],
  stockReason: ['LOAI', 'kho-man-loai-nhap-xuat'],
}

afterEach(() => {
  vi.unstubAllEnvs()
})

describe('bài HDSD của các màn Kho', () => {
  it('reads the real title list from the seed', () => {
    expect(seedTitles().size).toBeGreaterThan(15)
  })

  it.each(Object.entries(SEED_SLUGS) as Array<[HelpArticleKey, [string, string]]>)(
    'title of %s is the seed title, word for word',
    (key, [constant]) => {
      expect(HELP_ARTICLES[key]).toBe(seedTitles().get(constant))
    },
  )

  it.each(Object.entries(SEED_SLUGS) as Array<[HelpArticleKey, [string, string]]>)(
    'slug of %s equals the slug the seed makes',
    (key, [, seedSlug]) => {
      expect(slugify(HELP_ARTICLES[key])).toBe(seedSlug)
    },
  )

  it('covers every screen key with an expected slug', () => {
    expect(Object.keys(SEED_SLUGS).sort()).toEqual(Object.keys(HELP_ARTICLES).sort())
  })

  it('handles Vietnamese marks, Đ and dashes the same way as the seed', () => {
    expect(slugify('Kho — Điền đơn vị (ĐMH)')).toBe('kho-dien-don-vi-dmh')
    expect(slugify('  --Ổ   ứng-- ')).toBe('o-ung')
  })
})

describe('địa chỉ bài', () => {
  it('gives no link when VITE_HELP_URL is empty', () => {
    vi.stubEnv('VITE_HELP_URL', '')
    expect(helpCenterBase()).toBeNull()
    expect(helpArticleUrl('receiving')).toBeNull()
  })

  it('gives no link when VITE_HELP_URL is only spaces', () => {
    vi.stubEnv('VITE_HELP_URL', '   ')
    expect(helpArticleUrl('receiving')).toBeNull()
  })

  it('joins base and slug with exactly one slash', () => {
    vi.stubEnv('VITE_HELP_URL', 'https://help.example.vn/')
    expect(helpArticleUrl('stockReason')).toBe('https://help.example.vn/kho-man-loai-nhap-xuat')
  })
})
