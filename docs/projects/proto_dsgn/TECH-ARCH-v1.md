# Kiến trúc Kỹ thuật v1 — `proto.dsgn`

> **Tài liệu nguồn:** [PRD-v1.md](PRD-v1.md)  
> **Codebase nền:** `quctuan/proto.dsgn` (`apps/web` Next.js 16 + React 18, `apps/daemon` Node ESM, `packages/contracts`)  
> **Mục tiêu:** Thiết kế chi tiết 4 trụ cột kỹ thuật v1 — **(1) React+Tailwind AST Sync Engine**, **(2) Smart Selection Overlay & Direct Manipulation**, **(3) Right Inspector Panel**, **(4) UI Annotation (Agentation)** — cùng lớp **Agent Execution Adapter** sẵn sàng cho Web multi-user (Phase 2).

---

## 1. Chẩn đoán Nguyên nhân gốc trong Codebase hiện tại

Kiểm tra thực tế mã nguồn `proto.dsgn` cho thấy chính xác lý do gây ra 2 painpoint lớn hiện nay:

| Painpoint người dùng | File gốc đang gây lỗi trong `proto.dsgn` | Nguyên nhân kỹ thuật |
| :--- | :--- | :--- |
| **1. Khó chọn đúng layer lồng nhau trong iframe** | `apps/web/src/edit-mode/bridge.ts` (1.548 dòng)<br>`apps/web/src/runtime/inspect-selection-overlay.ts` | - Định danh node bằng `path-0-2-1` tính từ DOM runtime (`manualEditDomPathForElement`), dễ trượt khi React re-render.<br>- Overlay vẽ bằng ShadowDOM **bên trong iframe** kèm `MutationObserver` toàn `document.body` gây giật.<br>- Thiếu `elementsFromPoint(x, y)` cho `Cmd+Click` xuyên lớp, thiếu Figma drill-down (click = nhóm, double-click = con), thiếu Layer Tree 2 chiều. |
| **2. Sửa style bị trễ / không ghi đúng vào code** | `apps/web/src/edit-mode/source-patches.ts` (767 dòng)<br>`apps/web/src/edit-mode/visual-edit.ts`<br>`apps/web/src/components/VisualEditPanel.tsx` | - Engine đang parse **HTML** (`parse5`) và ghi **inline `style=""`** + nhúng script hack `od-manual-edit-runtime-overrides` với `MutationObserver` trên `#root`.<br>- `VisualEditPanel` giữ buffer cục bộ chờ bấm Save; nếu agent hoặc file watcher sửa file (`source !== base`) thì panel bị **khóa cứng (`locked = true`)**.<br>- Kéo thả tự do ghi `transform: translate(...)` thay vì sửa layout/thứ tự thực. |
| **3. Legacy Comment giá trị thấp với AI** | `apps/web/src/comments/*` | Chỉ lưu pin + text + `htmlHint` rời rạc; thiếu 4 chế độ capture kiểu Agentation (Area Drag, Text Highlight, Animation Freeze) và thiếu bộ xuất Structured Context chuẩn cho Coding Agent. |

---

## 2. Kiến trúc Tổng thể (System Data Flow)

```mermaid
flowchart LR
    subgraph Host["apps/web (Host Workbench)"]
        OV["Host Selection Overlay\n(BoundingBox, Alt-Guides, Resize, Reorder, Annotation Pins)"]
        LT["Layer Tree & Breadcrumb"]
        RI["Right Inspector Panel\n(7 Property Groups + Element Prompt)"]
        AN["UI Annotation Store\n(Click / Area / Text / Freeze)"]
        TX["Unified Transaction & Undo/Redo Bus"]
    end

    subgraph Preview["Preview Runtime (Sandboxed Iframe)"]
        BUND["React + Tailwind v4 Preview Bundler\n(AST injects transient data-oid)"]
        BRIDGE["Thin Iframe Sensor Bridge\n(elementsFromPoint, computedStyles, Optimistic DOM patch)"]
    end

    subgraph Engine["packages/tailwind-ast-engine (New Workspace Pkg)"]
        PARSE["TSX AST Parser (@babel/parser)"]
        TW["Tailwind v4 Class Mapper + tailwind-merge"]
        PATCH["Surgical Byte Patcher (magic-string)"]
    end

    subgraph AI["Agent Execution Adapter"]
        CLI["Phase 1: LocalCLIDriver\n(apps/daemon/src/agent-protocol: acp / codex)"]
        CLOUD["Phase 2: CloudSandboxDriver\n(Multi-user Web Container + LLM API)"]
    end

    OV <-->|"postMessage (rect, hit-stack, preview patch)"| BRIDGE
    RI --> TX
    OV --> TX
    TX -->|"Optimistic 60fps"| BRIDGE
    TX -->|"Atomic Commit"| PATCH
    PARSE --> TW --> PATCH
    PATCH -->|"Write clean .tsx"| BUND
    AN -->|"Structured Markdown / JSON Payload"| AI
    RI -->|"Element-Scoped Prompt"| AI
    AI -->|"Edit .tsx"| BUND
```

---

## 3. Trụ cột 1: React + Tailwind AST Sync Engine

Tạo package mới **`packages/tailwind-ast-engine`** (dùng chung cho cả `apps/web` browser worker lẫn `apps/daemon` server) thay thế hoàn toàn `source-patches.ts` (HTML/`parse5`).

### 3.1. Preview Bundler & Transient `data-oid` Instrumentation
- **Build pipeline cho Preview:** Biên dịch các file `.tsx` của project bằng `esbuild-wasm` (chạy được cả local lẫn Web multi-user ở Phase 2) kèm **Tailwind CSS v4** (`@tailwindcss/browser` hoặc Tailwind CSS Oxide compiler chạy trên file ảo).
- **Zero-pollution Source Mapping (`data-oid`):**
  - Một plugin Babel/SWC nhẹ chạy **chỉ trong bước build preview** gắn thuộc tính tạm lên mọi `JSXOpeningElement`:
    `data-oid="<relativePath>:<startOffset>:<endOffset>"` và `data-od-dynamic="map|expr"` nếu element nằm trong `.map()` hoặc có `className` là biểu thức động (`cn(...)`, `clsx(...)`, ternary).
  - **File `.tsx` thật trên đĩa KHÔNG bao giờ chứa `data-oid`.**
  - Khi nguồn thay đổi, map `oid → AST node` luôn chính xác tuyệt đối 1–1 theo byte offset.

### 3.2. CSS Property ↔ Tailwind Class Mapper (Bi-directional)
Thay vì ghi `style="padding: 16px; border-radius: 8px"`, engine dùng bảng ánh xạ 2 chiều theo **Tailwind v4 scale**:
1. **Đọc (Source + Computed → Inspector):**
   - Parse `className` string trong JSX AST thành danh sách tokens (`p-4`, `flex`, `gap-3`, `rounded-lg`, `text-sm`, `bg-slate-900`...).
   - Kết hợp `getComputedStyle(el)` từ iframe để hiển thị giá trị thực (`16px`, `#0f172a`) và đánh dấu rõ thuộc tính nào đang đến từ **class trực tiếp**, **kế thừa**, hay **dynamic expression**.
2. **Ghi (Inspector → Tailwind Classes):**
   - Ánh xạ giá trị chuẩn về token gần nhất của Tailwind v4 (ví dụ `16px` → `p-4`, `8px` → `rounded-lg`, `14px` → `text-sm`, `#ffffff` → `bg-white`).
   - Nếu là giá trị lẻ ngoài scale (ví dụ `13px`, `#1b2430`), sinh arbitrary value sạch: `p-[13px]`, `bg-[#1b2430]`.
   - Dùng **`tailwind-merge`** để tự động loại bỏ class xung đột (ví dụ đổi `p-4` thành `px-6` hoặc đổi `text-sm` thành `text-lg` không bao giờ để thừa class cũ).
3. **Sửa mã nguồn không phá format (`magic-string`):**
   - Chỉ thay đúng dải byte của `className="..."`, nội dung `JSXText`, hoặc hoán đổi dải byte của 2 `JSXElement` khi Reorder. Giữ nguyên 100% indentation, comments và imports của file `.tsx`.

### 3.3. Optimistic Preview + Atomic Commit (Giải quyết triệt để Painpoint #2)
- **Trong lúc kéo chuột (`phase: 'preview'`):**
  - Host gửi lệnh `od:optimistic-patch` qua `postMessage` vào iframe → `Thin Bridge` áp trực tiếp class/CSS preview lên DOM ở **60fps**, không chạy bundler hay ghi file.
- **Khi nhả chuột / rời ô nhập (`phase: 'commit'`):**
  - Host gọi `tailwind-ast-engine` áp patch 1 lần vào `.tsx`, đẩy 1 entry duy nhất vào **Unified Undo/Redo Stack**, lưu thẳng file (bỏ nút Save thủ công gây conflict).
  - Nếu AI Agent hoặc Code Editor sửa file ngoài luồng → engine tính lại `data-oid` sau HMR và giữ nguyên selection theo `(filePath, componentName, astPath)` thay vì khóa cứng panel.

### 3.4. Quy tắc bảo vệ Dynamic Nodes
| Loại `className` / Node | Hành vi của Engine | UI trên Right Inspector |
| :--- | :--- | :--- |
| String literal tĩnh (`className="flex gap-4"`) | Cho phép Visual Edit 100% | Bình thường |
| `cn("flex gap-4", isActive && "bg-blue-500")` | Sửa vào tham số string gốc đầu tiên của `cn()`/`clsx()` | Hiển thị badge **`Partial Dynamic`** |
| Biểu thức hoàn toàn động / bên trong `.map()` | Cảnh báo sửa sẽ áp cho toàn bộ template vòng lặp | Hiển thị badge **`Dynamic (Loop)`** + nút 1-click **"Edit with AI"** / **"Annotate"** |

---

## 4. Trụ cột 2: Smart Selection Overlay & Direct Manipulation

Thay thế `inspect-selection-overlay.ts` (ShadowDOM trong iframe) và thu gọn `bridge.ts` (1.548 dòng → < 350 dòng) bằng kiến trúc **Thin Sensor + Thick Host Overlay**.

### 4.1. Host Selection Overlay (Nằm ngoài Iframe)
- Di chuyển toàn bộ lớp vẽ (hover outline, selected bounding box, spacing guides khi giữ `Alt/Option`, resize handles, reorder drop-line, annotation pins) lên một **Overlay Layer ở Host (`apps/web`)**, đồng bộ tọa độ qua hàm ánh xạ viewport:
  `hostRect = iframeOrigin + (domRect * canvasZoom)`.
- Không gắn `MutationObserver` toàn `document.body` trong iframe; chỉ cập nhật bounding box khi nhận sự kiện `scroll`, `resize`, `HMR complete`, hoặc kết thúc `optimistic-patch` (debounce theo `requestAnimationFrame`).

### 4.2. Smart Nested Selection (Giải quyết triệt để Painpoint #1)
Trong `Thin Iframe Bridge`, mỗi cú click gửi về Host toàn bộ **Hit Stack** từ `document.elementsFromPoint(clientX, clientY)` (đã lọc chỉ giữ các node có `data-oid`):
1. **Single Click (Contextual):** Chọn phần tử cấp hợp lý (nếu đang chọn 1 container cha, click vào vùng con sẽ chọn con trực tiếp của nó; nếu click ngoài, chọn cấp semantic block cao nhất trong frame hiện tại).
2. **Double Click (Drill-down / Inline Text):** Đi sâu xuống 1 cấp con; nếu là **Text Leaf** tĩnh → bật **Inline Text Edit** ngay tại chỗ.
3. **`Cmd/Ctrl + Click` (Deep Select):** Bỏ qua toàn bộ wrapper, chọn thẳng phần tử lá có `data-oid` sâu nhất dưới con trỏ.
4. **`Alt/Option + Hover`:** Đo khoảng cách px từ element đang chọn tới element đang hover (vẽ thước đỏ kiểu Figma trên Host Overlay).
5. **Breadcrumb (chân canvas) + Layer Tree (cột trái):** Hiển thị toàn bộ cây `data-oid` của screen đang mở; hover/click đồng bộ 2 chiều với Canvas.

### 4.3. Direct Manipulation (Resize & Reorder)
Kế thừa & nâng cấp từ `apps/web/src/edit-mode/canvas-handles.ts`:
- **Resize (8 hướng cạnh/góc):**
  - `preview`: cập nhật kích thước mượt + hiện badge `W × H` trên Host Overlay.
  - `commit`: ghi ra `w-[...] / h-[...]` (hoặc snap vào Tailwind scale khi giữ `Shift`).
- **Reorder trong Flex / Grid Container:**
  - Khi kéo một element con (khác với kéo resize), tính toán vị trí chèn dựa trên trục `flexDirection` (`row` / `col`) hoặc ô `grid`, vẽ **Drop Indicator Line** trên Host Overlay.
  - `commit`: gửi lệnh `{ kind: 'reorder-jsx-child', parentOid, childOid, toIndex }` vào `tailwind-ast-engine` để hoán đổi thực sự thứ tự 2 node JSX trong file `.tsx` (xóa bỏ cơ chế cũ ghi `transform: translate()`).

---

## 5. Trụ cột 3: Right Inspector Panel (Chuẩn Magic Patterns — v1)

Tái cấu trúc `apps/web/src/components/VisualEditPanel.tsx` thành **Right Inspector Panel** duy nhất, chia 2 vùng rõ ràng:

### 5.1. Vùng 1 — Element Header & Scoped AI Prompt (luôn gắn trên cùng)
- **Header:** Tên Component/Tag (`<Button>`), Breadcrumb ngắn (`Card > Footer > Button`), badge `Dynamic` nếu có, nút tạo nhanh **UI Annotation** cho element này.
- **Element-Scoped Prompt Box:** Ô nhập prompt ngay trong panel phải (phím tắt `Cmd+K` khi đang chọn element) — tự động đính kèm `data-oid`, snippet JSX của element đó và gửi qua `AgentExecutionAdapter`.

### 5.2. Vùng 2 — 7 Nhóm Properties Kit (v1)
Mọi ô nhập số hỗ trợ **Scrubbing** (kéo chuột ngang trên label để tăng/giảm mượt 60fps qua Optimistic Patch) + chọn nhanh token Tailwind từ dropdown:

| Nhóm | Điều khiển chính (v1) | Tailwind Output mẫu |
| :--- | :--- | :--- |
| **1. Layout** | `Block / Flex / Grid`, Direction (`row`/`col`), Wrap, Align/Justify 3×3 matrix, `Gap` (`gap-x`, `gap-y`), Grid cols (`1–12`) | `flex flex-col items-center justify-between gap-4`, `grid grid-cols-3` |
| **2. Spacing** | Box model trực quan (Padding & Margin 4 cạnh, nút link `X/Y` hoặc từng cạnh) | `px-6 py-4`, `mt-2` |
| **3. Size** | `W` / `H` + chế độ nhanh **Fixed / Hug (`w-fit`) / Fill (`w-full` / `flex-1`)**, `Min/Max W/H`, `Overflow` | `w-full h-11 max-w-md overflow-hidden` |
| **4. Typography** | Font family, Size, Weight, Line-height, Letter-spacing, Align, Style/Decoration, Text Color | `text-sm font-semibold leading-6 tracking-tight text-slate-900` |
| **5. Fill / Color** | Background color picker + bảng màu **Tailwind Palette** & **Design System Tokens** + Opacity | `bg-blue-600/90`, `bg-surface` |
| **6. Border / Radius** | Border width (4 cạnh hoặc đồng bộ), Style, Color, Corner Radius (đồng bộ hoặc 4 góc) + Shadow preset | `border border-slate-200 rounded-xl shadow-sm` |
| **7. Content & Attrs** | Sửa nhanh `text`, `href`, `src` (kèm upload), `alt`, `placeholder` | Cập nhật trực tiếp JSX text/props |

---

## 6. Trụ cột 4: UI Annotation (Thay thế Comment — chuẩn Agentation)

Xóa bỏ thuật ngữ & UI "Comment" cũ tại `apps/web/src/comments/`, tái cấu trúc thành module **`apps/web/src/annotations/`** (kế thừa hàm tính tọa độ & tái neo `resolveCommentAnchor` đã có).

### 6.1. 4 Chế độ Capture trên Canvas
Thanh công cụ Annotation gọn ở góc dưới canvas (tương tự Agentation):
1. **Element Click:** Click bất kỳ element nào có `data-oid` để gắn pin và nhập note.
2. **Area Drag:** Kéo khoanh 1 vùng hình chữ nhật (dành cho khoảng trống, lỗi căn lề giữa nhiều khối không thuộc 1 element đơn).
3. **Text Highlight:** Bôi đen đoạn văn bản trực tiếp trong preview để ghi chú sửa copy/chính tả.
4. **Animation Freeze:** Nút đóng băng toàn bộ CSS animations, transitions và video trong iframe (`* { animation-play-state: paused !important; transition: none !important; }`) để ghim chính xác trạng thái hover/loading/modal.

### 6.2. Schema `UIAnnotation` (Structured Context Payload)
```ts
export interface UIAnnotation {
  id: string;
  status: 'open' | 'in_progress' | 'resolved';
  mode: 'element' | 'area' | 'text';
  note: string;
  target: {
    oid?: string;                  // "src/components/PricingCard.tsx:42:8"
    filePath: string;
    lineRange?: [number, number];
    componentName?: string;        // "PricingCard"
    cssSelector: string;
    tailwindClasses: string[];
    selectedText?: string;
    computedStyles: {
      fontSize: string;
      color: string;
      backgroundColor: string;
      padding: string;
      margin: string;
      display: string;
    };
    boundingBox: { x: number; y: number; width: number; height: number };
    viewport: { width: number; height: number; route: string };
  };
  createdAt: number;
}
```

### 6.3. Agent Handoff Output (Markdown + Direct Send)
- **Nút "Send to AI Chat":** Đẩy 1 Annotation (hoặc gom nhiều Annotation `open` thành 1 **Batch Task**) thẳng vào khung chat AI đang mở.
- **Nút "Copy for Agent":** Copy sẵn khối Markdown chuẩn hóa để dán vào bất kỳ CLI/IDE nào:
  ```markdown
  ### UI Annotation #1 [open]
  - **Note:** Đổi nút này sang màu primary và tăng padding ngang thêm 8px
  - **Source:** `src/components/PricingCard.tsx` (lines 42–45, `<Button>`)
  - **Classes:** `inline-flex items-center px-3 py-2 bg-slate-100 rounded-md`
  - **Computed:** `padding: 8px 12px; background: rgb(241, 245, 249); size: 112x36px`
  - **Viewport:** `1440×900` (`/pricing`)
  ```
- Sau khi AI sửa xong file tương ứng, hệ thống đối chiếu `filePath` / `oid` và cho phép đánh dấu `resolved` (kèm vòng kiểm tra lại trên canvas).

---

## 7. Agent Execution Adapter & Lộ trình 2 Phase (Local CLI → Multi-User Web)

Tận dụng sẵn cấu trúc star-topology sạch của `apps/daemon/src/agent-protocol/` (`core/`, `acp/`, `codex-app-server/`, `pi-rpc/`):

```ts
// packages/contracts/src/agent-execution.ts
export interface AgentExecutionAdapter {
  readonly mode: 'local-cli' | 'cloud-sandbox';
  runEditTask(input: {
    projectId: string;
    prompt: string;
    selectedElement?: ElementContextPayload;
    annotations?: UIAnnotation[];
    provider: 'codex' | 'claude' | 'antigravity' | 'api';
  }): AsyncIterable<AgentStreamEvent>;
  cancel(taskId: string): Promise<void>;
}
```

| Thành phần | Phase 1: Local Workbench (Ưu tiên làm ngay) | Phase 2: Multi-User Web Deploy (Giống Magic Patterns) |
| :--- | :--- | :--- |
| **Workspace Files** | Thư mục local qua `apps/daemon` | Virtual FS / Isolated Cloud Sandbox (E2B / WebContainers / Fly Machines) |
| **Preview Bundler** | `esbuild-wasm` + Tailwind v4 chạy trực tiếp trên trình duyệt | **Giữ nguyên 100%** (chạy client-side nên scale miễn phí theo số user) |
| **AST Sync, Overlay, Inspector, UI Annotation** | Chạy hoàn toàn ở `apps/web` + `packages/tailwind-ast-engine` | **Giữ nguyên 100%** |
| **AI Backend** | `LocalCLIDriver` → gọi Codex / Claude / Antigravity CLI qua `apps/daemon/src/agent-protocol` | `CloudAPIDriver` → gọi LLM API / Hosted Agent + lưu project/annotations lên DB (Postgres/Supabase) |

---

## 8. Lộ trình Triển khai Đề xuất (4 Sprint Gọn)

| Sprint | Trọng tâm | Tiêu chí nghiệm thu (Definition of Done) |
| :--- | :--- | :--- |
| **Sprint 1** | **React+Tailwind Engine** (`packages/tailwind-ast-engine` + `esbuild-wasm` preview + `data-oid`) | Tạo/mở project React+Tailwind, click bất kỳ element nào trả về đúng `file:line:col`; sửa 1 property ghi ra class Tailwind sạch qua `magic-string`, 0 inline style rác. |
| **Sprint 2** | **Smart Selection Overlay & Direct Manipulation** | Chuyển overlay ra Host; `Cmd+Click` chọn xuyên lớp, double-click drill-down + sửa text, `Alt+Hover` hiện thước đo, Breadcrumb + Layer Tree 2 chiều; kéo Resize (`w-*`/`h-*`) và Reorder con trong Flex/Grid ghi đúng thứ tự JSX. |
| **Sprint 3** | **Right Inspector Panel v1** | Đủ 7 nhóm Properties + scrubbable inputs + Optimistic 60fps + Atomic Undo/Redo + `Dynamic` badge + Element-Scoped Prompt Box kết nối `LocalCLIDriver`. |
| **Sprint 4** | **UI Annotation (Agentation)** | Xóa legacy Comment UI; hoàn thiện 4 chế độ capture (Element / Area / Text / Freeze) + Structured Markdown output + Batch Send-to-AI-Chat + trạng thái `open`/`resolved`. |
