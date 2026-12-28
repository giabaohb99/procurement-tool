import { Check, LoaderCircle, Users } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { useAuth } from '@/core/auth/use-auth'
import { Button } from '@/shared/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { DEMO_ACCOUNTS, type DemoAccount } from './demo-accounts'

/**
 * Máy lập trình (`npm run dev`) thì `DEV` đã bật sẵn, khỏi khai gì thêm. Bản đóng
 * gói — kể cả bản chạy trên máy chủ DEV — `DEV` là `false`, nên phải có công tắc
 * riêng: `VITE_DEVELOPER_MODE=dev` truyền vào lúc build. Cố ý dùng ĐÚNG tên biến
 * của bản v1 (`frontend/src/layouts/AppLayout.tsx`) để một dòng duy nhất trong
 * `.env.dev` bật menu này cho cả hai app.
 */
const SHOW_DEV_MENU = import.meta.env.DEV || import.meta.env.VITE_DEVELOPER_MODE === 'dev'

/**
 * ĐỔI TÀI KHOẢN NHANH — **chỉ có ở bản chạy DEV**, để trình diễn.
 *
 * Demo phân quyền phải cho người xem thấy CÙNG MỘT MÀN HÌNH đổi ra sao theo vai
 * trò. Đăng xuất rồi gõ lại tài khoản mật khẩu mỗi lần là mất mạch nói chuyện, mà
 * người trình bày cũng phải nhớ chín cặp tài khoản.
 *
 * ⚠️ Không bao giờ được lọt vào bản build thật: cả hai vế của `HIEN_MENU_DEV` đều
 * là hằng số Vite thay lúc build, nên ở prod (không khai `VITE_DEVELOPER_MODE`)
 * nó gập thành `false` ngay lúc đóng gói, dòng canh dưới thành `if (true) return
 * null` và Rollup cắt luôn cả phần thân lẫn mô-đun `demo-accounts` chứa mật khẩu.
 * Sửa component này thì phải build lại và `grep` mật khẩu trong `dist/` để chắc.
 *
 * **Đứng nguyên trang** sau khi đổi, không nhảy về màn chọn phân hệ: cái đáng
 * xem là màn hình đang mở khác đi thế nào. Bộ nhớ đệm truy vấn bị `logout()`
 * xóa sạch nên mọi thứ tự hỏi lại theo quyền mới.
 */
export function DemoAccountSwitcher() {
  const { user, login, logout } = useAuth()
  const [dangDoi, setDangDoi] = useState<string | null>(null)
  const [showHidden, setShowHidden] = useState(false)

  if (!SHOW_DEV_MENU) return null

  async function switchTo(account: DemoAccount) {
    if (account.username === user?.emp_code) return
    setDangDoi(account.username)
    try {
      //  Đăng xuất trước để xóa token cũ và bộ nhớ đệm truy vấn — không thì màn
      //  hình đang mở còn hiện dữ liệu của người trước trong khoảnh khắc đầu,
      //  đúng lúc người xem đang nhìn chằm chằm vào nó. Đăng xuất làm `ProtectedRoute` chuyển sang /login KÈM trang
      //  đang mở (`state.from`); đăng nhập xong `AuthLayout` quay lại đúng trang đó (tài khoản mới không có quyền thì
      //  cổng quyền của route đưa về trang chủ).
      logout()
      await login({ username: account.username, password: account.password })
      //  Họ và tên lấy từ store SAU khi login (user trong closure là bản cũ).
      const fullName = useAuthStore.getState().user?.full_name || account.label
      toast.success(`Welcome ${fullName}!`)
    } catch {
      toast.error(`Không đăng nhập được ${account.username} — kiểm lại dữ liệu seed`)
    } finally {
      setDangDoi(null)
    }
  }

  const accounts = showHidden ? DEMO_ACCOUNTS : DEMO_ACCOUNTS.filter((row) => !row.hidden)
  const hiddenCount = DEMO_ACCOUNTS.filter((row) => row.hidden).length
  const nhom = [...new Set(accounts.map((row) => row.group))]

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className="relative text-muted-foreground hover:text-foreground"
          title="Đổi tài khoản nhanh (chỉ có ở bản DEV)"
        >
          {dangDoi ? (
            <LoaderCircle className="size-5 animate-spin" />
          ) : (
            <Users className="size-5" />
          )}
          {/*  Chấm vàng nhắc đây là thứ của bản DEV, không phải chức năng thật. */}
          <span className="absolute top-1 right-1 size-1.5 rounded-full bg-amber-500" />
        </Button>
      </DropdownMenuTrigger>

      {/*  Cao tối đa 70% màn hình rồi cuộn: danh sách dài (gần năm chục tài khoản, riêng pháp nhân con
           đã 12), để tự do thì menu dài quá màn và mất mấy dòng cuối. */}
      <DropdownMenuContent
        align="end"
        sideOffset={8}
        className="max-h-[70dvh] w-72 overflow-y-auto"
      >
        <DropdownMenuLabel className="flex items-center justify-between gap-2 font-normal">
          <span className="font-semibold">Đổi tài khoản nhanh</span>
          <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
            DEV
          </span>
        </DropdownMenuLabel>
        <p className="px-2 pb-1.5 text-xs text-muted-foreground">
          Đứng nguyên trang, chỉ đổi người đăng nhập.
        </p>

        {nhom.map((ten) => (
          <div key={ten}>
            <DropdownMenuSeparator />
            <DropdownMenuLabel className="py-1 text-[11px] font-semibold tracking-wider text-muted-foreground uppercase">
              {ten}
            </DropdownMenuLabel>
            {accounts.filter((row) => row.group === ten).map((row) => {
              const isCurrent =
                row.username === user?.emp_code ||
                row.username === user?.email ||
                row.username === user?.full_name
              return (
                <DropdownMenuItem
                  key={row.username}
                  disabled={Boolean(dangDoi)}
                  onSelect={(event) => {
                    //  Giữ menu mở tới lúc đăng nhập xong thì người trình bày
                    //  thấy được vòng xoay, khỏi tưởng bấm hụt.
                    event.preventDefault()
                    void switchTo(row)
                  }}
                  className="gap-2"
                >
                  <Check className={isCurrent ? 'size-4' : 'invisible size-4'} />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-[13px] font-medium">{row.label}</span>
                    <span className="block truncate text-[11px] text-muted-foreground">
                      {row.username}
                      {row.hint && ` · ${row.hint}`}
                    </span>
                  </span>
                  {dangDoi === row.username && (
                    <LoaderCircle className="size-3.5 shrink-0 animate-spin" />
                  )}
                </DropdownMenuItem>
              )
            })}
          </div>
        ))}

        <DropdownMenuSeparator />
        <DropdownMenuItem
          onSelect={(event) => {
            //  Giữ menu mở để thấy ngay các dòng vừa hiện.
            event.preventDefault()
            setShowHidden((value) => !value)
          }}
          className="text-xs text-muted-foreground"
        >
          {showHidden ? 'Ẩn bớt tài khoản ít dùng' : `Hiện thêm ${hiddenCount} tài khoản đã ẩn`}
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
