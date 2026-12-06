# Hướng dẫn sử dụng Mew-Design Studio

Tài liệu thực hành nhanh cho **Mew-Design** theo cấu trúc mới nhất: **6 Core Rules · 3 Roles · 3 Workflows · 27 Skills · Ontology Context Map v2 + CI**.

---

## 1. Cấu trúc thư mục hiện hành

```text
Mew-Design/
├── AGENTS.md                        # Điểm vào cho AI Agent (trỏ tới .agents/AGENTS.md)
├── README.md                        # Operating Charter (khối danh sách Skills tự sinh)
├── GUIDE.md                         # Tài liệu hướng dẫn sử dụng này
├── llms.txt & llms-full.txt         # Bản tóm tắt Studio cho LLM (tự sinh, không sửa tay)
├── .agents/
│   ├── AGENTS.md                    # Quy trình điều hướng task & quy tắc gọi Ontology
│   ├── rules/                       # 6 quy tắc cốt lõi (nguồn chính thức)
│   ├── roles/                       # 3 vai trò: ui-builder, figma-auditor, design-critic
│   ├── workflows/                   # 3 pipeline: web-ui-ship, figma-production-ship, design-system-extract-and-audit
│   └── skills/                      # 27 core skills chia 3 tầng kích hoạt
├── ontology/
│   ├── catalog.json                 # Single Source of Truth (rules, skill_tiers, roles, workflows)
│   ├── schema/catalog.schema.json   # JSON Schema kiểm định catalog.json
│   └── graph.json                   # Studio Context Map (tự sinh, không sửa tay)
├── tools/ontology.py                # CLI build / check / query bản đồ Studio
├── tests/test_ontology.py           # 12 unit test kiểm tra tính toàn vẹn Studio
└── .github/workflows/ci.yml         # CI tự động chạy check + test trên mỗi push/PR
```

---

## 2. Quy trình làm việc chuẩn theo 4 Track

Mọi đầu việc đều đi qua 1 trong 4 track: **`web`**, **`figma`**, **`demo`**, **`documentation`**.

### Bước 1 — Xác định Track & Tra cứu Context Map
Agent (hoặc bạn) chạy lệnh sau để lấy trọn bộ rule bắt buộc, default skills, workflow và role thuộc track đó:

```bash
python3 tools/ontology.py query --track web
python3 tools/ontology.py query --track figma --subject Button
python3 tools/ontology.py query --track demo
```

### Bước 2 — Chốt kế hoạch trước khi làm UI mới
- **Sửa nhỏ (1 component):** Agent tóm tắt 3 dòng (reuse gì, sửa gì, giữ state nào) rồi làm luôn.
- **Màn hình / flow mới:** Agent bắt buộc lập **5-question Build Plan** (component reuse/new, states, cây hierarchy, edge cases) theo `design-tracks.md` và **dừng chờ bạn duyệt** trước khi code hoặc ghi lên Figma.

### Bước 3 — Thực thi, QA & Nghiệm thu
- **Designer luôn là người chốt cuối** về gu thẩm mỹ, cảm giác chuyển động và phương án chọn (`designer-in-the-loop.md`).
- **Thư viện Design System dùng chung luôn là Read-only** trừ khi bạn cấp quyền rõ ràng.

---

## 3. Cách dùng 27 Core Skills theo 3 tầng

### Lớp 1: Always-On (9 skills — Tự động bật, KHÔNG cần gọi)
Khi làm bất kỳ giao diện nào (`web`, `figma`, `demo`), Agent tự áp dụng trọn bộ `ui-craft-standards`:
`baseline-ui`, `better-accessibility`, `better-colors`, `better-interface`, `better-layout`, `better-motion`, `better-typography`, `better-ui`, `better-writing`.

### Lớp 2: Context-Triggered (9 skills — Tự kích hoạt theo ngữ cảnh)

| Khi bạn cần... | Skill tự chạy | Ví dụ cách nhắn |
| :--- | :--- | :--- |
| Làm form, dialog, menu, check contrast/keyboard | `fixing-accessibility` | *"Dựng modal xác nhận thanh toán, đảm bảo keyboard focus và WCAG AA"* |
| Dựng Production UI trên Figma từ DS | `figma-mcp-api` + `figma-design-system-ui` | *"Dựng màn hình chi tiết gói cước lên Figma file `<URL>` dùng DS hiện tại"* |
| Đo % token compliance trên Figma | `token_scanner` | *"Quét token compliance cho frame `<node-id>` trước khi bàn giao dev"* |
| Trích xuất Design System ra `DESIGN.md` | `create-design-md` | *"Tạo `DESIGN.md` từ repo/URL này và chạy lint kiểm định"* |
| Dựng ảnh/demo faux UI nhúng Landing Page | `stageshow` | *"Dùng `stageshow` dựng feature card có con trỏ click cho trang chủ"* |
| Làm video MP4 nhanh từ HTML + GSAP | `hyperframes` | *"Dùng `hyperframes` làm video 20s 9:16 giới thiệu tính năng X từ các screenshot này"* |
| Làm video MP4 tái sử dụng component React | `remotion-best-practices` | *"Dùng Remotion dựng video demo tái sử dụng component Dashboard trong repo"* |
| Tự động tạo Jira Sub-task & Log work VNPT | `jira_logwork_automation` | *"Tạo sub-task Jira và log work tháng này từ Google Sheet `<URL>`"* |

### Lớp 3: User-Invoked (9 skills — Chỉ chạy khi bạn gọi đích danh)

| Skill | Dùng khi nào | Mẫu câu gọi |
| :--- | :--- | :--- |
| `ui-ux-pro-max` | Chốt art direction, bảng màu, cặp font theo ngành ở bước Explore | *"Dùng `ui-ux-pro-max` gợi ý 2 hướng palette và font cho app Telco"* |
| `variant` | So sánh nhiều phương án layout/component ngay trên trang thật | *"Dùng `variant` tạo 3 phương án card gói cước để so sánh"* |
| `explain-interface` | Giải phẫu kỹ thuật 1 URL hoặc screenshot tham khảo | *"Dùng `explain-interface` phân tích layout & token của ảnh/URL này"* |
| `find-break-ui` | Stress-test component (text siêu dài, 0 item, màn hẹp) | *"Chạy `find-break-ui` cho component `PackageCard`"* |
| `state-machine` | Dựng workbench bật/tắt mọi state (`loading`, `empty`, `error`...) | *"Chạy `state-machine` để kiểm tra đủ trạng thái của `BillingTable`"* |
| `interface-review` | Quét nhanh git diff / PR hiện tại bắt lỗi UI regression | *"Chạy `interface-review` kiểm tra nhánh hiện tại trước khi merge"* |
| `design-critique` | Gọi `design-critic` chấm điểm độc lập (blind) trên screenshot/PNG | *"Chạy `design-critique` cho bộ ảnh trong thư mục `screenshots/`"* |
| `design-os-code2flow` | Xuất sơ đồ user-flow kèm screenshot thật từ codebase Next.js | *"Chạy `design-os-code2flow` để xuất bản đồ flow cho app này"* |
| `pick-design-tools` | Hỏi gợi ý tool AI, MCP server hoặc skill từ `awesome-ai-design` | *"Dùng `pick-design-tools` gợi ý MCP hoặc tool 3D miễn phí chạy local"* |

---

## 4. 3 Pipeline End-to-End & 3 Roles

### 3 Pipeline chính (`.agents/workflows/`)
1. **[web-ui-ship.md](.agents/workflows/web-ui-ship.md):** Plan (5 câu hỏi) → Code với 9 skills mặc định + tái sử dụng component (`Storybook`/`shadcn` MCP nếu có) → QA (`axe-core`, `find-break-ui`, `state-machine`, `interface-review`) → Blind Critique (`design-critic`) → Ship.
2. **[figma-production-ship.md](.agents/workflows/figma-production-ship.md):** Ghim 1 `fileKey` & duyệt Build Plan → `ui-builder` dựng trong Section mới → `figma-auditor` + `token_scanner` kiểm toán read-only → `design-critic` chấm PNG → Sign-off.
3. **[design-system-extract-and-audit.md](.agents/workflows/design-system-extract-and-audit.md):** Trích xuất & lint `DESIGN.md` → Audit drift (Web hoặc Figma) → Sửa gọn các mục Designer chọn.

### Ranh giới quyền của 3 Roles (`.agents/roles/`)
- **`ui-builder`** (`write_scoped`, track `figma`): Chỉ ghi trong 1 Section mới ở file đã ghim, theo đúng Build Plan đã duyệt; cấm sửa thư viện gốc.
- **`figma-auditor`** (`read_only`, track `figma`): Chỉ đọc và báo cáo lỗi token/contrast/layout; không gọi lệnh ghi `use_figma`.
- **`design-critic`** (`read_only`, track `web`, `figma`, `demo`): Chấm điểm độc lập 1–4 trên ảnh render theo Evidence Gate; không tự sửa file, không tuyên bố "approved".

---

## 5. Cách bảo trì & mở rộng Studio (Single Source of Truth)

Mọi cấu hình Studio quản lý tập trung tại **`ontology/catalog.json`** (kiểm định bởi `ontology/schema/catalog.schema.json`).

### Khi thêm hoặc xóa Skill / Role / Workflow / Rule
1. Thêm hoặc sửa file nguồn trong `.agents/skills/`, `.agents/roles/`, `.agents/workflows/`, hoặc `.agents/rules/`.
2. Cập nhật đăng ký tương ứng trong **`ontology/catalog.json`** (và `.agents/rules/design-tracks.md` nếu là skill mới).
3. Chạy lệnh build để tự sinh lại toàn bộ file dẫn xuất:
   ```bash
   python3 tools/ontology.py build
   ```
   Lệnh này tự động cập nhật **4 file**: `ontology/graph.json`, `llms.txt`, `llms-full.txt`, và khối danh sách skills trong `README.md`.
4. Kiểm tra toàn vẹn trước khi commit:
   ```bash
   python3 tools/ontology.py check
   python3 -m unittest -v tests/test_ontology.py
   ```

> **Lưu ý quan trọng:** Không sửa tay `ontology/graph.json`, `llms.txt`, `llms-full.txt` hoặc nội dung giữa `<!-- BEGIN:ONTOLOGY_SKILLS -->` và `<!-- END:ONTOLOGY_SKILLS -->` trong `README.md`. GitHub Actions (`.github/workflows/ci.yml`) sẽ báo fail nếu các file này lệch với `ontology/catalog.json`.


## Glossary: tra cứu khái niệm trước khi áp dụng

Đọc [GLOSSARY.md](GLOSSARY.md) khi cần phân biệt thuật ngữ. Chỉnh nguồn
`ontology/glossary.json`, chạy `python3 tools/ontology.py build` rồi `check`.
Các ví dụ truy vấn tiếng Việt và quan hệ với Ontology nằm ở
[ontology/README.md](ontology/README.md#glossary-liên-kết-context-map).
