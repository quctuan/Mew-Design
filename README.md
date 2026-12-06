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

<!-- BEGIN:ONTOLOGY_SKILLS -->
## 🧰 4. Phân tầng Kích hoạt 27 Core Skills

*(Khối này được sinh tự động từ `ontology/catalog.json` qua `python3 tools/ontology.py build` — không sửa tay.)*

### Lớp 1: Mặc định luôn bật cho mọi UI (Always-On — 9 skills)
*(Áp dụng tự động qua rule `ui-craft-standards.md`, tự mở sub-doc khi cần chi tiết)*
- [`baseline-ui`](.agents/skills/baseline-ui/SKILL.md): Quickly deslop web/React/Tailwind UI code by enforcing hard MUST/SHOULD/NEVER constraints on spacing, hierarchy, typography, animation, and layout. Use when web UI code needs a…
- [`better-accessibility`](.agents/skills/better-accessibility/SKILL.md): Reviews and fixes keyboard and focus behavior, ARIA, accessible names, forms, screen-reader announcements, motion and zoom against WCAG 2.2.
- [`better-colors`](.agents/skills/better-colors/SKILL.md): Builds and checks color systems by generating palettes, naming semantic tokens, converting between formats and measuring contrast.
- [`better-interface`](.agents/skills/better-interface/SKILL.md): Reviews a screen, flow or whole interface across accessibility, layout, writing, typography, color, UI polish and motion, and returns one ranked report.
- [`better-layout`](.agents/skills/better-layout/SKILL.md): Sets grouping, alignment, reading order, responsive structure and room for translated text, so a layout holds up when it is resized, translated or mirrored.
- [`better-motion`](.agents/skills/better-motion/SKILL.md): Decides what should animate and builds it, with exact values for duration, easing, scale and distance and recipes for enters, exits, icon swaps, shared layout animation and drag.
- [`better-typography`](.agents/skills/better-typography/SKILL.md): Sets and reviews how text renders, from the type scale and spacing to font features, wrapping, truncation and punctuation.
- [`better-ui`](.agents/skills/better-ui/SKILL.md): Polishes surfaces and icons with exact values for border radius, optical alignment, shadows and icon states.
- [`better-writing`](.agents/skills/better-writing/SKILL.md): Writes and reviews interface copy, from labels and errors to empty states and confirmations, so it matches the product's voice and tells people what to do next.

Đọc cả 9 file `SKILL.md` trước tác vụ UI; các tài liệu chuyên sâu chỉ nạp khi cần. Áp dụng theo nền tảng và phạm vi role; đánh dấu không áp dụng khi cần.

### Lớp 2: Tự động gọi theo ngữ cảnh công việc (Context-Triggered — 9 skills)
- [`create-design-md`](.agents/skills/create-design-md/SKILL.md): Create or update a DESIGN.md from an existing product repository or public website. Use when asked to document an interface's design language, reconstruct its visual system, ext…
- [`figma-design-system-ui`](.agents/skills/figma-design-system-ui/SKILL.md): Build production UI in Figma through Figma MCP from the destination file's published design system. Carries the library access checks, publish rules, variable-mode traps, token-…
- [`figma-mcp-api`](.agents/skills/figma-mcp-api/SKILL.md): Use the directly connected Figma MCP to inspect libraries, reuse components, bind variables, and safely edit Figma files with use_figma. Load before Figma Plugin API queries or…
- [`fixing-accessibility`](.agents/skills/fixing-accessibility/SKILL.md): Audit and fix HTML accessibility issues including ARIA labels, keyboard navigation, focus management, color contrast, and form errors. Use when adding interactive controls, form…
- [`hyperframes`](.agents/skills/hyperframes/SKILL.md): Read first to make, edit, animate or render any video with HyperFrames (HTML rendered to video), including launch films, explainers, music videos, charts, maps, vertical clips,…
- [`jira_logwork_automation`](.agents/skills/jira_logwork_automation/SKILL.md): Quy trình tự động hóa end-to-end từ Google Sheet: Nhận link Google Sheet các đầu việc (giống bảng Excel Logwork), tự động trích xuất các task theo PIC (UI/UX Tuấn), tạo Jira Sub…
- [`remotion-best-practices`](.agents/skills/remotion-best-practices/SKILL.md): Router for all Remotion skills
- [`stageshow`](.agents/skills/stageshow/SKILL.md): Build faux product UI that looks like a real product, as a still illustration or an animated demo with a cursor. Browser and app windows, dashboards, phones, notifications, term…
- [`token_scanner`](.agents/skills/token_scanner/SKILL.md): Kỹ năng kiểm toán (Audit), đo lường tỷ lệ token-hoá (% compliance) và chuẩn hóa Design Tokens / Styles trong Figma. Quét màu (fills/strokes), corner radius, spacing/padding, typ…

### Lớp 3: Chỉ chạy khi người dùng gọi đích danh (User-Invoked QA/Review/Explore — 9 skills)
- [`design-critique`](.agents/skills/design-critique/SKILL.md): Run a scored critique loop on rendered screens with one persistent, blind design-critic agent, calibrated to the team's own anchors and rulebook, and turn what it finds into las…
- [`design-os-code2flow`](.agents/skills/design-os-code2flow/SKILL.md): Use when working with DESIGN:OS Code2Flow — Local-first AST codebase-to-user-flow mapper and 11-heuristic UX gap auditor across 7 frontend and mobile frameworks.
- [`explain-interface`](.agents/skills/explain-interface/SKILL.md): Explains how a website, a visual effect or an animation was built, from a live URL or a screenshot.
- [`find-break-ui`](.agents/skills/find-break-ui/SKILL.md): Renders a component you choose under every scenario that can reach it on a temporary page and stress tests it.
- [`interface-review`](.agents/skills/interface-review/SKILL.md): Reviews a branch, pull request or uncommitted change for the interface problems it introduced or regressed, across accessibility, layout, writing, typography, color, UI and motion.
- [`pick-design-tools`](.agents/skills/pick-design-tools/SKILL.md): Use when a user asks which AI design tool, design MCP server or agent skill to use for a UI, design-system, design-to-code, 3D or motion task. Picks from the Awesome AI Design d…
- [`state-machine`](.agents/skills/state-machine/SKILL.md): Renders every state of a component you choose on a throwaway page, with mock data and a switcher, so you can work on each state.
- [`ui-ux-pro-max`](.agents/skills/ui-ux-pro-max/SKILL.md): UI/UX design intelligence for web, mobile, and desktop. This skill should be used when designing, building, reviewing, or fixing interfaces, including pages, components, design…
- [`variant`](.agents/skills/variant/SKILL.md): Builds multiple variants of a component you're working on and helps you iterate and pick one.
<!-- END:ONTOLOGY_SKILLS -->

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
| [catalog.json](ontology/catalog.json) & [catalog.schema.json](ontology/schema/catalog.schema.json) | Single Source of Truth (được kiểm định JSON Schema) cho toàn bộ policy, skill tiers, roles và workflows |
| [graph.json](ontology/graph.json), [llms.txt](llms.txt), [llms-full.txt](llms-full.txt) | Bản đồ Context Map và bản tóm tắt thân thiện cho mọi AI Agent (sinh tự động, không sửa tay) |
| [ontology.py](tools/ontology.py) | Công cụ dựng, đồng bộ `README.md`/`llms*.txt`, kiểm tra drift và truy vấn bản đồ |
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


## 📖 7. Glossary — Ngôn ngữ chung cho người và agent

[Glossary](GLOSSARY.md) thống nhất 32 thuật ngữ của studio, từ rule, skill, role
đến component, gate, approval và evidence. Mỗi thuật ngữ có ID, cách gọi khác,
định nghĩa, điểm dễ nhầm và nguồn. Đây là định nghĩa sử dụng trong Mew-Design,
không phải một bộ tiêu chuẩn phổ quát.

Nguồn là [ontology/glossary.json](ontology/glossary.json); bảng Markdown được sinh
khi build. Term nối với tài nguyên có sẵn bằng `related_to`, với loại đối tượng
bằng `defines`. Các thuật ngữ sản phẩm như Button chưa tự tạo inventory sản phẩm.

```sh
python3 tools/ontology.py query --track figma --subject "nút bấm"
python3 tools/ontology.py query --track figma --subject "chỉ đọc"
```

Agent giải nghĩa thuật ngữ trước, đọc nguồn và phạm vi áp dụng sau. Glossary không
cấp quyền, không thay thế policy, không tự xác nhận kết quả UI đã đạt.
