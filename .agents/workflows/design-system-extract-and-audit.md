---

UI stages automatically apply all nine default skills from [ui-craft-standards](../rules/ui-craft-standards.md). Role permissions, approval gates and user-invoked QA triggers remain in force.
description: Pipeline Chuẩn hóa & Kiểm toán Design System — Extract DESIGN.md (create-design-md) → Audit Drift (figma-auditor / design-critic) → Targeted Polish
---

# PIPELINE 3: DESIGN SYSTEM EXTRACT & AUDIT

**Mục tiêu:** Trích xuất ngôn ngữ thiết kế chuẩn hóa từ repo hoặc URL công khai thành `DESIGN.md`, sau đó đối chiếu với sản phẩm thực tế (Code hoặc Figma) để phát hiện và xử lý triệt để các điểm lệch (drift).

---

## Stage 1 — Extract & Validate `DESIGN.md` (Main Agent)
1. Nạp skill `create-design-md`:
   - **Repository mode:** Quét tokens, theme, shared primitives và routes thực tế đang dùng.
   - **URL mode:** Dùng trình duyệt lấy computed styles & stylesheets công khai (desktop + mobile).
2. Chuẩn hóa ra file `DESIGN.md` theo đúng schema (chỉ giữ giá trị có bằng chứng, không tự bịa token).
3. Bắt buộc chạy kiểm định:
   - `npx @google/design.md lint DESIGN.md`
   - `npx @google/design.md export --format <target> DESIGN.md`
4. Chỉ bàn giao khi lint & export pass 100%.

## Stage 2 — Drift Audit (Read-Only)
Chọn nhánh phù hợp với đối tượng cần kiểm toán:
- **Nếu kiểm toán Figma:** Chạy [figma-auditor.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/figma-auditor.md) + `token_scanner` đối chiếu với `DESIGN.md` / Library.
- **Nếu kiểm toán Web UI:** Chụp screenshot các màn hình chính, gửi [design-critic.md](file:///Users/tuanvq/Documents/Mew-Design/.agents/roles/design-critic.md) chấm theo `DESIGN.md` + `ui-craft-standards` + `fixing-accessibility`.
- Xuất tối đa **3–5 nhóm lỗi drift có tác động cao nhất** kèm bằng chứng cụ thể (Evidence Gate).

## Stage 3 — Designer Approval & Targeted Fix (Main Agent)
1. **GATE:** Trình bảng drift cho Designer chọn những hạng mục cần sửa (không tự ý sửa tràn lan toàn repo).
2. Thực thi sửa gọn từng hạng mục đã chọn theo `ui-craft-standards` + `fixing-accessibility`, giữ nguyên stack/thư viện của dự án.
3. Chạy kiểm thử / chụp ảnh đối chiếu trước–sau và báo cáo kết quả.
