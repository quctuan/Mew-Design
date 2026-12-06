# 🎨 Mew-Design Studio: Agent System Operating Charter

Chào mừng bạn đến với **Mew-Design AI Studio System**. Tài liệu này định nghĩa hệ quy chuẩn vận hành tinh gọn, tiêu chuẩn UI mặc định luôn bật, và bản đồ phối hợp giữa Rules – Roles – Skills trong quá trình phát triển sản phẩm.

---

## 🏛️ 1. Triết lý & Tiêu chuẩn UI Mặc định (ALWAYS-ON)

Mọi Agent khi đụng vào **bất kỳ giao diện nào (Web/React/CSS/HTML/Figma)** đều **BẮT BUỘC tự động áp dụng** bộ 9 tiêu chuẩn **`baseline-ui` + `better-accessibility` + `better-colors` + `better-interface` + `better-layout` + `better-motion` + `better-typography` + `better-ui` + `better-writing`** (định nghĩa chi tiết tại [ui-craft-standards.md](.agents/rules/ui-craft-standards.md)) — **không chờ người dùng phải gọi skill**:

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
| **Design Critic** | [design-critic.md](.agents/roles/design-critic.md) | `ui-craft-standards` (mặc định) + `fixing-accessibility` + `design-critique` | Giám khảo độc lập chấm điểm screenshot/PNG theo thang 1–4, áp dụng Evidence Gate (chỉ báo lỗi có bằng chứng + 1 cách sửa cụ thể). |
| **UI Builder** | [ui-builder.md](.agents/roles/ui-builder.md) | `figma-design-system-ui` + `figma-mcp-api` + `ui-craft-standards` | Dựng Production UI chuẩn xác trên Figma từ Build Plan đã duyệt, bound tokens, giữ đúng concentric radius / optical alignment / `tabular-nums`. |
| **Figma Auditor** | [figma-auditor.md](.agents/roles/figma-auditor.md) | `figma-mcp-api` + `token_scanner` + `ui-craft-standards` + `fixing-accessibility` | Kiểm toán file Figma read-only: đo % token compliance, kiểm tra component reuse, contrast và layout hygiene. |

---

## 🔄 3. Vòng đời Phối hợp (Workflow Lifecycle)

```mermaid
flowchart TD
    A[Stakeholder Brief / URD] --> B{Phân loại Luồng}

    B -->|Nội bộ / Fast-Track VNPT| C[Phân tích URD & Specs]
    C --> D[jira_logwork_automation: Tạo Sub-task & Log work]

    B -->|Web / React UI| E["Code UI (Mặc định: 9 skills ui-craft-standards + fixing-accessibility)"]
    E --> F["QA: axe-core / find-break-ui / state-machine / interface-review"]
    F --> G[design-critique: Chấm điểm Screenshot]

    B -->|Figma Design System| H[figma-mcp-api + figma-design-system-ui]
    H --> I[Figma Auditor + token_scanner: Kiểm toán Token]

    B -->|Marketing Demo / Video| J[stageshow / remotion-best-practices / hyperframes]

    G & I & J --> K[Dev Hand-off & Nghiệm thu Sản phẩm]
```

---

## 🧰 4. Phân tầng Kích hoạt 26 Core Skills

### Lớp 1: Mặc định luôn bật cho mọi UI (Always-On — 9 skills)
*(Áp dụng tự động qua rule `ui-craft-standards.md`, tự mở sub-doc khi cần chi tiết)*
- [`baseline-ui`](.agents/skills/baseline-ui/SKILL.md): Bộ luật cứng `MUST/SHOULD/NEVER` chống AI slop trên web/React/Tailwind.
- [`better-ui`](.agents/skills/better-ui/SKILL.md): Thông số chuẩn xác cho surface, concentric radius, optical alignment, shadows, image outlines và icon states.
- [`better-motion`](.agents/skills/better-motion/SKILL.md): Quy tắc chọn motion theo tần suất, physics (`bounce: 0`, press `0.96`), công thức enter/exit/icon swap/layoutId/drag và performance.

- [`better-accessibility`](.agents/skills/better-accessibility/SKILL.md): Keyboard, focus, semantics, screen reader và khả năng tiếp cận.
- [`better-colors`](.agents/skills/better-colors/SKILL.md): Semantic tokens, bảng màu, theme và tương phản.
- [`better-interface`](.agents/skills/better-interface/SKILL.md): Rà soát cuối mặc định trên toàn giao diện, ghi rõ bằng chứng và giới hạn.
- [`better-layout`](.agents/skills/better-layout/SKILL.md): Grouping, alignment, spacing hierarchy và responsive.
- [`better-typography`](.agents/skills/better-typography/SKILL.md): Thang chữ, wrapping, line-height và khả năng đọc.
- [`better-writing`](.agents/skills/better-writing/SKILL.md): Nhãn, thông báo lỗi, empty state và hướng dẫn hành động.

Đọc cả 9 file `SKILL.md` trước tác vụ UI; các tài liệu chuyên sâu chỉ nạp khi cần. Áp dụng theo nền tảng và phạm vi role; đánh dấu không áp dụng khi cần.

### Lớp 2: Tự động gọi theo ngữ cảnh công việc (Context-Triggered — 9 skills)
- [`fixing-accessibility`](.agents/skills/fixing-accessibility/SKILL.md): Tự gọi khi làm form, dialog, menu, interactive control để đảm bảo ARIA, keyboard, focus trap, WCAG contrast.
- [`figma-mcp-api`](.agents/skills/figma-mcp-api/SKILL.md): Tự gọi trước mọi truy vấn/ghi Figma Plugin API qua `use_figma`.
- [`figma-design-system-ui`](.agents/skills/figma-design-system-ui/SKILL.md): Tự gọi khi dựng Production UI trên Figma từ thư viện Design System đã publish.
- [`token_scanner`](.agents/skills/token_scanner/SKILL.md): Tự gọi để đo tỷ lệ token-hoá (% compliance) và chuẩn hóa Design Tokens/Styles trong Figma.
- [`create-design-md`](.agents/skills/create-design-md/SKILL.md): Tự gọi khi cần trích xuất và chuẩn hóa `DESIGN.md` từ repo hoặc URL công khai kèm kiểm định schema.
- [`stageshow`](.agents/skills/stageshow/SKILL.md): Tự gọi khi dựng ảnh minh họa sản phẩm giả lập (faux UI) hoặc walkthrough có con trỏ hoạt họa cho marketing/docs.
- [`remotion-best-practices`](.agents/skills/remotion-best-practices/SKILL.md): Tự gọi khi dựng video MP4 / motion deck lập trình bằng React (Remotion).
- [`hyperframes`](.agents/skills/hyperframes/SKILL.md): Tự gọi khi dựng, animate và render video xác định (deterministic) từ HTML bằng HyperFrames (launch films, explainers, vertical clips, captions, overlays).
- [`jira_logwork_automation`](.agents/skills/jira_logwork_automation/SKILL.md): Tự gọi cho quy trình Google Sheet → tạo sub-task Jira → điền link ngược → log work 8h/ngày qua `ego-browser`.

### Lớp 3: Chỉ chạy khi người dùng gọi đích danh (User-Invoked QA/Review/Explore — 8 skills)
- [`find-break-ui`](.agents/skills/find-break-ui/SKILL.md): Dựng trang scratch cô lập 1 component và stress-test toàn bộ kịch bản khắc nghiệt (chuỗi siêu dài, 0 item, khung hẹp...) để tìm chỗ vỡ layout.
- [`state-machine`](.agents/skills/state-machine/SKILL.md): Dựng trang workbench tạm với switcher chuyển mọi trạng thái của 1 component (`loading`, `empty`, `error`, phân quyền...) bằng mock data giống thật.
- [`design-critique`](.agents/skills/design-critique/SKILL.md): Chạy vòng chấm điểm độc lập với `design-critic` trên ảnh render/screenshot, lưu lịch sử vào `CRITIQUE.md`.
- [`interface-review`](.agents/skills/interface-review/SKILL.md): Review thay đổi UI (git diff / PR) qua cả 7 domain khi được gọi.
- [`variant`](.agents/skills/variant/SKILL.md): Tạo và so sánh nhiều phương án UI ngay trên trang thật khi được gọi.
- [`explain-interface`](.agents/skills/explain-interface/SKILL.md): Giải phẫu kỹ thuật giao diện tham chiếu từ URL/screenshot khi được gọi.
- [`ui-ux-pro-max`](.agents/skills/ui-ux-pro-max/SKILL.md): Tra cứu nhanh art direction, bảng màu, cặp font và style theo ngành ở giai đoạn Explore/Concept.
- [`design-os-code2flow`](.agents/skills/design-os-code2flow/SKILL.md): Chuyển codebase Next.js thành sơ đồ user-flow kèm screenshot thật (100% local).

---

## 📜 5. Quy tắc Vận hành Studio (6 Core Rules — Luôn bật)

Hệ thống tuân thủ 6 quy tắc cốt lõi tại `.agents/rules/`:
1. [ui-craft-standards.md](.agents/rules/ui-craft-standards.md): Tiêu chuẩn UI mặc định luôn bật hợp nhất từ 9 skills (`baseline-ui` + trọn bộ 8 `better-*`).
2. [design-tracks.md](.agents/rules/design-tracks.md): Phân tầng kích hoạt skill và 5 bước lập kế hoạch dựng UI (Component reuse, new components, states, hierarchy, edge cases).
3. [explore-vs-final.md](.agents/rules/explore-vs-final.md): Tách bạch ranh giới giữa bản nháp tìm kiếm ý tưởng và bản bàn giao kỹ thuật.
4. [figma-workflow.md](.agents/rules/figma-workflow.md): Ghim File Key, lưu restore point trước mỗi lần ghi, kiểm tra canvas sau mỗi hành động ghi.
5. [designer-in-the-loop.md](.agents/rules/designer-in-the-loop.md): Designer là người đưa ra quyết định cuối cùng về gu thẩm mỹ và phương án lựa chọn.
6. [writing-style.md](.agents/rules/writing-style.md): Chuẩn mực ngôn từ trong specs & UI copy: súc tích, chính xác, không phóng đại.

### Các Điều Cấm Bất Di Bất Dịch:
- **CẤM Tự ý vẽ đè lên component thư viện chung:** Thư viện thiết kế dùng chung luôn là Read-only trừ khi có chỉ định rõ ràng.
- **CẤM Bỏ qua bước kiểm toán Token:** Tất cả UI sản phẩm trước khi bàn giao dev phải được chạy qua `token_scanner` hoặc `figma-auditor`.
- **Phân tách Production UI vs Demo:** Chỉ dùng `stageshow` / `remotion-best-practices` cho ảnh minh họa/walkthrough/video marketing; với sản phẩm thật luôn áp dụng mặc định bộ 9 skills `ui-craft-standards` và `fixing-accessibility`.


---

## 🧭 6. Ontology — Bản đồ tri thức cho Agent

Ontology bổ sung lớp liên kết giữa **Rules – Roles – Skills – Workflows – Track**,
để agent tìm đúng hướng dẫn và truy lại nguồn trước khi quyết định. Sáu file rule
vẫn là nguồn chính thức; phần giải thích, điều kiện và ngoại lệ trong đó được giữ nguyên.

> Phần overview phía trên giữ theo bản trước. Danh sách kích hoạt skill hiện hành
> được quy định tại [design-tracks](.agents/rules/design-tracks.md) và
> [ui-craft-standards](.agents/rules/ui-craft-standards.md); đọc các nguồn này khi thực hiện công việc.

### Cấu trúc và vai trò

| Thành phần | Vai trò |
| --- | --- |
| [AGENTS.md](AGENTS.md) và [.agents/AGENTS.md](.agents/AGENTS.md) | Điểm vào và hướng dẫn phân loại công việc |
| [catalog.json](ontology/catalog.json) | ID của policy và phạm vi track áp dụng |
| [graph.json](ontology/graph.json) | Bản đồ sinh từ nguồn: đối tượng, quan hệ, đường dẫn và hash |
| [ontology.py](tools/ontology.py) | Công cụ dựng, kiểm tra và truy vấn bản đồ |
| [Tài liệu ontology](ontology/README.md) | Mô hình dữ liệu, cách sử dụng và giới hạn |
| [Phạm vi chuyển đổi](ontology/MIGRATION.md) | Những gì đã chuyển đổi và dữ liệu cần bổ sung |

Graph hiện liên kết các loại Track, RuleDocument, RuleSection, Skill, Role và
Workflow qua các quan hệ `applies_to`, `part_of`, `mentions`. Quan hệ `mentions`
giúp tìm tài liệu liên quan, không tự kích hoạt skill hoặc cấp quyền hành động.

### Tuyến làm việc có Ontology

```text
Brief → Chọn track → Tra cứu rule và nguồn → Đọc điều kiện áp dụng
      → Chọn skill/role/workflow → Thực hiện → Kiểm tra và ghi căn cứ
```

```sh
# Dựng lại bản đồ khi nguồn thay đổi
python3 tools/ontology.py build

# Kiểm tra độ phủ rule, nguồn, ID và liên kết
python3 tools/ontology.py check

# Ví dụ tìm hướng dẫn liên quan Button trong track Figma
python3 tools/ontology.py query --track figma --subject Button
```

Agent cần đọc đầy đủ các `mandatory_sources` được trả về, kể cả khi tìm theo chủ
đề không có kết quả. Khi thiếu dữ liệu hoặc các nguồn mâu thuẫn, cần làm rõ với
designer thay vì đoán.

**Giới hạn hiện tại:** đây là ontology cho chính sách vận hành studio. Token,
component, slot và quyết định riêng của sản phẩm cần được bổ sung từ dữ liệu đã
xác minh. Truy vấn hiện tìm theo chuỗi và quan hệ đã ghi; kiểm tra graph không
thay thế kiểm tra UI/Figma, token audit hay phê duyệt của designer.
