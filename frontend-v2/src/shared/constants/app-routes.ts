/**
 * Đường dẫn tập trung — sửa URL một chỗ, không phải grep chuỗi khắp nơi.
 * Mỗi module đóng góp một nhánh; `routes.tsx` của module dùng chính hằng số này.
 */
export const appRoutes = {
  login: '/login',
  forgotPassword: '/forgot-password',
  /** Mở từ đường dẫn trong email khôi phục, kèm `?token=`. Màn CÔNG KHAI. */
  resetPassword: '/reset-password',
  /** Màn chọn phân hệ — trang chủ sau khi đăng nhập. */
  launcher: '/',
  /**
   * Màn dùng chung cho MỌI phân hệ nên đứng ở gốc, không nằm trong phân hệ nào.
   * `/notifications` không còn trang riêng (CR-215) — chỉ giữ làm route chuyển
   * hướng về tab Thông báo của Trang cá nhân, cho link cũ khỏi chết.
   */
  notifications: '/notifications',
  me: '/me',
  /** Có gì mới + phiên bản đang chạy (bao-CR-722) — dùng chung mọi phân hệ, ở khung launcher như `/me`. */
  whatsNew: '/whats-new',
  /** Trang công khai hướng dẫn nối AI riêng (bao-CR-638) — không cần đăng nhập, không bao giờ chứa khóa. */
  connectAi: '/connect-ai',
  /**
   * Màn đồng ý OAuth của cổng MCP (ai-CR-218): ChatGPT / claude.ai mở `/api/oauth/authorize`, máy chủ chuyển sang đây
   * kèm chuỗi ký. Chuỗi nằm ở ĐƯỜNG DẪN vì màn đăng nhập chỉ nhớ `pathname` khi quay lại.
   */
  oauthConsent: (req: string) => `/oauth/consent/${req}`,

  sales: {
    root: '/sales',
  },
  inventory: {
    root: '/inventory',
    /** Đường của màn Tồn kho theo Thu mua cũ (gỡ 21/12/2026, bao-CR-810): chỉ còn chuyển sang `stockLookup`. */
    stock: '/inventory/stock',
    /** Danh mục Kho. */
    warehouses: '/inventory/warehouses',
    /** Danh mục Loại nhập xuất: sửa ngăn đi / ngăn đến (bao-CR-810 plan 261219 mục 11). */
    stockReasons: '/inventory/reasons',
    warehouseDetail: (id: number | string) => `/inventory/warehouses/${id}`,
    /** Kho sản xuất (bao-CR-810): danh sách phiếu kho M1. */
    stockDocs: '/inventory/docs',
    /** Lập phiếu kho mới; `type` 1..4 là loại phiếu (nhập, xuất, chuyển, điều chỉnh). */
    stockDocNew: (type?: number) => (type ? `/inventory/docs/new?type=${type}` : '/inventory/docs/new'),
    stockDocDetail: (id: number | string) => `/inventory/docs/${id}`,
    /**
     * Bản in phiếu kho (bao-CR-810 phase-02 mục 13), đứng ngoài `ModuleLayout` như mọi trang in; `template` là mẫu phiếu
     * (`StockPrintTemplate`), trống thì máy chủ chọn mẫu mở sẵn theo loại phiếu.
     */
    stockDocPrint: (id: number | string, template?: number) =>
      `/print/stock-doc/${id}${template ? `?template=${template}` : ''}`,
    /** Tồn kho theo sổ kho sản xuất (M4) — khác `stock` là tồn theo Thu mua. */
    productionStock: '/inventory/production-stock',
    /** Sổ giao dịch (M5) = báo cáo KB02 mở sẵn, mục menu riêng. */
    ledger: '/inventory/ledger',
    /** Báo cáo kho (M6): danh sách báo cáo và một báo cáo theo mã. */
    stockReports: '/inventory/reports',
    stockReport: (code: string) => `/inventory/reports/${encodeURIComponent(code)}`,
    /** Thủ kho nhận hàng theo ĐMH (bao-CR-810): danh sách đơn và một đơn. */
    receiving: '/inventory/receiving',
    receivingDetail: (poId: number | string) => `/inventory/receiving/${poId}`,
    /** Mô hình kho ba cấp (bao-CR-810 phần C): màn 3 Kho tổng, màn 8 Tồn kho (tra cứu), màn 7 Chi tiết một mã. */
    totalStock: '/inventory/total',
    stockLookup: '/inventory/lookup',
    /** Màn Lô hàng (plan 261229 mục 3.1, 3.2): danh sách lô và trang một lô. */
    stockLots: '/inventory/lots',
    stockLot: (id: number | string) => `/inventory/lots/${id}`,
    stockItems: '/inventory/items',
    /** Quét QR hay mã vạch xem nhanh tồn kho (duoc-CR-906); `?q=` là chuỗi vừa quét. */
    stockScan: '/inventory/scan',
    /** Đường cũ của màn Số seri (gỡ 24/12/2026): chỉ còn để chuyển link cũ sang chi tiết mã hoặc Tồn kho. */
    stockSerials: '/inventory/serials',
    /** Mã chưa có đơn vị tồn (plan 261224 gợi ý đơn vị): xem gợi ý theo các lần mua, chọn rồi Ghi. */
    unitSuggestions: '/inventory/unit-suggestions',
    /** Chi tiết một mã; `siteId` bỏ trống = đang xem Kho tổng. */
    stockItem: (productCode: string, siteId?: number | null) =>
      `/inventory/items/${encodeURIComponent(productCode)}${siteId ? `?site_id=${siteId}` : ''}`,
  },
  procurement: {
    root: '/procurement',
    /** Yêu cầu báo giá (YCBG) — bước đầu của luồng mua hàng. */
    surveyRequests: '/procurement/survey-requests',
    surveyRequestNew: '/procurement/survey-requests/new',
    surveyRequestDetail: (id: number | string) => `/procurement/survey-requests/${id}`,
    /** Màn XỬ LÝ KHẢO SÁT riêng cho NSTM — tách khỏi trang chi tiết như bản v1 (QA 29/08). */
    surveyRequestProcess: (id: number | string) => `/procurement/survey-requests/${id}/process`,
    /** Yêu cầu mua hàng (PYC). */
    purchaseRequests: '/procurement/purchase-requests',
    purchaseRequestNew: '/procurement/purchase-requests/new',
    purchaseRequestDetail: (id: number | string) => `/procurement/purchase-requests/${id}`,
    /** bao-CR-310 — màn XỬ LÝ PHƯƠNG ÁN của YCMH: NSTM gắn báo giá, người yêu cầu chốt. */
    purchaseRequestProcess: (id: number | string) => `/procurement/purchase-requests/${id}/process`,
    purchaseRequestPrint: (id: number | string) => `/print/purchase-request/${id}`,
    /**
     * bao-CR-310 đợt 4 — bản in THEO NHÀ CUNG CẤP của YCMH: mỗi NCC một trang, khớp
     * 1-1 với các đơn nháp mà nút gom sẽ tạo. Cần quyền supplier:read (gác N-17).
     */
    purchaseRequestSupplierPrint: (id: number | string) =>
      `/print/purchase-request-suppliers/${id}`,
    /** Đơn mua hàng (ĐMH). */
    purchaseOrders: '/procurement/purchase-orders',
    purchaseOrderNew: '/procurement/purchase-orders/new',
    purchaseOrderDetail: (id: number | string) => `/procurement/purchase-orders/${id}`,
    /** Hồ sơ chứng từ cả chuỗi ĐMH → YCMH → phiếu khảo sát → YCBG. */
    purchaseOrderDocuments: (id: number | string) => `/procurement/purchase-orders/${id}/documents`,
    purchaseOrderPrint: (id: number | string) => `/print/purchase-order/${id}`,
    /**
     * bao-CR-322 — mẫu **Đơn mua hàng** (bản nội bộ / gửi kế toán). Cùng trang in với
     * `purchaseOrderPrint`, chỉ khác mẫu mặc định lúc mở. Giữ nguyên đường dẫn của bản
     * v1 (`/print/purchase-order-mh/:id`) để đường dẫn ai đã lưu lại vẫn mở đúng mẫu.
     */
    purchaseOrderGoodsPrint: (id: number | string) => `/print/purchase-order-mh/${id}`,
    /** bao-CR-319 — bản in riêng của đơn NHẬP KHẨU (nguyên tệ + quy đổi + chi phí lô hàng). */
    purchaseOrderImportPrint: (id: number | string) => `/print/purchase-order-import/${id}`,
    /**
     * bao-CR-314 — in phiếu YCMH từ một ĐƠN MUA HÀNG. Tham số là id của ĐƠN, và bản in
     * chỉ gồm những dòng hàng có trên đơn đó.
     */
    purchaseRequestPrintFromPo: (purchaseOrderId: number | string) =>
      `/print/purchase-request-from-po/${purchaseOrderId}`,
    /** Báo cáo tiến độ theo từng lần giao hàng. */
    purchaseProgress: '/procurement/purchase-progress',
    /** Phiếu khảo sát NCC / sản phẩm. */
    surveys: '/procurement/surveys',
    surveyNew: '/procurement/surveys/new',
    surveyDetail: (id: number | string) => `/procurement/surveys/${id}`,
    /** Báo cáo tiến độ báo giá. */
    surveyProgress: '/procurement/survey-progress',
    /** Báo cáo khảo sát, cắt theo dòng khảo sát. */
    surveyReport: '/procurement/survey-report',
    /** Báo cáo mua hàng — mười tab trên cùng một bộ lọc công ty / năm. */
    purchaseReport: '/procurement/purchase-report',
    /**
     * bao-CR-357 — bản in Báo cáo giá vốn lô hàng nhập khẩu (khổ A4 NẰM NGANG).
     *
     * Là chuỗi thường chứ không phải hàm nhận id: báo cáo không gắn với một chứng
     * từ nào, phạm vi đi kèm ở query string (`codes` / `date_from` / `date_to` /
     * `company_id` / `view`).
     */
    importLandedCostPrint: '/print/import-landed-cost',
    /** duoc-CR-784 — bản in Lịch sử mua hàng (A4 ngang). Bộ lọc đi qua query string, không có `:id`. */
    packagingHistoryPrint: '/print/packaging-history',
    /** duoc-CR-784 — bản in Tác động giá bao bì (A4 ngang). Mã + giá giả định + tìm / xếp đi qua query string. */
    packagingImpactPrint: '/print/packaging-impact',
    /** Trang riêng của báo cáo Chi tiết YC mua hàng (bao-CR-296/299) — nội dung
        dùng chung với tab cùng tên trong Báo cáo mua hàng. */
    prLinesReport: '/procurement/pr-lines-report',
    /** Phân công phụ trách NSTM theo phân loại. */
    categoryAssignees: '/procurement/category-assignees',
    categoryAssigneeNew: '/procurement/category-assignees/new',
    /** bao-CR-453 — danh mục loại chi phí thu mua. */
    poCostTypes: '/procurement/po-cost-types',
    poCostTypeDetail: (id: number | string) => `/procurement/po-cost-types/${id}`,
    /** bao-CR-470 — Tra cứu giá hải quan. Đường gốc = mục "Danh sách". */
    customsPrices: '/procurement/customs-prices',
    /** Các mục con còn lại (biểu đồ, nhà nhập khẩu…) — mỗi mục một đường, đứng thành submenu. */
    customsPriceSection: (section: string) => `/procurement/customs-prices/${section}`,
    /** duoc-CR-492 — trang chi tiết một thuốc BVTV (nằm dưới mục "Thuốc BVTV" nên cùng khóa gác). */
    customsPesticideDetail: (id: number | string) => `/procurement/customs-prices/pesticides/${id}`,
    /**
     * bao-CR-718 — lô xuất toàn bộ chạy nền của chính người dùng. ⚠️ `exports` KHÔNG được thành khóa
     * trong `CUSTOMS_SECTIONS`: route tĩnh này đứng cạnh `customsPriceSection(':section')`.
     * Chuông "xuất xong" của backend trỏ đúng `customsExportDetail(id)`.
     */
    customsExports: '/procurement/customs-prices/exports',
    customsExportDetail: (id: number | string) => `/procurement/customs-prices/exports/${id}`,
    /** duoc-CR-784 — cụm Giá bao bì (bao-CR-792: mỗi màn một khóa `packaging_*`). Đường gốc = màn Tác động giá. */
    packagingImpact: '/procurement/packaging-cost',
    packagingProducts: '/procurement/packaging-cost/products',
    packagingPrices: '/procurement/packaging-cost/prices',
    /** duoc-CR-798 — Bảng giá nguyên liệu (khuôn Bảng giá VTBB); bao-CR-800: dữ liệu thật, khóa riêng `packaging_material_price`. */
    packagingMaterialPrices: '/procurement/packaging-cost/material-prices',
    /** bao-CR-801 — Lịch sử mua nguyên liệu: không có mục menu, mở bằng cách bấm mã ở Bảng giá nguyên liệu (`?codes=`). */
    packagingMaterialHistory: '/procurement/packaging-cost/material-history',
    packagingLastPrices: '/procurement/packaging-cost/last-prices',
    packagingHistory: '/procurement/packaging-cost/history',
    packagingQuotes: '/procurement/packaging-cost/quotes',
    packagingBoms: '/procurement/packaging-cost/boms',
  },
  /**
   * Bộ máy phê duyệt dùng chung — không nằm trong phân hệ nào vì "Việc của tôi"
   * gom việc của CẢ văn thư lẫn thu mua.
   */
  approval: {
    root: '/approval',
    //  ⚠️ KHÔNG còn `myTasks`. Màn "Việc của tôi" (`/approval/my-tasks`) đã xóa
    //  ngày 21/08/2026 — hộp việc nay là "Chờ tôi duyệt" trong phân hệ Văn bản
    //  (`document.pendingApproval`), và duyệt thì bấm ngay trên văn bản. Một
    //  danh sách thứ hai cho bấm duyệt mà chưa mở chứng từ ra đọc chính là cái
    //  đường tắt vừa bịt. Bật bộ máy duyệt cho Thu mua thì dựng hộp việc trong
    //  chính phân hệ đó, đừng gọi lại màn gom chung.
    flows: '/approval/flows',
    flowNew: '/approval/flows/new',
    flowDetail: (id: number | string) => `/approval/flows/${id}`,
    /** I26 — công tắc bật bộ máy duyệt mới theo từng loại chứng từ. */
    engine: '/approval/engine',
    delegations: '/approval/delegations',
  },
  finance: {
    root: '/finance',
    /** Công nợ phải trả — bảng chỉ đọc, sinh tự động khi nhận hàng. */
    payables: '/finance/payables',
    /** Yêu cầu thanh toán (YCTT) — lên từ khoản nợ đã tick hoặc form trắng (QĐ-5). */
    paymentRequests: '/finance/payment-requests',
    paymentRequestNew: '/finance/payment-requests/new',
    paymentRequestDetail: (id: number | string) => `/finance/payment-requests/${id}`,
    //  Bản in nằm NGOÀI khung phân hệ (không menu, không thanh tiêu đề) — cùng
    //  chỗ với bản in của Mua hàng và Văn bản.
    paymentRequestPrint: (id: number | string) => `/print/payment-request/${id}`,
  },
  /**
   * Kế toán (duoc-CR-805). Cụm Phân quyền kết nối = quyền VPN vào máy chủ kế toán,
   * dời từ dego-ketoan; đợt vỏ chỉ có trang trống.
   */
  accounting: {
    root: '/accounting',
    /** Ma trận nhân viên x máy chủ: ai được nối VPN tới máy chủ nào. */
    vpnAccess: '/accounting/vpn-access',
    /** Chi tiết một nhân sự webvpn: đăng nhập, máy chủ đang nối, thiết bị, IP. Nằm DƯỚI `vpnAccess` nên cùng khóa gác. */
    vpnPerson: (remoteUserId: number | string) => `/accounting/vpn-access/${remoteUserId}`,
    vpnServers: '/accounting/vpn-servers',
    /** Chi tiết một máy chủ — nằm DƯỚI `vpnServers` nên mục menu Máy chủ kế toán gác luôn. */
    vpnServer: (serverId: number | string) => `/accounting/vpn-servers/${serverId}`,
    vpnDevices: '/accounting/vpn-devices',
    vpnSessions: '/accounting/vpn-sessions',
  },
  /**
   * Phân hệ HỖ TRỢ — phiếu hỗ trợ (ticket). Danh sách đứng ở gốc `/support`;
   * chi tiết là `/support/tickets/:id` để link thông báo kiểu cũ `/tickets/12`
   * dịch được sang (xem `notification-link.ts`).
   */
  support: {
    root: '/support',
    ticketDetail: (id: number | string) => `/support/tickets/${id}`,
  },
  /**
   * Trợ lý AI — trang hỏi đáp trên nền gói tri thức (AI-1). Một hội thoại đang mở
   * đeo id trên query (`?c=`) chứ không tách route riêng: cả trang là một khối,
   * đổi hội thoại chỉ là đổi khối bên phải, không phải điều hướng sang màn khác.
   */
  assistant: {
    root: '/assistant',
    /** Nhóm chat Telegram / Zalo mà bot đang ở (ai-CR-123). */
    groups: '/assistant/groups',
    group: (id: number | string) => `/assistant/groups/${id}`,
    /** Ai đang nối Telegram / Zalo với bot, còn quyền "Trợ lý AI" không (ai-CR-131). */
    botUsers: '/assistant/bot-users',
  },
  /**
   * Kho skill AI (doc/erp/21, K5 bao-CR-623): bộ skill → chi tiết bộ → soạn skill, cộng ba màn quản trị khóa kết nối
   * AI của nhân sự, nhật ký lượt gọi và cấu hình. Màn "AI của tôi" của từng người nằm ở Trang cá nhân, không ở đây.
   */
  aiSkill: {
    root: '/ai-skill',
    /** G1 — số liệu sử dụng (K6). Mục menu đầu tiên nhưng KHÔNG phải trang gốc: số liệu cần quyền quản lý bot AI. */
    overview: '/ai-skill/overview',
    /** Demo 9 chương (K8 ai-CR-214). */
    intro: '/ai-skill/intro',
    setDetail: (id: number | string) => `/ai-skill/sets/${id}`,
    skillEditor: (id: number | string) => `/ai-skill/skills/${id}`,
    keys: '/ai-skill/keys',
    /** Ứng dụng AI tự đăng ký OAuth — ChatGPT, claude.ai (bao-CR-635). */
    oauthClients: '/ai-skill/oauth-clients',
    logs: '/ai-skill/logs',
    settings: '/ai-skill/settings',
  },
  customer: {
    root: '/customer',
  },
  /**
   * Diễn đàn nội bộ (QĐ-D6) — phân hệ `customLayout`, một cột kiểu bảng tin,
   * KHÔNG dùng sidebar nghiệp vụ. `/forum/me` và `/forum/users/:id` là F3.
   */
  forum: {
    /** `/forum` chuyển hướng về `boards` — sếp chốt 03/09: Diễn đàn là tab mặc định. */
    root: '/forum',
    /** Tab "Bảng tin" — feed kiểu Facebook, dời khỏi gốc khi Diễn đàn thành mặc định. */
    feed: '/forum/feed',
    /** Tab "Diễn đàn" (F13b/QĐ-D7) — cây nhóm → box chuyên mục kiểu VOZ. */
    boards: '/forum/boards',
    /** Danh sách thread của một box. */
    boardDetail: (id: number | string) => `/forum/boards/${id}`,
    /** Tab "Thông báo" (F9a/CR-199) — mọi bài đang được quản trị viên ghim. */
    announcements: '/forum/announcements',
    postDetail: (id: number | string) => `/forum/posts/${id}`,
    /** Trang cá nhân của CHÍNH MÌNH (QĐ-D3) — thấy cả bài bị ẩn của mình. */
    me: '/forum/me',
    userProfile: (id: number | string) => `/forum/users/${id}`,
    /** Tìm bài viết (CR-263) — mở cho MỌI người, kết quả tự lọc theo audience. */
    search: '/forum/search',
    /** Tab "Quản trị" (CR-263) — chỉ tài khoản có grant `forum_post`/`forum_board`. */
    admin: '/forum/admin',
  },
  /**
   * Phân hệ DỰ ÁN (CR-216) — task list kiểu Lark Tasks.
   *
   * **Một dự án CHÍNH LÀ một danh sách công việc**, không phải hai tầng. Trước
   * đây có hai phân hệ mang hai tên cho cùng một thứ: "Công việc" (`/work`, làm
   * thật) và "Dự án" (`/project`, mới là khung rỗng "Sắp có"). Nay gộp về một —
   * giữ tên **Dự án** cho đúng cách người dùng gọi, giữ đường dẫn `/project`.
   *
   * ⚠️ Chỉ ĐỔI TÊN ở tầng người dùng. Mã nguồn vẫn là `modules/work/`, API vẫn
   * `/api/work/...`, entity phân quyền vẫn `work_task`, bảng vẫn `tab_work_*` —
   * đổi mấy thứ đó phải kèm migration và nạp lại phân quyền, không đáng.
   */
  project: {
    root: '/project',
    /** Bảng liệt kê MỌI dự án — chủ sở hữu, thành viên, ngày tạo (kiểu Lark). */
    list: '/project/lists',
    /** Một dự án — kanban/danh sách/Gantt nằm trong đây, đổi bằng tab. */
    detail: (id: number | string) => `/project/lists/${id}`,
    /**
     * Mở MỘT công việc theo id — địa chỉ cho link của chuông thông báo.
     *
     * Panel chi tiết không có route riêng (nó là `Sheet` mở bằng state), nên
     * đây là trang trung chuyển: tra dự án chứa việc rồi dẫn tiếp kèm `?task=`.
     * Phải KHỚP với `route` khai ở `backend/app/core/comment_registry.py`.
     */
    task: (id: number | string) => `/project/tasks/${id}`,
    /** Danh mục LOẠI VIỆC (quản trị khai) — duoc-CR-656. */
    taskTypes: '/project/task-types',
    /**
     * Đề xuất kế hoạch AI chờ duyệt (kh-AI1-3). Chi tiết phải KHỚP `REVIEW_PATH` ở
     * `backend/app/modules/ai_plan/service.py` — link trong tin của bot dẫn vào đây.
     */
    aiPlans: '/project/ai-plans',
    aiPlan: (id: number | string) => `/project/ai-plans/${id}`,
  },
  document: {
    root: '/document',
    /** Văn bản đến / đi / nội bộ. */
    documents: '/document/documents',
    /**
     * Màn Văn bản mở sẵn ở một tab. Mặc định là "đi" (chính là màn Văn bản cũ)
     * nên đường dẫn của nó SẠCH, không đeo `?tab=`.
     */
    documentsTab: (tab: 'incoming' | 'outgoing') =>
      tab === 'outgoing' ? '/document/documents' : `/document/documents?tab=${tab}`,
    documentNew: '/document/documents/new',
    /**
     * Mẫu hợp đồng lao động (.docx) — nay nằm trong "Thư viện văn bản mẫu" (duoc-CR-629b bước A).
     * Quyền vẫn là `labor_contract_template`, dữ liệu vẫn ở `/api/labor-contract-templates`.
     */
    laborContractTemplates: '/document/settings?tab=templates&kind=labor-contract',
    documentDetail: (id: number | string) => `/document/documents/${id}`,
    //  Bản in nằm NGOÀI khung phân hệ (không menu, không thanh tiêu đề) — cùng
    //  chỗ với bản in của Mua hàng.
    documentPrint: (id: number | string) => `/print/document/${id}`,
    /**
     * F05 — văn bản mà chính tôi nằm trong phạm vi áp dụng.
     *
     * ⚠️ KHÔNG còn là một màn riêng: nay là tab "Văn bản đến" của `documents`.
     * Đường dẫn giữ lại chỉ để CHUYỂN HƯỚNG cho link cũ, đừng trỏ menu vào đây.
     */
    appliedToMe: '/document/applied-to-me',
    /**
     * VĂN BẢN ĐANG CHỜ CHÍNH TÔI DUYỆT.
     *
     * Khác "Việc của tôi" ở phân hệ Phê duyệt: màn kia gom việc của mọi loại
     * chứng từ và cho bấm duyệt ngay trên dòng. Màn này chỉ có văn bản và **cố
     * ý không có nút bấm** — bấm vào dòng là mở chính văn bản ra đọc rồi duyệt
     * tại đó, đúng thứ người dùng đòi ("vào thẳng văn bản đó duyệt").
     */
    pendingApproval: '/document/pending-approval',
    /** Danh sách SỔ (mỗi sổ một bộ đếm riêng), không phải danh sách văn bản. */
    books: '/document/books',
    bookNew: '/document/books/new',
    /**
     * Chi tiết một sổ — hai tab "Thông tin sổ" (mặc định, đường dẫn SẠCH) và
     * "Văn bản trong sổ" (`?tab=documents`, duoc-CR-474). Thẻ sổ ở màn danh sách và
     * số "đã cấp" ở bộ đếm nhảy thẳng vào tab văn bản bằng `bookDetail(id, 'documents')`.
     */
    bookDetail: (id: number | string, tab?: 'documents') =>
      tab === 'documents' ? `/document/books/${id}?tab=documents` : `/document/books/${id}`,
    /**
     * Thiết lập văn bản - các danh mục nền và thư viện mẫu nằm chung một trang,
     * phân biệt bằng `?tab=`.
     */
    settings: '/document/settings',
    /** Quy tắc đánh số — danh sách và trang khai báo, KHÔNG dùng hộp thoại. */
    numberingRules: '/document/numbering-rules',
    numberingRuleNew: '/document/numbering-rules/new',
    numberingRuleDetail: (id: number | string) => `/document/numbering-rules/${id}`,
    /** Quy tắc quan hệ cha–con giữa các LOẠI văn bản (E01). */
    linkRules: '/document/link-rules',
    linkRuleNew: '/document/link-rules/new',
    linkRuleDetail: (id: number | string) => `/document/link-rules/${id}`,
    settingsTab: (tab: 'types' | 'templates' | 'security-levels' | 'partners') =>
      `/document/settings?tab=${tab}`,
    /** Loại văn bản (công văn, quyết định…). */
    typeNew: '/document/types/new',
    typeDetail: (id: number | string) => `/document/types/${id}`,
    /** Thư viện nội dung mẫu dùng khi tạo văn bản. */
    templateNew: '/document/templates/new',
    templateDetail: (id: number | string) => `/document/templates/${id}`,
    /** Đơn vị gửi nhận bên ngoài. */
    partnerNew: '/document/partners/new',
    partnerDetail: (id: number | string) => `/document/partners/${id}`,
    /** Mức mật / độ khẩn — danh mục CRUD từ 22/08/2026 (trước đó khai cứng). */
    securityLevelNew: '/document/security-levels/new',
    securityLevelDetail: (id: number | string) => `/document/security-levels/${id}`,
    /**
     * QUẢN LÝ CÂY THƯ MỤC (phase 05, duoc-CR-476). Thư mục đang chọn nằm ở
     * `?folder=<id>` (`'all'` = chưa chọn gì, khung phải hiện lời mời chọn),
     * KHÔNG phải một segment path — cây là một trang duy nhất, không phải một
     * trang trên mỗi thư mục.
     */
    folders: '/document/folders',
    folderDetail: (
      folderId: number | string,
      params?: { tab?: 'documents' | 'access'; sub?: boolean },
    ) => {
      const qs = new URLSearchParams({ folder: String(folderId) })
      if (params?.tab && params.tab !== 'documents') qs.set('tab', params.tab)
      if (params?.sub === false) qs.set('sub', '0')
      return `/document/folders?${qs.toString()}`
    },
  },
  /**
   * Phân hệ BÁO CÁO — gom các trang báo cáo của từng phân hệ về một chỗ. Trang
   * vẫn là của phân hệ gốc, đây là đường thứ hai GẮN SONG SONG (đường cũ giữ
   * nguyên cho link đã lưu và menu phân hệ gốc). Xem `modules/report/config/report-catalog.ts`.
   */
  report: {
    root: '/report',
    purchaseReport: '/report/purchase',
    prLinesReport: '/report/pr-lines',
    surveyReport: '/report/survey',
    surveyProgress: '/report/survey-progress',
    purchaseProgress: '/report/purchase-progress',
    hrHeadcount: '/report/hr-headcount',
    leaveUsage: '/report/leave-usage',
    leaveBalance: '/report/leave-balance',
    /** Hợp đồng lao động (duoc-CR-686, khóa 17). */
    laborContract: '/report/labor-contract',
    /** Hồ sơ & tài khoản còn thiếu (duoc-CR-686, khóa 18). */
    hrProfileGaps: '/report/hr-profile-gaps',
    /** Sổ quản lý lao động (duoc-CR-687, khóa 19). */
    laborRegister: '/report/labor-register',
    /** Báo cáo sử dụng lao động mẫu 01/PLI (duoc-CR-687, khóa 20). */
    laborUsageReport: '/report/labor-usage-report',
    /** Quỹ lương theo pháp nhân (duoc-CR-688, khóa 21). */
    payrollFund: '/report/payroll-fund',
    /** Phúc lợi & sự kiện — danh sách nhận quà theo dịp (duoc-CR-688, khóa 22). */
    benefitAudience: '/report/benefit-audience',
    /** Cơ cấu quản lý — số cấp dưới, người chưa gán quản lý (duoc-CR-688, khóa 23). */
    managementSpan: '/report/management-span',
    /** Điều chuyển & bổ nhiệm (duoc-CR-688, khóa 24). */
    workMoves: '/report/work-moves',
    /** Có mặt theo ngày (duoc-CR-689, khóa 26). */
    attendance: '/report/attendance',
    /** Yêu cầu sửa hồ sơ (duoc-CR-689, khóa 27). */
    profileChanges: '/report/profile-changes',
    /** Sử dụng phòng họp (duoc-CR-689, khóa 28). */
    roomUsage: '/report/room-usage',
    /** Đối tượng cần chú ý theo luật (duoc-CR-689, khóa 29). */
    legalWatch: '/report/legal-watch',
    /** Làm việc vào ngày lễ, ngày nghỉ — nguồn phiếu nghỉ bù (duoc-CR-717, khóa 30). */
    holidayWork: '/report/holiday-work',
    vehicleBooking: '/report/vehicle-booking',
    sealRequest: '/report/seal-request',
    document: '/report/document',
    approval: '/report/approval',
    work: '/report/work',
    /** Hồ sơ cách làm việc (duoc-CR-641) — chỉ quản trị. Trang chi tiết PHẢI nằm dưới đường này để mục menu gác được nó. */
    usageProfiles: '/report/usage-profiles',
    usageProfileDetail: (userId: number | string) => `/report/usage-profiles/${userId}`,
    /** Danh sách hồ sơ xếp theo một chỉ số, cao nhất trước (duoc-CR-650). */
    usageProfilesByMetric: (metricKey: string) =>
      `/report/usage-profiles?metric=${encodeURIComponent(metricKey)}&sort=-metric`,
    /** Bộ chỉ số đánh giá (duoc-CR-649) — mục menu riêng (không nằm dưới usageProfiles để khỏi sáng đôi mục menu). */
    usageMetrics: '/report/usage-metrics',
    /** Mức dùng chức năng (duoc-CR-655) — chỉ quản trị, gom theo chức năng / phòng ban. */
    featureUsage: '/report/feature-usage',
    /** Năng lực theo loại việc (duoc-CR-657) — số theo từng người, chỉ quản trị mặc định (khóa 16). */
    workCapability: '/report/work-capability',
  },
  system: {
    root: '/system',
    /** Cấu hình chạy nóng (email, lưu trữ, công tắc quy trình) — lưu ở DB, không phải `.env`. */
    settings: '/system/settings',
    /**
     * Mẫu email thông báo theo bước — TRANG RIÊNG, không còn là một khối trong
     * Cấu hình hệ thống (duoc-CR-397).
     *
     * Nó không cùng họ với mấy ô còn lại của Cấu hình: những ô kia là thông số
     * kỹ thuật gõ một lần rồi thôi (SMTP host, bucket), còn đây là NỘI DUNG soạn
     * thảo, sửa đi sửa lại, và mỗi mẫu lại mở tiếp một trang con.
     */
    emailTemplates: '/system/email-templates',
    /** Trang con sửa nội dung một mẫu email theo bước. */
    emailTemplate: (event: string) => `/system/email-templates/${event}`,
    /** Nhật ký email (bao-CR-721): thư hệ đã gửi / lỗi, chỉ đọc. `?status=` và `?id=` đi qua URL. */
    emailLogs: '/system/email-logs',
    /** Quản lý sao lưu CSDL hệ thống. */
    backups: '/system/backups',
    /**
     * Nhật ký NGHIỆP VỤ — dòng thời gian "ai làm gì" đọc thẳng `tab_audit_log`.
     *
     * ⚠️ Đừng lẫn với `system.logs` bên dưới. Màn này chỉ có LỚP KỂ CHUYỆN: lượt
     * gọi bị 403 hay chết 500 trước khi vào service không đẻ dòng audit nào nên
     * không bao giờ hiện ở đây — mà đó đúng là hai thứ người ta đi tìm lúc có sự
     * cố. Nhãn menu vì vậy đổi thành "Nhật ký nghiệp vụ" (bao-CR-407).
     */
    auditLogs: '/system/audit-logs',
    /**
     * Nhật ký HỆ THỐNG — một dòng = một lượt gọi (`request_id`), gộp cả ba bảng
     * `tab_request_log` · `tab_audit_log` · `tab_change_log` (bao-CR-407, CR-312 P5).
     *
     * Nhận `?request_id=` để mở thẳng ngăn chi tiết — đó là đường nút *Xem chi
     * tiết* của `AuditTimeline` đi sang.
     */
    logs: '/system/logs',
    /**
     * Mở thẳng ngăn chi tiết của MỘT lượt gọi.
     *
     * Qua `encodeURIComponent` vì `request_id` là chuỗi do backend dựng, không
     * phải số — dán thẳng vào query là để ngỏ cho một ký tự lạ cắt mất tham số.
     */
    logDetail: (requestId: string) => `/system/logs?request_id=${encodeURIComponent(requestId)}`,
    /** Phiên đăng nhập đang mở toàn hệ — đá phiên / bắt đăng nhập lại (bao-CR-395). */
    sessions: '/system/sessions',
    /**
     * Sổ đồng bộ với hệ ngoài — một dòng = một bản ghi hoặc một lượt chạy đi qua
     * `tab_sync_log` (bao-CR-449, P4 của đồng bộ app đặt xe cũ).
     *
     * ⚠️ Không cùng họ với `system.logs`: màn kia ghi những gì NGƯỜI TA bấm bên
     * trong ERP, màn này ghi những gì HỆ NGOÀI đẩy sang hoặc ERP đẩy đi. Một
     * phiếu đặt xe hỏng lúc nhận về không để lại dòng nào ở màn kia.
     *
     * Nhận `?status=` / `?warning=` để mở sẵn một ô lọc — chuông 08:00 đi vào
     * bằng đường này.
     */
    syncLogs: '/system/sync-logs',
    /** bao-CR-703: việc nền theo lịch (Celery beat) — chạy lúc nào, bao lâu, thành công hay lỗi. */
    backgroundJobs: '/system/background-jobs',
    /** Việc của bot Telegram Đậu Đậu (ai-CR-036) — chỉ đọc, thao tác vẫn qua Telegram. */
    agentTasks: '/system/agent-tasks',
    agentTask: (id: number | string) => `/system/agent-tasks/${id}`,
    /** Hộp thư gửi danh nghĩa địa chỉ khác — dùng lúc ban hành văn bản. */
    mailboxes: '/system/mailboxes',
    /** Quản lý nhập dữ liệu — danh sách các lần nạp dữ liệu hàng loạt. */
    imports: '/system/imports',
    importDetail: (id: number | string) => `/system/imports/${id}`,
    /** Quản lý xuất dữ liệu — nhật ký các lần xuất dữ liệu. */
    exports: '/system/exports',
    exportDetail: (id: number | string) => `/system/exports/${id}`,
    /**
     * Ma trận vai trò × quyền + danh sách tài khoản.
     *
     * ⚠️ Trước 14/09/2026 nằm ở `/hr/permissions` (duoc-CR-396 dời sang đây):
     * khai ai được làm gì là việc QUẢN TRỊ HỆ THỐNG, không phải nghiệp vụ nhân
     * sự — nó gác cả 55 khóa quyền của mọi phân hệ chứ không riêng hồ sơ nhân
     * viên. Đường cũ còn một route chuyển tiếp trong `hr/routes.tsx` cho người
     * đã lưu dấu trang.
     */
    permissions: '/system/permissions',
    /** Gán vai trò và phạm vi dữ liệu cho MỘT tài khoản. */
    userPermissionDetail: (userId: number | string) => `/system/permissions/users/${userId}`,
  },
  production: {
    root: '/production',
    /** Danh mục nhà cung cấp / đơn vị vận chuyển — thuộc phân hệ Sản xuất. */
    suppliers: '/production/suppliers',
    supplierNew: '/production/suppliers/new',
    supplierDetail: (id: number | string) => `/production/suppliers/${id}`,
    /** Danh mục Sản phẩm & Vật tư bao bì. */
    productNew: '/production/products/new',
    /** Tra mã theo thuộc tính trong một phân loại (duoc-CR-915, B02). */
    productFinder: '/production/product-finder',
    productCopy: (id: number | string) => `/production/products/new?from=${id}`,
    products: '/production/products',
    /** Trang Thêm điền sẵn mã vạch vừa quét mà chưa sản phẩm nào có. */
    productNewWithBarcode: (barcode: string) => `/production/products/new?barcode=${encodeURIComponent(barcode)}`,
    /** Trang in tem QR / mã vạch, đứng ngoài khung phân hệ; cổng quyền ở `print-route-access.ts`. Nhận `?ids=1,2` (`buildLabelUrl`). */
    productLabelPrint: '/print/production/product-labels',
    productDetail: (id: number | string) => `/production/products/${id}`,
    /** Danh mục Đơn vị tính (ĐVT). */
    units: '/production/units',
    unitDetail: (id: number | string) => `/production/units/${id}`,
    /** Phân loại vật tư / bao bì / nguyên liệu. */
    itemGroups: '/production/item-groups',
    itemGroupDetail: (id: number | string) => `/production/item-groups/${id}`,
    /** Ba báo cáo sản phẩm (duoc-CR-915): `?view=readiness | cleanup | same-core`. */
    productReports: '/production/product-reports',
    /** Thương hiệu hàng hóa (duoc-CR-915), KHÁC bộ phận đặt hàng của Thu mua. */
    productBrands: '/production/product-brands',
    productBrandDetail: (id: number | string) => `/production/product-brands/${id}`,
    /** Bộ hao hụt (duoc-CR-924): danh sách bộ, mỗi bộ một trang chứa các khoản. */
    wasteSets: '/production/waste-sets',
    wasteSetDetail: (id: number | string) => `/production/waste-sets/${id}`,
    wasteSetBoms: (id: number | string) => `/production/waste-sets/${id}?tab=boms`,
    /** Từ điển thuộc tính sản phẩm (duoc-CR-886): cổ chai, dung tích, màu... và các lựa chọn. */
    attributes: '/production/attributes',
    attributeTemplates: '/production/attributes?view=template',
    attributeTemplateNew: '/production/attributes/templates/new',
    attributeTemplateDetail: (id: number | string) => `/production/attributes/templates/${id}`,
    attributeDetail: (id: number | string) => `/production/attributes/${id}`,
    /** Màn Mã nhà cung cấp (duoc-CR-824, B13): cặp mã của mọi sản phẩm, gộp màn Duyệt của CR-817. */
    supplierCodes: '/production/supplier-codes',
    /** Đường CŨ của màn Duyệt (duoc-CR-817), còn để link cũ không chết: chuyển về `supplierCodesPending`. */
    supplierCodeApproval: '/production/supplier-codes/pending',
    /** Màn Mã nhà cung cấp mở sẵn bộ lọc Chờ duyệt (đích của đường cũ). */
    supplierCodesPending: '/production/supplier-codes?status=1',
    /** Định mức sản phẩm (duoc-CR-824): trang một bản. Danh sách bản (B05) và so hai bản làm ở đợt sau. */
    boms: '/production/boms',
    bomDetail: (id: number | string) => `/production/boms/${id}`,
    /** So hai bản định mức (duoc-CR-824, B08): `a` là bản cũ, `b` là bản mới. Đứng TRƯỚC `/:id` về nghĩa, router xếp đường tĩnh trên đường có tham số. */
    bomCompare: '/production/boms/compare',
    bomCompareOf: (a: number | string, b: number | string) => `/production/boms/compare?a=${a}&b=${b}`,
    /** Phiếu in một bản định mức (B04), đứng NGOÀI khung phân hệ; cổng quyền `bom.print` ở `print-route-access.ts`. `levels=1|all`, `qty` chỉ dùng khi `all`. */
    bomPrint: (id: number | string) => `/print/production/boms/${id}`,
    /** Nơi gia công được phép làm tên pháp lý nào (B12). */
    allowedProcessors: '/production/allowed-processors',
    /** Tên pháp lý (duoc-CR-824, đợt 1c): danh sách (có tab *Giấy sắp hết hạn* ở `?view=expiring`) và trang một tên (`#record-<id>` cuộn tới hồ sơ). */
    legalNames: '/production/legal-names',
    legalNameDetail: (id: number | string) => `/production/legal-names/${id}`,
    /** Danh mục Hợp đồng. */
    contractNew: '/production/contracts/new',
    contracts: '/production/contracts',
    contractDetail: (id: number | string) => `/production/contracts/${id}`,
    /** Hạn giấy tờ nơi gia công: hợp đồng gia công và giấy phép (bao-CR-818). */
    processorDocuments: '/production/processor-documents',
    /** Yêu cầu sản xuất và Đơn hàng sản xuất (thư mục `modules/production-order`, plan 261225). */
    requests: '/production/requests',
    requestNew: '/production/requests/new',
    requestDetail: (id: number | string) => `/production/requests/${id}`,
    requestEdit: (id: number | string) => `/production/requests/${id}/edit`,
    orders: '/production/orders',
    /** Tab *Chờ lên đơn* của danh sách đơn. */
    ordersWaiting: '/production/orders?view=waiting',
    orderNew: '/production/orders/new',
    /** Tạo đơn từ các dòng yêu cầu đã chọn (mã dòng yêu cầu, ngăn bằng dấu phẩy). */
    orderNewFromLines: (lineIds: (number | string)[] | string) => `/production/orders/new?lines=${[lineIds].flat().join(',')}`,
    orderDetail: (id: number | string) => `/production/orders/${id}`,
    orderEdit: (id: number | string) => `/production/orders/${id}/edit`,
    /** Trang in Danh sách hàng cần nhận của một đơn (M11), đứng ngoài khung; cổng quyền ở `print-route-access.ts`. */
    orderPickingListPrint: (id: number | string) => `/print/production/orders/${id}/picking-list`,
    /** Trang in Đơn đặt hàng gia công (M11), đứng ngoài khung để in được nhiều trang. */
    orderPrint: (id: number | string) => `/print/production/orders/${id}`,
    progress: '/production/progress',
    /** Nhật ký sản phẩm (duoc-CR-915, B15): nhật ký nghiệp vụ của sản phẩm, định mức, tên pháp lý và danh mục liên quan. */
    productLogs: '/production/product-logs',
  },
  hr: {
    root: '/hr',
    employees: '/hr/employees',
    employeeDetail: (id: number | string) => `/hr/employees/${id}`,
    /**
     * Bản in "Phiếu thông tin nhân viên" BM00../QT01/NS (duoc-CR-676) — đứng NGOÀI khung phân hệ
     * như mọi trang in (`/print/...`), cổng quyền ở `print-route-access.ts`.
     */
    employeeInfoPrint: (id: number | string) => `/print/employee-info/${id}`,
    /** Bản in phiếu của CHÍNH MÌNH, mở từ Trang cá nhân — dữ liệu qua các cửa `/me`. */
    myEmployeeInfoPrint: '/print/my-employee-info',
    /**
     * Duyệt ĐỀ NGHỊ SỬA HỒ SƠ do nhân viên tự khai (duoc-CR-676). Mục menu "Duyệt sửa hồ sơ" gác
     * `employee.write` và là hàng rào cho cả `/:id` (gác điều hướng khớp theo ranh giới `/`).
     */
    profileChangeRequests: '/hr/profile-change-requests',
    profileChangeRequestDetail: (id: number | string) => `/hr/profile-change-requests/${id}`,
    departments: '/hr/departments',
    departmentDetail: (id: number | string) => `/hr/departments/${id}`,
    companies: '/hr/companies',
    companyDetail: (id: number | string) => `/hr/companies/${id}`,
    /** Sơ đồ tổ chức tự vẽ từ dữ liệu (duoc-CR-669) — pháp nhân › phòng ban › người. */
    orgChart: '/hr/org-chart',
    /** Cài đặt nhân sự (duoc-CR-713) — gác `setting.read`, sửa `setting.write`. */
    settings: '/hr/settings',
    /** Danh mục Chức vụ — nguồn của ô chọn "Vị trí / Chức vụ" trên hồ sơ. */
    jobPositions: '/hr/job-positions',
    /** Thêm chức vụ mở TRANG RIÊNG, không phải hộp thoại — xem `CrudConfig.createRoute`. */
    jobPositionNew: '/hr/job-positions/new',
    jobPositionDetail: (id: number | string) => `/hr/job-positions/${id}`,
    /** Mẫu hợp đồng lao động (.docx) theo pháp nhân. */
    laborContractTemplates: '/hr/labor-contract-templates',
    /** Soạn nội dung mẫu trên web (duoc-CR-606) — nằm dưới mục menu "Mẫu hợp đồng" nên chung hàng rào quyền. */
    laborContractTemplateEditor: (id: number | string) => `/hr/labor-contract-templates/${id}/edit`,
    /** Danh sách biến của mẫu hợp đồng (duoc-CR-630) — dưới mục menu "Mẫu hợp đồng" nên chung hàng rào quyền. */
    laborContractVariables: '/hr/labor-contract-templates/variables',
    /**
     * Đường CŨ của màn Phân quyền tài khoản — nay chỉ còn route chuyển tiếp sang
     * `system.permissions` (duoc-CR-396). **Đừng dùng để dựng liên kết mới**;
     * chúng chỉ ở đây để `hr/routes.tsx` khai chỗ đón người có dấu trang cũ.
     */
    permissionsLegacy: '/hr/permissions',
    userPermissionDetailLegacy: (userId: number | string) => `/hr/permissions/users/${userId}`,

    //  ── Nghỉ phép (CR-259) ────────────────────────────────────────────────
    //  Nằm trong phân hệ Nhân sự chứ không tách phân hệ riêng: người dùng đi
    //  tìm "xin nghỉ phép" ở chỗ họ tìm hồ sơ nhân sự, không ở một ô thứ hai
    //  trên màn chọn phân hệ.
    leaveRequests: '/hr/leave-requests',
    leaveRequestNew: '/hr/leave-requests/new',
    leaveRequestDetail: (id: number | string) => `/hr/leave-requests/${id}`,
    leaveRequestPrint: (id: number | string) => `/print/leave-request/${id}`,
    /** Phiếu xin nghỉ bù (duoc-CR-715 phase C) — đi làm ngày nghỉ, xin cộng ngày vào quỹ phép. */
    leaveCompRequests: '/hr/leave-comp-requests',
    leaveCompRequestNew: '/hr/leave-comp-requests/new',
    leaveCompRequestDetail: (id: number | string) => `/hr/leave-comp-requests/${id}`,
    /** Phiếu thanh toán nghỉ phép (duoc-CR-719) — đổi ngày phép chưa nghỉ ra tiền (cuối năm / nghỉ việc). */
    leaveEncashments: '/hr/leave-encashments',
    leaveEncashmentNew: '/hr/leave-encashments/new',
    leaveEncashmentDetail: (id: number | string) => `/hr/leave-encashments/${id}`,
    /** Lịch nghỉ — "tuần tới ai nghỉ". */
    leaveCalendar: '/hr/leave-calendar',
    /** Quỹ phép năm: cấp phát, chỉnh tay. */
    leaveBalances: '/hr/leave-balances',
    leaveBalanceDetail: (id: number | string) => `/hr/leave-balances/${id}`,
    /** Thiết lập: loại nghỉ (kèm bậc thâm niên) và lịch ngày lễ. */
    leaveTypes: '/hr/leave-types',
    leaveTypeNew: '/hr/leave-types/new',
    leaveTypeDetail: (id: number | string) => `/hr/leave-types/${id}`,
    holidays: '/hr/holidays',
    holidayNew: '/hr/holidays/new',
    holidayDetail: (id: number | string) => `/hr/holidays/${id}`,
    /** Ngày cấm nghỉ (duoc-CR-715): khoảng ngày công ty không muốn ai nghỉ. */
    leaveBlocks: '/hr/leave-blocks',
    leaveBlockNew: '/hr/leave-blocks/new',
    leaveBlockDetail: (id: number | string) => `/hr/leave-blocks/${id}`,
    /**
     * Chính sách nghỉ phép (duoc-CR-717): gói "loại nghỉ → số ngày/năm". Từ duoc-CR-750 danh sách gói là tab
     * Chính sách của màn `leavePolicyAssignments`; đường danh sách cũ chỉ còn chuyển hướng về đó.
     */
    leavePolicies: '/hr/leave-policies',
    leavePolicyNew: '/hr/leave-policies/new',
    leavePolicyDetail: (id: number | string) => `/hr/leave-policies/${id}`,
    /**
     * Màn CHÍNH SÁCH NGHỈ PHÉP (duoc-CR-750): `?tab=assignments` (phân bổ, duoc-CR-717) · `?tab=policies` (gói).
     * Giữ đường của màn phân bổ cũ cho link cũ khỏi chết; trang hàng loạt nằm DƯỚI nó.
     */
    leavePolicyAssignments: '/hr/leave-policy-assignments',
    leavePolicyBulkAssign: '/hr/leave-policy-assignments/bulk',
    /** Lịch làm việc: mẫu lịch tuần (trang riêng vì form dài) và việc gán lịch theo cấp. */
    workSchedules: '/hr/work-schedules',
    workScheduleNew: '/hr/work-schedules/new',
    workScheduleDetail: (id: number | string) => `/hr/work-schedules/${id}`,
    /** ⚠️ KHÔNG nằm dưới `/hr/work-schedules/` — hai mục menu gác độc lập, xem `canAccessRoute`. */
    workScheduleAssignments: '/hr/work-schedule-assignments',
    /** Lịch tuần/tháng "ai làm, ai nghỉ" — gác `employee.read`, KHÔNG phải quyền quản lý lịch. */
    workRoster: '/hr/work-roster',

    //  ── Đặt phòng họp (duoc-CR-279) ───────────────────────────────────────
    //  Cùng lẽ với Nghỉ phép: đặt phòng là việc hành chính hằng ngày của nhân
    //  sự, không đáng một ô riêng trên màn chọn phân hệ.
    roomBookings: '/hr/room-bookings',
    roomBookingNew: '/hr/room-bookings/new',
    roomBookingDetail: (id: number | string) => `/hr/room-bookings/${id}`,
    /** Lịch đặt phòng — "hôm nay phòng nào còn trống". */
    roomCalendar: '/hr/room-calendar',
    /** Danh mục phòng họp (quản trị). */
    meetingRooms: '/hr/meeting-rooms',
    meetingRoomNew: '/hr/meeting-rooms/new',
    meetingRoomDetail: (id: number | string) => `/hr/meeting-rooms/${id}`,
  },
  approvalSeal: {
    //  Gốc = trang TỔNG QUAN (dashboard theo vai trò). Danh sách phiếu dời sang
    //  `/requests` — mục menu con. Route tĩnh `/requests` xếp hạng cao hơn `/:id`.
    root: '/approval-seal',
    requests: '/approval-seal/requests',
    //  Tạo/Sửa là TRANG riêng: chi tiết `/:id` = xem + thao tác; sửa ở `/:id/edit`;
    //  tạo mới ở `/new`. Cùng khuôn với phân hệ Đặt xe.
    new: '/approval-seal/new',
    detail: (id: number | string) => `/approval-seal/${id}`,
    edit: (id: number | string) => `/approval-seal/${id}/edit`,
    /** Bản in phiếu yêu cầu đóng dấu (khổ A4) — nằm ngoài khung phân hệ. */
    print: (id: number | string) => `/print/approval-seal/${id}`,
    /** Danh mục Loại con dấu. */
    sealTypes: '/approval-seal/seal-types',
    sealTypeNew: '/approval-seal/seal-types/new',
    sealTypeDetail: (id: number | string) => `/approval-seal/seal-types/${id}`,
    /** Phân công văn thư theo công ty (+ văn thư tổng). */
    clerks: '/approval-seal/clerks',
    clerksNew: '/approval-seal/clerks/new',
    clerkDetail: (id: number | string) => `/approval-seal/clerks/${id}`,
  },
  vehicleBooking: {
    //  Gốc = trang TỔNG QUAN (dashboard theo vai trò). Danh sách yêu cầu dời sang
    //  `/requests` — mục menu con. Route tĩnh `/requests` xếp hạng cao hơn `/:id`.
    root: '/vehicle-booking',
    requests: '/vehicle-booking/requests',
    //  Tạo/Sửa đều là TRANG riêng (không còn popup). Chi tiết `/:id` = xem + thao
    //  tác; sửa ở `/:id/edit`; tạo mới ở `/new`.
    new: '/vehicle-booking/new',
    detail: (id: number | string) => `/vehicle-booking/${id}`,
    edit: (id: number | string) => `/vehicle-booking/${id}/edit`,
    /** Màn của TÀI XẾ — chỉ chuyến được phân cho chính mình. */
    myTrips: '/vehicle-booking/my-trips',
    /** Lịch Timeline — các chuyến xe theo dòng thời gian. */
    timeline: '/vehicle-booking/timeline',
    /** Bản in phiếu đặt xe (khổ A4). */
    print: (id: number | string) => `/print/vehicle-booking/${id}`,
    /** Danh mục Xe. */
    vehicles: '/vehicle-booking/vehicles',
    vehicleNew: '/vehicle-booking/vehicles/new',
    vehicleDetail: (id: number | string) => `/vehicle-booking/vehicles/${id}`,
    /** Danh mục Tài xế. */
    drivers: '/vehicle-booking/drivers',
    driverNew: '/vehicle-booking/drivers/new',
    driverDetail: (id: number | string) => `/vehicle-booking/drivers/${id}`,
  },
  degoCoffee: {
    root: '/dego-coffee',
    policies: '/dego-coffee/policies',
    members: '/dego-coffee/members',
    ledger: '/dego-coffee/ledger',
    lookup: '/dego-coffee/lookup',
    pos: '/dego-coffee/pos',
    order: '/dego-coffee/order',
  },
  /**
   * Phân hệ HỒ SƠ — kho giấy tờ công ty. Hai màn, hai khóa quyền riêng theo
   * luật "một khóa = một màn hình" (CR-157):
   *
   *   `/dossier/list`   → bảng `tab_dossier`,      khóa `dossier`
   *   `/dossier/types`  → bảng `tab_dossier_type`, khóa `dossier_type`
   *
   * ⚠️ Loại hồ sơ không chỉ để phân nhóm — nó là **khuôn biểu mẫu** của hồ sơ
   * (`field_schema`), nên quyền sửa danh mục nặng hơn hẳn quyền lập hồ sơ.
   */
  dossier: {
    /** Không có màn riêng — chuyển hướng sang `list`. */
    root: '/dossier',
    /** Danh sách hồ sơ. Thêm mới và chi tiết đều là TRANG riêng. */
    list: '/dossier/list',
    /** ⚠️ Route tĩnh, phải đăng ký TRƯỚC `:id` kẻo "new" bị khớp thành id. */
    newDossier: '/dossier/list/new',
    detail: (id: number | string) => `/dossier/list/${id}`,
    /** Danh mục Loại hồ sơ — danh sách, thêm mới và chi tiết đều là TRANG riêng. */
    types: '/dossier/types',
    /** ⚠️ Route tĩnh, phải đăng ký TRƯỚC `:id` kẻo "new" bị khớp thành id. */
    typeNew: '/dossier/types/new',
    typeDetail: (id: number | string) => `/dossier/types/${id}`,
  },
  /** Tuỳ chỉnh hiển thị của CHÍNH người đang đăng nhập — bảng màu, chế độ nền. */
  appearance: {
    root: '/appearance',
  },
} as const
