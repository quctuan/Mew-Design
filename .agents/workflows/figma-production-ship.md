---

UI stages automatically apply all nine default skills from [ui-craft-standards](../rules/ui-craft-standards.md). Role permissions, approval gates and user-invoked QA triggers remain in force.
description: Pipeline End-to-End cho Figma Production UI — Discovery & Plan → Build (ui-builder) → Audit (figma-auditor + token_scanner) → Blind Critique (design-critic) → Hand-off
---

# PIPELINE 2: FIGMA PRODUCTION SHIP (PLAN → BUILD → AUDIT → CRITIQUE)

**Mục tiêu:** Phối hợp khép kín cả **3 Roles** (`ui-builder` → `figma-auditor` → `design-critic`) trên Figma MCP để dựng màn hình Production UI bám đúng Design System, đạt chuẩn token compliance và sẵn sàng bàn giao Dev.

> **Điều kiện tiên quyết:** Phiên làm việc phải có kết nối **Figma MCP** (`use_figma`). Nếu chưa kết nối, dừng lại báo Designer ngay ở Stage 1.

---

## Stage 1 — Pin File, Discovery & Build Plan (Main Agent)
1. Áp dụng `figma-workflow`: Ghim duy nhất **1 `fileKey`** đích và xác nhận `figma.root.name`. Thư viện Design System gốc luôn là **Read-only**.
2. Nạp `figma-mcp-api` + `figma-design-system-ui`:
   - Chạy `get_libraries` và `search_design_system` để kiểm tra thư viện đã bật và liệt kê component/variable có sẵn.
   - Kiểm tra chuỗi `explicitVariableModes` để tránh lệch mode ngầm từ Page/Frame.
3. Trình bày **5-question Build Plan** (`design-tracks`): bảng reuse/new component, đủ states, cây hierarchy, edge cases.
4. **HARD GATE:** Dừng lại chờ Designer duyệt Build Plan trước khi thực hiện bất kỳ thao tác ghi nào lên Figma.

## Stage 2 — Canvas Build (`ui-builder` subagent)
1. Giao Build Plan đã duyệt cho subagent [ui-builder.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/ui-builder.md).
2. `ui-builder` bắt buộc:
   - Lưu restore point / snapshot trước khi ghi (`figma-workflow` §3).
   - Dựng toàn bộ màn hình trong **1 Section mới có nhãn rõ ràng** ở vùng trống (hoặc sửa tại chỗ nếu là task fix màn đã review).
   - Tái sử dụng component thư viện, bind semantic variables, giữ chuẩn `ui-craft-standards` (concentric radius, optical alignment, icon stroke, `tabular-nums`).
   - Dừng ngay và hỏi lại nếu thiếu token/component thay vì tự chế.
3. Trả về: Section ID, bảng Node ID, tỷ lệ binding sơ bộ và screenshot kết quả.

## Stage 3 — Read-Only Token & Hygiene Audit (`figma-auditor` subagent)
1. Giao Section ID vừa dựng cho subagent [figma-auditor.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/figma-auditor.md) (chỉ đọc, không gọi `use_figma` write).
2. Kết hợp `token_scanner` + `ui-craft-standards` + `fixing-accessibility`:
   - Đo % token compliance (fills, strokes, radius, spacing, typography).
   - Bắt các lỗi hardcode màu/radius, sai contrast WCAG, lệch touch target, sai component variant.
3. Xuất bảng phát hiện theo độ ưu tiên (`Node ID | Expected | Observed | Severity | Source`).

## Stage 4 — Blind Visual Critique (`design-critic` subagent)
1. Xuất PNG các frame trong Section mới và gửi cho [design-critic.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/design-critic.md) (theo `design-critique`).
2. Critic chấm điểm độc lập thang 1–4 và trả về **Top 5 Asks** + Verdict.

## Stage 5 — Remediation & Designer Sign-off (Main Agent / `ui-builder`)
1. Xử lý các lỗi `Critical` / `High` từ `figma-auditor` và các mục hợp lệ từ `design-critic` (tối đa 2 vòng).
2. Trình Designer báo cáo tổng hợp:
   - Restore point & Section ID / link Figma
   - % Token compliance (`token_scanner`)
   - Điểm `design-critic` & screenshot hoàn thiện
   - Các quyết định ngoại lệ (nếu có) cần Designer chốt cuối.
