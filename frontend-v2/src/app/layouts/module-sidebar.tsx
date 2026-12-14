import { useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { ChevronDown } from 'lucide-react'

import type { ErpModule, ModuleNavItem } from '@/app/router/module-definition'
import { isNavItemHidden, visibleNavItems } from '@/app/router/module-visibility'
import { useNavContext, usePermission } from '@/core/authorization/use-permission'
import { env } from '@/core/config/env'
import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import {
  Collapsible,
  CollapsibleContent,
} from '@/shared/ui/collapsible'
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarMenuSub,
  SidebarMenuSubButton,
  SidebarMenuSubItem,
  useSidebar,
} from '@/shared/ui/sidebar'
import { buildNavSections, isNavItemOnPath } from './build-nav-sections'
import { SidebarResizeHandle } from './sidebar-resize-handle'
import { SidebarVersionFooter } from './sidebar-version-footer'

/**
 * Lớp sơn đè lên `SidebarMenuButton` mặc định của shadcn. Để ở đây (không sửa
 * `shared/ui/sidebar.tsx`) vì đó là component dùng chung — sửa gốc là đổi luôn
 * mọi sidebar sau này.
 *
 * Khác bản mặc định: cao hơn (h-10), viên thuốc bo tròn hẳn, chữ to hơn và icon
 * size-5 cho dễ nhắm. Mục đang mở tô nền xanh nhạt + chữ xanh đậm — đủ nổi để
 * liếc một cái là biết mình đang ở đâu.
 *
 * Chế độ thu gọn không phải lo: biến thể gốc đã ép `size-8!` (có `!`) nên luôn
 * thắng h-10/px-3 ở đây.
 */
const navItemClass = [
  // Bo góc vừa phải (`rounded-lg`), không bo tròn hẳn: viên thuốc tròn trịa nhìn
  // lạc khỏi phần còn lại của giao diện — thẻ, nút, ô nhập đều dùng bo góc nhỏ.
  'h-9 gap-3 rounded-lg px-3 text-sm font-medium text-sidebar-foreground/80',
  //  `relative`: mốc cho huy hiệu khi menu thu gọn (đè góc biểu tượng) — xem chỗ vẽ `item.badge`.
  'relative',
  '[&>svg]:size-5 [&>svg]:text-sidebar-foreground/50',
  //  Nền hover pha từ chính MÀU CHỮ của menu, không lấy `--sidebar-accent`.
  //
  //  ⚠️ `sidebar-accent` là màu NHẤN và nhiều bảng màu đặt nó rực hẳn (Starry
  //  Night nền tối để #ffe066 vàng chanh) — tô đục cả một mục menu thì rê chuột
  //  qua là hiện một thanh vàng chóe, chẳng liên quan gì tới phần còn lại. Lỗi
  //  thấy được 27/08/2026.
  //
  //  Pha alpha từ `--sidebar-foreground` thì tự đúng ở cả hai chế độ nền: menu
  //  sáng có chữ tối nên ra vệt xám nhạt, menu tối có chữ sáng nên ra vệt hửng
  //  lên. Và nó TRUNG TÍNH nên không đá nhau với nền màu nhấn của mục đang mở
  //  ngay bên dưới.
  'hover:bg-sidebar-foreground/10 hover:text-sidebar-foreground hover:[&>svg]:text-sidebar-foreground/70',
  //  Lúc ĐANG NHẤN chuột. Phải khai riêng vì `SidebarMenuButton` gốc của shadcn
  //  có sẵn `active:bg-sidebar-accent` — ghi đè `hover:` thôi là chưa đủ, bấm
  //  vào mục menu vẫn lóe một nhịp vàng chóe rồi mới đổi lại (lỗi 27/08/2026).
  //  Đậm hơn hover một bậc để có cảm giác "đã ăn cú bấm".
  'active:bg-sidebar-foreground/15 active:text-sidebar-foreground',
  //  Mục ĐANG MỞ: viên nền + màu chữ lấy từ MỘT cặp token riêng
  //  `--sidebar-active` / `--sidebar-active-foreground`.
  //
  //  ⚠️ KHÔNG viết cứng `bg-primary/10` như trước. Phủ 10% alpha thì đo trên cả
  //  42 bảng màu × 2 chế độ nền, vệt nền so với nền menu **cao nhất chỉ 1.31:1**
  //  (thấp nhất 1.04) — nghĩa là với bảng màu nhập từ ngoài, mục đang mở gần như
  //  không nhìn thấy (lỗi thấy được 27/08/2026 trên bảng màu Claude).
  //
  //  Cặp token nói trên để mỗi bảng màu tự quyết: bảng màu DEGO khai tay một vệt
  //  nhạt (xanh lơ tô đặc thì chói quá), bảng màu tweakcn thì `build-theme-css.ts`
  //  suy ra viên TÔ ĐẶC từ `sidebar-primary` như bản gốc của họ. Tầng này không
  //  cần biết bảng màu chọn kiểu nào.
  'data-[active=true]:bg-sidebar-active data-[active=true]:font-semibold',
  'data-[active=true]:text-sidebar-active-foreground',
  //  Icon KHÔNG khai màu riêng — để nó thừa hưởng màu chữ, không thì nó giữ
  //  `text-sidebar-foreground/50` của dòng trên và mờ tịt trên viên nền.
  'data-[active=true]:[&>svg]:text-current',
  //  Rê chuột / nhấn vào chính mục đang mở thì GIỮ NGUYÊN viên nền của nó. Không
  //  khai thì hai luật `hover:`/`active:` ở trên thắng và mục đang mở nhấp nháy
  //  về vệt xám mỗi lần chạm tới.
  'data-[active=true]:hover:bg-sidebar-active data-[active=true]:hover:text-sidebar-active-foreground',
  'data-[active=true]:active:bg-sidebar-active data-[active=true]:active:text-sidebar-active-foreground',
].join(' ')

/** Lớp sơn cho mục con trong submenu: cùng cỡ chữ với mục cha, thụt lề chuẩn. */
const navSubItemClass = [
  'h-9 gap-2.5 rounded-lg px-2.5 text-sm font-medium text-sidebar-foreground/80',
  '[&>svg]:size-4 [&>svg]:text-sidebar-foreground/50',
  'hover:bg-sidebar-foreground/10 hover:text-sidebar-foreground hover:[&>svg]:text-sidebar-foreground/70',
  'active:bg-sidebar-foreground/15 active:text-sidebar-foreground',
  'data-[active=true]:bg-sidebar-active data-[active=true]:font-semibold',
  'data-[active=true]:text-sidebar-active-foreground',
  'data-[active=true]:[&>svg]:text-current',
  'data-[active=true]:hover:bg-sidebar-active data-[active=true]:hover:text-sidebar-active-foreground',
  'data-[active=true]:active:bg-sidebar-active data-[active=true]:active:text-sidebar-active-foreground',
].join(' ')

/** Tiêu đề nhóm: chữ nhỏ, IN HOA, giãn chữ — làm vách ngăn thị giác, không phải mục bấm được. */
const groupLabelClass =
  'px-3 text-[0.6875rem] font-semibold tracking-wider text-muted-foreground uppercase'

/**
 * Tiêu đề nhóm chứa màn đang xem: chữ xanh thương hiệu (cùng màu dòng đang sáng), in đậm, vạch xanh 3px bên trái —
 * biết ngay mình đang ở cụm nào (người chủ chốt 26/11/2026, duoc-CR-784; giao diện cũ cùng kiểu).
 */
const groupLabelActiveClass = [
  'relative font-bold text-sidebar-active-foreground',
  'before:absolute before:top-1/2 before:left-0.5 before:h-3.5 before:w-[3px] before:-translate-y-1/2',
  'before:rounded-full before:bg-sidebar-active-foreground before:content-[""]',
].join(' ')

/**
 * Menu trái của MỘT phân hệ, dựng trên `Sidebar` của shadcn — thu gọn còn icon,
 * ngăn kéo trên màn hẹp, phím tắt ⌘B và ghi nhớ trạng thái đều do nó lo sẵn.
 *
 * Đầu menu là logo, bấm vào về màn chọn phân hệ. Bên dưới là các màn hình của
 * phân hệ: mục không nhóm đứng trước (không tiêu đề), rồi tới từng nhóm theo
 * `group` khai trong `routes.tsx`. Mục không nhóm khai SAU một nhóm thì đứng đúng
 * chỗ khai, thành một khối không tiêu đề — xem `buildNavSections`.
 */
export function ModuleSidebar({
  module,
  onResizeWidth,
}: {
  module: ErpModule
  /** Người dùng kéo xong vạch mép phải — nhận bề rộng mới (px). */
  onResizeWidth: (width: number) => void
}) {
  const { can } = usePermission()
  const navCtx = useNavContext()
  const { isMobile, setOpenMobile } = useSidebar()
  const { pathname } = useLocation()

  //  Cùng luật với màn chọn phân hệ — xem `module-visibility.ts`.
  //  ⚠️ `hidden` lọc ở ĐÂY thôi, không lọc trong `visibleNavItems`: mục ẩn vẫn
  //  phải giữ khóa quyền của nó cho `canAccessRoute`. Xem `ModuleNavItem.hidden`.
  const visibleItems = visibleNavItems(module, can, navCtx).filter((item) => !isNavItemHidden(item, can))
  //  Khối đầu (không tiêu đề) luôn có — thường là "Tổng quan"; các khối sau theo thứ tự khai báo.
  const [leadingSection, ...sections] = buildNavSections(visibleItems)

  /** Ngăn kéo trên màn hẹp phải tự đóng sau khi chọn; màn rộng thì giữ nguyên. */
  const closeOnMobile = () => {
    if (isMobile) setOpenMobile(false)
  }

  return (
    <Sidebar collapsible="icon">
      {/*
        Thu gọn: bỏ gần hết padding ngang của header. Thanh rail rộng 48px, để
        nguyên `p-2` thì logo chỉ còn 32px — chữ DEGO HOLDING nhỏ tới mức thành
        một vệt màu.
      */}
      {/*
        ⚠️ Vạch đáy dùng `border-border`, KHÔNG dùng `border-sidebar-border`.

        Vạch này và vạch đáy của thanh trên cùng (`header`, dùng `border-border`)
        nằm CÙNG một toạ độ y và nối liền nhau — mắt đọc chúng là MỘT đường kẻ
        chạy hết bề ngang màn hình. Hai token thì hai màu: bảng màu Bubblegum
        khai `--border: #d04f99` (hồng sẫm) còn `--sidebar-border: #f3e8ff` (tím
        rất nhạt), nên đường kẻ đứt màu ngay chỗ giáp menu (lỗi 27/08/2026).
        Mép phải của menu vốn đã dùng `--border` rồi, nên đây là chỗ duy nhất
        lạc token.

        `--sidebar-border` vẫn còn nguyên tác dụng ở những vạch NẰM HẲN trong
        menu (vạch ngăn nhóm, vạch thụt của menu con) — chỗ đó không nối với gì
        bên ngoài nên bám màu riêng của menu là đúng.
      */}
      <SidebarHeader className="h-14 justify-center border-b border-border group-data-[collapsible=icon]:px-0.5">
        <SidebarMenu>
          <SidebarMenuItem>
            {/*
              Logo là ảnh sẵn màu — nền hover làm bẩn nhận diện, nên tắt hẳn.
              `size-11! p-0!` đè lên biến thể gốc (`size-8! p-2!`) để ảnh dùng
              trọn bề ngang còn lại của rail.
            */}
            <SidebarMenuButton
              asChild
              tooltip="Về màn chọn phân hệ"
              className="hover:bg-transparent hover:text-current active:bg-transparent active:text-current group-data-[collapsible=icon]:size-11! group-data-[collapsible=icon]:p-0!"
            >
              <Link to={appRoutes.launcher}>
                {/* Mở rộng: logo nằm ngang. Thu gọn: bản vuông cùng bộ nhận diện. */}
                <img
                  src="/logo.svg"
                  alt={env.appName}
                  className="h-7 w-auto group-data-[collapsible=icon]:hidden"
                />
                <img
                  src="/dego-icon-collapse.png"
                  alt={env.appName}
                  className="hidden size-11 shrink-0 object-contain group-data-[collapsible=icon]:block"
                />
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>

      <SidebarContent className="gap-0 px-2 py-3">
        {/*
          Nhóm đầu KHÔNG có tiêu đề: thanh trên đã ghi tên phân hệ rồi, lặp lại
          ở đây chỉ tốn một dòng mà không thêm thông tin gì.
        */}
        <SidebarGroup className="p-0">
          <SidebarGroupContent>
            <SidebarMenu className="gap-1">
              {leadingSection.items.map((item) => (
                <NavItemRenderer key={item.path} item={item} onNavigate={closeOnMobile} />
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>

        {sections.map(({ key, label, items }) => {
          //  Nhóm chứa màn đang xem thì tiêu đề in đậm, màu chữ chính (người chủ chốt 26/11/2026).
          const hasActive = !!label && items.some((item) => isNavItemOnPath(item, pathname))
          return (
            // `mt-5` tách nhóm có tiêu đề; khối không tiêu đề (cụm Giá nguyên vật liệu sản xuất) nối liền khối trên
            // bằng `mt-1` = khoảng giữa hai mục, người chủ chốt 25/11/2026 vì khoảng hở làm menu rời rạc.
            <SidebarGroup key={key} className={cn(label ? 'mt-5' : 'mt-1', 'p-0')}>
              {label && (
                <SidebarGroupLabel
                  className={cn(groupLabelClass, hasActive && groupLabelActiveClass)}
                  data-active-group={hasActive || undefined}
                >
                  {label}
                </SidebarGroupLabel>
              )}
              <SidebarGroupContent>
                <SidebarMenu className="gap-1">
                  {items.map((item) => (
                    <NavItemRenderer key={item.path} item={item} onNavigate={closeOnMobile} />
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            </SidebarGroup>
          )
        })}
      </SidebarContent>

      {/* bao-CR-722: phiên bản đang chạy, bấm mở Có gì mới. */}
      <SidebarVersionFooter />

      {/* Vạch mép phải: kéo để đổi bề rộng, bấm để thu/mở. */}
      <SidebarResizeHandle onResize={onResizeWidth} />
    </Sidebar>
  )
}

function NavItemRenderer({
  item,
  onNavigate,
}: {
  item: ModuleNavItem
  onNavigate: () => void
}) {
  if (item.children && item.children.length > 0) {
    if (item.childrenAsTabs) {
      //  Một dòng thay cho submenu: trỏ vào mục con ĐẦU TIÊN còn lại sau khi lọc quyền (`visibleNavItems` đã lọc),
      //  sáng khi đang ở bất kỳ mục con nào. Mục con hiện thành dải tab trên trang — xem `ModuleNavItem.childrenAsTabs`.
      const flat: ModuleNavItem = {
        ...item,
        path: item.children[0].path,
        matchPaths: item.children.flatMap((c) => [c.path, ...(c.matchPaths ?? [])]),
        children: undefined,
      }
      return <NavMenuItem item={flat} onNavigate={onNavigate} />
    }
    return <NavMenuItemWithSub item={item} onNavigate={onNavigate} />
  }
  return <NavMenuItem item={item} onNavigate={onNavigate} />
}

function NavMenuItemWithSub({
  item,
  onNavigate,
}: {
  item: ModuleNavItem
  onNavigate: () => void
}) {
  const { pathname, search } = useLocation()
  const { isMobile, state, setOpenMobile } = useSidebar()
  const navigate = useNavigate()

  // Kiểm tra đường dẫn hiện tại khớp với mục cha hoặc bất kỳ mục con nào
  const isChildActive = item.children?.some(
    (c) =>
      pathname === c.path ||
      pathname.startsWith(`${c.path}/`) ||
      c.matchPaths?.some((p) => pathname === p || pathname.startsWith(`${p}/`)),
  )
  const isSelfActive =
    pathname === item.path ||
    pathname.startsWith(`${item.path}/`) ||
    item.matchPaths?.some((p) => pathname === p || pathname.startsWith(`${p}/`))

  const isAnyActive = Boolean(isSelfActive || isChildActive)
  const [prevPath, setPrevPath] = useState(pathname)
  const [isOpen, setIsOpen] = useState(isAnyActive)

  // Khi chuyển sang route con của mục này, tự động mở submenu theo khuyến nghị của React
  if (prevPath !== pathname) {
    setPrevPath(pathname)
    if (isAnyActive) {
      setIsOpen(true)
    }
  }

  const handleParentClick = () => {
    //  duoc-CR-784 (25/11/2026, người chủ báo ở Tra cứu thị trường): đang đứng ở trong mục cha thì bấm dòng cha chỉ
    //  THU / MỞ menu con tại chỗ, không chuyển trang — trước đây luôn `setIsOpen(true)` nên mở ra rồi không thu lại
    //  được. Menu thu về rail (chỉ còn biểu tượng) thì menu con không hiện, nên vẫn giữ lối cũ: đi tới mục con đầu.
    if (isAnyActive && (isMobile || state === 'expanded')) {
      setIsOpen((prev) => !prev)
      return
    }
    setIsOpen(true)
    const targetPath = item.children?.[0]?.path ?? item.path
    navigate(targetPath)
    if (isMobile) {
      setOpenMobile(false)
    }
    onNavigate()
  }

  const handleChevronClick = (e: React.MouseEvent) => {
    e.stopPropagation()
    e.preventDefault()
    setIsOpen((prev) => !prev)
  }

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen} className="group/collapsible">
      <SidebarMenuItem>
        <SidebarMenuButton
          tooltip={item.label}
          isActive={isAnyActive && (!isOpen || state === 'collapsed')}
          className={navItemClass}
          onClick={handleParentClick}
        >
          {item.icon && <item.icon />}
          <span className="truncate">{item.label}</span>
          <ChevronDown
            className={cn(
              'ml-auto size-4 shrink-0 transition-transform duration-200 group-data-[collapsible=icon]:hidden',
              !isOpen && '-rotate-90',
            )}
            onClick={handleChevronClick}
          />
        </SidebarMenuButton>
        <CollapsibleContent>
          <SidebarMenuSub className="my-1 gap-0.5">
            {/*  Mục con `hidden` (màn gom về một mục khác qua `matchPaths`) không vẽ —
                 cùng luật lọc của cấp một ở `visibleItems` phía trên. */}
            {item.children?.filter((child) => !child.hidden).map((child) => {
              const alsoActive = child.matchPaths?.some(
                (p) => pathname === p || pathname.startsWith(`${p}/`),
              )

              return (
                <SidebarMenuSubItem key={child.path}>
                  <NavLink
                    //  Đổi giữa các mục con cùng cha thì mang bộ lọc theo — xem `keepSearch`.
                    to={item.keepSearch && isAnyActive ? { pathname: child.path, search } : child.path}
                    end={child.end}
                    onClick={() => {
                      onNavigate()
                      if (isMobile) setOpenMobile(false)
                    }}
                  >
                    {({ isActive }) => (
                      <SidebarMenuSubButton
                        asChild
                        isActive={isActive || alsoActive}
                        className={navSubItemClass}
                      >
                        <span>
                          {child.icon && <child.icon />}
                          <span>{child.label}</span>
                          {child.badge && <child.badge />}
                        </span>
                      </SidebarMenuSubButton>
                    )}
                  </NavLink>
                </SidebarMenuSubItem>
              )
            })}
          </SidebarMenuSub>
        </CollapsibleContent>
      </SidebarMenuItem>
    </Collapsible>
  )
}

function NavMenuItem({
  item,
  onNavigate,
}: {
  item: ModuleNavItem
  onNavigate: () => void
}) {
  const { pathname } = useLocation()
  //  Mục gom nhiều màn: `NavLink` một mình chỉ so đúng đường của chính nó, nên
  //  đang ở màn con là cả menu không có mục nào sáng. Xem `matchPaths`.
  const alsoActive = item.matchPaths?.some(
    (p) => pathname === p || pathname.startsWith(`${p}/`),
  )

  return (
    <SidebarMenuItem>
      {/*
        NavLink tự tính active theo URL; `isActive` truyền ngược lên
        SidebarMenuButton qua `data-active` để lấy đúng style của shadcn.
      */}
      <NavLink to={item.path} end={item.end} onClick={onNavigate}>
        {({ isActive }) => (
          <SidebarMenuButton
            asChild
            isActive={isActive || alsoActive}
            tooltip={item.label}
            className={navItemClass}
          >
            <span>
              {/* Cỡ và màu icon do `navItemClass` quyết định để active/hover đổi theo. */}
              {item.icon && <item.icon />}
              <span>{item.label}</span>
              {/*  Huy hiệu đứng CUỐI dòng (`ml-auto` do chính nó mang) và tự ẩn
                   khi không có việc — xem `ModuleNavItem.badge`.

                   ⚠️ Menu THU GỌN (chỉ còn biểu tượng): nút co về ô 32px và cắt phần
                   tràn, huy hiệu cuối dòng bị cắt mất — người dùng thu gọn menu là
                   mất luôn tín hiệu có việc chờ (anh Được báo 06/11/2026, duoc-CR-723).
                   Khung bọc này kéo nó lên đè góc trên phải biểu tượng, thu nhỏ lại,
                   giống bóng đỏ trên menu giao diện cũ. Đặt ở khung chung nên MỌI
                   huy hiệu (Thu mua, Duyệt sửa hồ sơ, Văn bản chờ duyệt) đều theo. */}
              {item.badge && (
                <span className="ml-auto flex group-data-[collapsible=icon]:absolute group-data-[collapsible=icon]:top-0 group-data-[collapsible=icon]:right-0 group-data-[collapsible=icon]:origin-top-right group-data-[collapsible=icon]:scale-90">
                  <item.badge />
                </span>
              )}
            </span>
          </SidebarMenuButton>
        )}
      </NavLink>
    </SidebarMenuItem>
  )
}
