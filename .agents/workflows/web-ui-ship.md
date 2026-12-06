---

UI stages automatically apply all nine default skills from [ui-craft-standards](../rules/ui-craft-standards.md). Role permissions, approval gates and user-invoked QA triggers remain in force.
description: Pipeline End-to-End cho Web/React UI — Plan → Build (Always-On UI Standards) → Component QA (find-break-ui / state-machine) → Blind Critique (design-critic) → Ship
---

# PIPELINE 1: WEB UI SHIP (BUILD → QA → CRITIQUE → SHIP)

**Mục tiêu:** Phối hợp liền mạch giữa **Main Agent (Orchestrator/Coder)** và **Design Critic (`design-critic`)** cùng bộ tiêu chuẩn mặc định `ui-craft-standards` để đưa 1 màn hình/component Web UI từ brief đến production-ready không AI slop.

---

## Stage 1 — Scope & Build Plan (Main Agent)
1. Đọc codebase đích: xác định component primitives, design tokens, theme (light/dark) và layout sẵn có (nếu dự án có `Storybook MCP` hoặc `shadcn/ui MCP`, tra cứu và tái sử dụng component thật trước khi tự viết mới).
2. Áp dụng `explore-vs-final` và `design-tracks`:
   - **Tweak nhỏ (1 component):** Tóm tắt 3 dòng (reuse gì, sửa gì, states cần giữ) rồi làm luôn.
   - **Màn hình / flow mới:** Lập **5-question Build Plan** (bảng component reuse/new, states, cây hierarchy, edge cases).
   - **GATE:** Dừng chờ Designer duyệt Build Plan đối với màn hình/flow mới.

## Stage 2 — Implementation (Main Agent)
1. Code UI bằng component/token sẵn có của dự án.
2. **Tự động áp dụng mặc định (Always-On — không cần hỏi):**
   - `ui-craft-standards` (**9 skills:** `baseline-ui` + trọn bộ 8 `better-*`: `better-ui`, `better-motion`, `better-layout`, `better-typography`, `better-colors`, `better-writing`, `better-accessibility`, `better-interface`) — kiểm soát từ layout/spacing, typography, color/contrast, copy, WCAG 2.2 đến concentric radius, optical alignment, motion physics và final quality pass.
   - `fixing-accessibility` — bổ trợ sửa chuyên sâu ARIA, keyboard navigation, focus trap cho dialog/popover và form errors.
3. Chạy typecheck / unit test liên quan ngay sau khi code xong.

## Stage 3 — Component Stress-Test, Variants & Diff QA *(Tùy chọn khi component phức tạp hoặc User yêu cầu)*
- **`variant`:** Khi cần so sánh nhiều phương án thiết kế cho 1 component ngay trên trang thật trước khi chốt.
- **`explain-interface`:** Khi cần giải phẫu kỹ thuật từ 1 URL/screenshot tham khảo trước khi dựng.
- **`find-break-ui`:** Khi component nhận text động, list động hoặc khung hẹp — dựng scratch route nhồi kịch bản cực đoan để bắt lỗi tràn/vỡ layout.
- **`state-machine`:** Khi component có nhiều trạng thái (`loading`, `empty`, `error`, phân quyền) — dựng workbench tạm có switcher để kiểm tra từng state.
- **`interface-review`:** Quét nhanh git diff / PR hiện tại để bắt lỗi UI regression qua cả 7 domain trước khi merge.
- **`design-os-code2flow`:** Khi cần xuất sơ đồ user-flow kèm screenshot thật từ codebase Next.js để rà soát luồng tổng thể trước khi hand-off.
- **Automated Accessibility Check (`axe-core`):** Chạy `axe-core` (qua CLI/Playwright hoặc browser check) trước vòng chấm điểm của `design-critic` để có kết quả đo cứng về WCAG/ARIA cho `fixing-accessibility` xử lý triệt để.
- Chụp ảnh screenshot thực tế (Desktop + Mobile, Light + Dark nếu có).

## Stage 4 — Blind Visual Critique (`design-critic` subagent)
1. Khởi chạy subagent đóng vai [design-critic.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/design-critic.md) (theo quy trình `design-critique`).
2. **Brief gửi Critic (bắt buộc blind):** Chỉ gửi đường dẫn ảnh screenshot, mục tiêu màn hình 1 câu, và các điểm cố ý giữ (deliberate refusals). **Không** gửi lý lẽ hay điểm tự chấm của người code.
3. Critic trả về: Bảng điểm 1–4 + **Top 5 Asks cụ thể** (kèm Evidence Gate) + Verdict (`Ready for designer review` hoặc `Another round`).

## Stage 5 — Fix, Cleanup & Ship (Main Agent)
1. Sửa các lỗi thực sự có bằng chứng từ Top Asks của Critic (tối đa **2 vòng** fix → chụp lại → chấm lại; bỏ qua các mục Designer từ chối).
2. Xóa sạch mọi scratch route/fixture của `find-break-ui` / `state-machine` nếu đã tạo.
3. Chạy kiểm tra cuối (`typecheck` / `test` / `build`) và báo cáo ngắn gọn cho Designer: thay đổi đã làm, điểm Critic cuối cùng, và ảnh/link kiểm chứng.
