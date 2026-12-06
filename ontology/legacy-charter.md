# 🎨 Mew-Design Studio: Agent System Operating Charter

Chào mừng bạn đến với **Mew-Design AI Studio System**. Tài liệu này định nghĩa hệ quy chuẩn vận hành tinh gọn, tiêu chuẩn UI mặc định luôn bật, và bản đồ phối hợp giữa Rules – Roles – Skills trong quá trình phát triển sản phẩm.

---

## 🏛️ 1. Triết lý & Tiêu chuẩn UI Mặc định (ALWAYS-ON)

Mọi Agent khi đụng vào **bất kỳ giao diện nào (Web/React/CSS/HTML/Figma)** đều **BẮT BUỘC tự động áp dụng** bộ **9 tiêu chuẩn Always-On** (`baseline-ui` + trọn bộ 8 `better-*`: `better-ui`, `better-motion`, `better-layout`, `better-typography`, `better-colors`, `better-writing`, `better-accessibility`, `better-interface` — định nghĩa chi tiết tại [ui-craft-standards.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/ui-craft-standards.md)) — **không chờ người dùng phải gọi skill**:

1. **Anti-AI-Slop & Baseline (`baseline-ui`):**
   - Dùng component primitive accessible có sẵn (`Base UI`, `Radix`, `React Aria`) và token của dự án trước; không tự viết lại keyboard/focus bằng tay.
   - Dùng `h-dvh` (cấm `h-screen`), `tabular-nums` cho mọi số liệu/bảng, `text-balance` cho heading, `text-pretty` cho đoạn văn, `z-index` theo scale cố định.
   - Cấm gradient tím/đa sắc, cấm neon glow làm affordance chính, cấm chặn paste trong `input`/`textarea`, cấm copywriting sáo rỗng ("Elevate", "Next-gen", "Revolutionary"). Empty state luôn có 1 hành động tiếp theo rõ ràng.
2. **Surface & Icon Craft (`better-ui`):**
   - **Concentric radius:** Với padding đều `<= 24px`, `outer radius = inner radius + padding (+ border)`.
   - **Optical alignment:** Nudge bằng mắt khi căn hình học bị lệch (ví dụ giảm `2px` padding phía có icon trên button).
   - **Elevation vs Structure:** Shadow nhiều lớp trong suốt cho độ nổi; border cho phân cách, selected state và form input; luôn kèm `border: 1px solid transparent` dưới shadow ring.
   - **Image outline:** Dùng đúng `1px` inset `oklch(0 0 0 / 0.1)` (light) và `oklch(1 0 0 / 0.1)` (dark), không dùng màu ám tint.
   - **Touch & Scroll:** Bọc `:hover` trong `@media (hover: hover)`; gắn `overscroll-behavior: contain` cho mọi modal/drawer/menu cuộn được.
   - **Icons:** Stroke khớp độ đậm chữ (`1.5px` ở 400 → `2.5px` ở 700), 1 bộ icon/surface, dùng `currentColor` cho mọi SVG.
3. **Motion Physics (`better-motion`):**
   - **Tần suất quyết định chuyển động:** Tác vụ lặp liên tục (gõ phím, hover hàng, đổi nội dung tab, context menu mở nhiều lần/ngày) chạy tức thì hoặc `<= 150ms` opacity/color; chỉ dùng motion giàu biểu cảm cho khoảnh khắc ít gặp (first load, success, empty).
   - **Chỉ animate `transform` & `opacity`** (cấm animate `width`/`height`/`top`/`left`/`margin`/`padding`, `blur <= 8px` one-shot). Tôn trọng `prefers-reduced-motion`.
   - **Thông số chuẩn:** Press button `scale(0.96)` trong `150ms ease-out`; tooltip `150ms`, dropdown `250ms`, modal/drawer `350–450ms` (exit ngắn hơn enter); spring luôn `bounce: 0` (`duration: 0.3 / 0.4 / 0.45`); `transform-origin` hướng về nút trigger; `initial={false}` trên `AnimatePresence` bọc state swap.
   - Khi cần công thức chuyên sâu (layered shadow, icon swap, shared `layoutId`, drag, animated height), tự động mở sub-docs trong `.agents/skills/better-ui/` và `.agents/skills/better-motion/`.

---

## 👥 2. Đội ngũ AI Agents & Lồng ghép Skills vào Roles

| Role | Định danh File | Skills lồng ghép | Trách nhiệm chính |
| :--- | :--- | :--- | :--- |
| **Design Critic** | [design-critic.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/design-critic.md) | `ui-craft-standards` (mặc định) + `better-interface` (`better-layout`/`typography`/`colors`/`writing`/`accessibility`) + `fixing-accessibility` + `design-critique` | Giám khảo độc lập chấm điểm screenshot/PNG theo thang 1–4, áp dụng Evidence Gate (chỉ báo lỗi có bằng chứng + 1 cách sửa cụ thể). |
| **UI Builder** | [ui-builder.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/ui-builder.md) | `figma-design-system-ui` + `figma-mcp-api` + `ui-craft-standards` + `better-layout` / `better-typography` / `better-colors` | Dựng Production UI chuẩn xác trên Figma từ Build Plan đã duyệt, bound tokens, giữ đúng concentric radius / optical alignment / `tabular-nums`. |
| **Figma Auditor** | [figma-auditor.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/figma-auditor.md) | `figma-mcp-api` + `token_scanner` + `ui-craft-standards` + `better-layout` / `better-colors` / `better-accessibility` + `fixing-accessibility` | Kiểm toán file Figma read-only: đo % token compliance, kiểm tra component reuse, contrast và layout hygiene. |

---

## 🔄 3. Vòng đời Phối hợp (Workflow Lifecycle)

```mermaid
flowchart TD
    A[Stakeholder Brief / URD] --> B{Phân loại Luồng}

    B -->|Nội bộ / Fast-Track VNPT| C[Phân tích URD & Specs]
    C --> D[jira_logwork_automation: Tạo Sub-task & Log work]

    B -->|Web / React UI| E["Code UI (Mặc định: baseline-ui + better-ui + better-motion + fixing-accessibility)"]
    E --> F["User-invoked QA: find-break-ui / state-machine"]
    F --> G[design-critique: Chấm điểm Screenshot]

    B -->|Figma Design System| H[figma-mcp-api + figma-design-system-ui]
    H --> I[Figma Auditor + token_scanner: Kiểm toán Token]

    B -->|Marketing Demo| J[stageshow: Faux UI & Walkthrough]

    G & I & J --> K[Dev Hand-off & Nghiệm thu Sản phẩm]
```

---

## 🧰 4. Phân tầng Kích hoạt 22 Core Skills

### Lớp 1: Mặc định luôn bật cho mọi UI (Always-On — 9 skills)
*(Áp dụng tự động qua rule `ui-craft-standards.md`, tự mở sub-doc khi cần chi tiết)*
- [`baseline-ui`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/baseline-ui/SKILL.md): Bộ luật cứng `MUST/SHOULD/NEVER` chống AI slop trên web/React/Tailwind.
- [`better-ui`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-ui/SKILL.md): Thông số chuẩn xác cho surface, concentric radius, optical alignment, shadows, image outlines và icon states.
- [`better-motion`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-motion/SKILL.md): Quy tắc chọn motion theo tần suất, physics (`bounce: 0`, press `0.96`), công thức enter/exit/icon swap/layoutId/drag và performance.
- [`better-layout`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-layout/SKILL.md): Nhóm phần tử, căn lề, thứ tự đọc, cấu trúc responsive và spacing hierarchy.
- [`better-typography`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-typography/SKILL.md): Thang chữ, khoảng cách dòng/chữ, OpenType, wrapping, truncation và dấu câu.
- [`better-colors`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-colors/SKILL.md): Tạo bảng màu, đặt tên semantic token, chuyển hệ màu và đo tương phản.
- [`better-writing`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-writing/SKILL.md): Viết và rà soát UI copy (label, thông báo lỗi, empty state, xác nhận).
- [`better-accessibility`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-accessibility/SKILL.md): Kiểm tra keyboard, focus, ARIA, form, screen-reader, motion và zoom theo WCAG 2.2.
- [`better-interface`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/better-interface/SKILL.md): Skill tổng hợp review toàn màn hình/luồng qua cả 7 domain `better-*` thành 1 báo cáo xếp hạng.

### Lớp 2: Tự động gọi theo ngữ cảnh công việc (Context-Triggered — 7 skills)
- [`fixing-accessibility`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/fixing-accessibility/SKILL.md): Tự gọi khi làm form, dialog, menu, interactive control để sửa chuyên sâu ARIA, keyboard, focus trap, WCAG contrast.
- [`figma-mcp-api`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/figma-mcp-api/SKILL.md): Tự gọi trước mọi truy vấn/ghi Figma Plugin API qua `use_figma`.
- [`figma-design-system-ui`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/figma-design-system-ui/SKILL.md): Tự gọi khi dựng Production UI trên Figma từ thư viện Design System đã publish.
- [`token_scanner`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/token_scanner/SKILL.md): Tự gọi để đo tỷ lệ token-hoá (% compliance) và chuẩn hóa Design Tokens/Styles trong Figma.
- [`create-design-md`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/create-design-md/SKILL.md): Tự gọi khi cần trích xuất và chuẩn hóa `DESIGN.md` từ repo hoặc URL công khai kèm kiểm định schema.
- [`stageshow`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/stageshow/SKILL.md): Tự gọi khi dựng ảnh minh họa sản phẩm giả lập (faux UI) hoặc walkthrough có con trỏ hoạt họa cho marketing/docs.
- [`jira_logwork_automation`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/jira_logwork_automation/SKILL.md): Tự gọi cho quy trình Google Sheet → tạo sub-task Jira → điền link ngược → log work 8h/ngày qua `ego-browser`.

### Lớp 3: Chỉ chạy khi người dùng gọi đích danh (User-Invoked QA/Review/Explore — 6 skills)
- [`find-break-ui`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/find-break-ui/SKILL.md): Dựng trang scratch cô lập 1 component và stress-test toàn bộ kịch bản khắc nghiệt (chuỗi siêu dài, 0 item, khung hẹp...) để tìm chỗ vỡ layout.
- [`state-machine`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/state-machine/SKILL.md): Dựng trang workbench tạm với switcher chuyển mọi trạng thái của 1 component (`loading`, `empty`, `error`, phân quyền...) bằng mock data giống thật.
- [`design-critique`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/design-critique/SKILL.md): Chạy vòng chấm điểm độc lập với `design-critic` trên ảnh render/screenshot, lưu lịch sử vào `CRITIQUE.md`.
- [`interface-review`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/interface-review/SKILL.md): Quét branch, PR hoặc thay đổi chưa commit để bắt lỗi UI regression qua 7 domain `better-*`.
- [`variant`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/variant/SKILL.md): Dựng nhiều phương án (variants) cho 1 component ngay trên trang thật để so sánh và chọn hướng tối ưu.
- [`explain-interface`](file:///Users/tuanvq/Documents/Mew-Design/.agents/skills/explain-interface/SKILL.md): Phân tích ngược (reverse-engineer) cách 1 website, hiệu ứng hoặc animation được xây dựng từ URL hoặc screenshot.

---

## 📜 5. Quy tắc Vận hành Studio (6 Core Rules — Luôn bật)

Hệ thống tuân thủ 6 quy tắc cốt lõi tại `.agents/rules/`:
1. [ui-craft-standards.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/ui-craft-standards.md): Tiêu chuẩn UI mặc định luôn bật hợp nhất từ `baseline-ui`, `better-ui` và `better-motion`.
2. [design-tracks.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/design-tracks.md): Phân tầng kích hoạt skill và 5 bước lập kế hoạch dựng UI (Component reuse, new components, states, hierarchy, edge cases).
3. [explore-vs-final.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/explore-vs-final.md): Tách bạch ranh giới giữa bản nháp tìm kiếm ý tưởng và bản bàn giao kỹ thuật.
4. [figma-workflow.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/figma-workflow.md): Ghim File Key, lưu restore point trước mỗi lần ghi, kiểm tra canvas sau mỗi hành động ghi.
5. [designer-in-the-loop.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/designer-in-the-loop.md): Designer là người đưa ra quyết định cuối cùng về gu thẩm mỹ và phương án lựa chọn.
6. [writing-style.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/rules/writing-style.md): Chuẩn mực ngôn từ trong specs & UI copy: súc tích, chính xác, không phóng đại.

### Các Điều Cấm Bất Di Bất Dịch:
- **CẤM Tự ý vẽ đè lên component thư viện chung:** Thư viện thiết kế dùng chung luôn là Read-only trừ khi có chỉ định rõ ràng.
- **CẤM Bỏ qua bước kiểm toán Token:** Tất cả UI sản phẩm trước khi bàn giao dev phải được chạy qua `token_scanner` hoặc `figma-auditor`.
- **Phân tách Production UI vs Demo:** Chỉ dùng `stageshow` cho ảnh minh họa/walkthrough marketing; với sản phẩm thật luôn áp dụng mặc định `ui-craft-standards` (`baseline-ui` + `better-ui` + `better-motion`) và `fixing-accessibility`.

---

## 🔀 6. Pipeline Workflows Phối hợp Roles (`.agents/workflows/`)

Khi cần chạy trọn vẹn một luồng nhiều bước có sự phối hợp giữa Main Agent và các Role độc lập, nạp đúng pipeline tương ứng:

1. **[web-ui-ship.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/workflows/web-ui-ship.md):** `Plan → Build (ui-craft-standards + fixing-accessibility) → QA (find-break-ui / state-machine) → Blind Critique (design-critic) → Fix & Ship`.
2. **[figma-production-ship.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/workflows/figma-production-ship.md):** `Pin File & Build Plan → Build (ui-builder) → Read-only Audit (figma-auditor + token_scanner) → Blind Critique (design-critic) → Sign-off`.
3. **[design-system-extract-and-audit.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/workflows/design-system-extract-and-audit.md):** `Extract & Lint DESIGN.md (create-design-md) → Drift Audit (figma-auditor / design-critic) → Targeted Fix`.
