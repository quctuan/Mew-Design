# Sprint 2 Spec — Smart Selection Overlay, Direct Manipulation & Live React+Tailwind Preview

> **Parent Docs:** [PRD-v1.md](PRD-v1.md) · [TECH-ARCH-v1.md](TECH-ARCH-v1.md) · [SPRINT-1-SPEC.md](SPRINT-1-SPEC.md)  
> **Target Repo:** `quctuan/proto.dsgn` (nhánh đề xuất: `feat/sprint-2-smart-canvas-overlay`, tách từ `feat/sprint-1-tailwind-ast-engine` @ `9145a94`)  
> **Tiền đề đã xong (Sprint 1):** `@open-design/tailwind-ast-engine` (30/30 tests), dual-mode adapter trong `apps/web/src/edit-mode/` (89/89 tests), `NOTICE` Apache-2.0.  
> **Mục tiêu Sprint 2:** Đưa engine Sprint 1 lên **UI Canvas thật chạy được trên `localhost`**, giải quyết triệt để **Painpoint #1 (chọn chính xác layer lồng nhau)** và mở khóa **Direct Manipulation** (kéo Resize ra Tailwind `w-*`/`h-*`, kéo Reorder Flex/Grid đổi thứ tự JSX thật, Double-click sửa text tại chỗ, Layer Tree + Breadcrumb 2 chiều).

---

## 1. Kiến trúc Chiến lược & Quy tắc chống phình Monolith

Kiểm tra thực tế codebase `proto.dsgn` cho thấy 2 nút thắt cần xử lý ngay trong thiết kế Sprint 2:
1. `apps/web/src/components/FileViewer.tsx` dài **20.955 dòng** và `apps/web/src/edit-mode/bridge.ts` dài **1.548 dòng**. Mọi logic Canvas v2 **KHÔNG** viết nhồi vào 2 file này — toàn bộ đặt trong module độc lập **`apps/web/src/canvas-v2/`**, chỉ nối vào `PrototypeWorkspace.tsx` và `FileViewer.tsx` qua điểm gắn tối giản (< 60 dòng).
2. `apps/web/src/components/PrototypeWorkspace.tsx` (dòng 67–69) hiện chỉ lọc file `/\.html?$/i`. Cần mở rộng bộ lọc sang **dual-mode** (`html` + `tsx`/`jsx` screen entries) và gắn `ReactTailwindPreviewFrame` chạy `bundlePreviewProject` (`esbuild-wasm`) ngay trên trình duyệt để mở `localhost` là thấy và chỉnh sửa được màn hình React+Tailwind ngay.

### Sơ đồ Luồng dữ liệu Thin Sensor ↔ Host Overlay

```mermaid
flowchart LR
    subgraph Iframe["Sandboxed React+Tailwind Iframe"]
        DOM["Rendered JSX\n(transient data-oid, data-od-dynamic)"]
        SENSOR["Thin Iframe Sensor (< 260 lines)\n• elementsFromPoint Hit Stack\n• getBoundingClientRect + getComputedStyle\n• 60fps window.__protoPreview.applyOptimistic\n• Inline Text contentEditable controller"]
    end

    subgraph Host["apps/web/src/canvas-v2/ (Host Layer)"]
        FRAME["ReactTailwindPreviewFrame\n(esbuild-wasm worker + iframe srcDoc)"]
        STATE["useCanvasSelectionStore\n(selectedOid, hoverOid, altKey, hitStack, oidRemap)"]
        OVERLAY["HostSelectionOverlay\n• Hover & Selected Box + Dynamic Badge\n• Alt+Hover Spacing Guides (red px lines)\n• 8-Direction Resize Handles + Shift Snap\n• Flex/Grid Drag Reorder + DropLine"]
        NAV["LayerTreePanel + CanvasBreadcrumb\n(2-way sync with listJsxTree)"]
    end

    subgraph Engine["@open-design/tailwind-ast-engine"]
        AST["applyAstPatches (style / text / reorder / remove)\n+ oidRemap"]
    end

    DOM <--> SENSOR
    SENSOR <-->|"Typed postMessage (rAF throttled)"| FRAME
    FRAME <--> STATE
    STATE <--> OVERLAY
    STATE <--> NAV
    OVERLAY -->|"phase: preview (60fps)"| SENSOR
    OVERLAY -->|"phase: commit (atomic)"| AST
    AST -->|"updated .tsx + oidRemap"| FRAME
    AST -->|"keep selection locked"| STATE
```

---

## 2. Bản đồ Tái sử dụng (Onlook v2.0.2 Apache-2.0 & `proto.dsgn` hiện có)

| Thành phần Sprint 2 | Nguồn tham khảo / Kế thừa | Cách áp dụng (Clean Adaptation) |
| :--- | :--- | :--- |
| **Spacing Bands & Measurement Math (`Alt+Hover`)** | `onlook-dev/onlook` (`v2.0.2`) spacing distance math | Tính 4 khoảng cách biên (top/right/bottom/left) giữa `selectedRect` và `hoveredRect` (kể cả lồng nhau cha–con lẫn anh–em), vẽ trên Host Overlay thay vì trong iframe. |
| **Reorder `DropLine` & Flex/Grid Slot Calculation** | `onlook-dev/onlook` (`v2.0.2`) `DropLine` + `useRowDrag` | Tính trục `row` / `column` / `grid` của container cha từ `siblingRects`, vẽ thanh line xanh 2px + chốt `toIndex` gửi vào `reorder-jsx-child`. |
| **Pointer Capture & Gesture Lifecycle** | `apps/web/src/edit-mode/canvas-handles.ts` (đã có trong `proto.dsgn`) | Kế thừa vòng đời `preview / commit / cancel`, `setPointerCapture`, `Escape` hủy kéo, bỏ cơ chế cũ ghi inline `el.style.width` và đổi sang gọi `applyOptimistic` + `set-tailwind-styles`. |
| **Zero-MutationObserver Discipline** | Nguyên tắc chống giật từ `TECH-ARCH-v1.md` §4.1 | **Cấm** gắn `MutationObserver` lên `document.body` (khác hẳn `inspect-selection-overlay.ts` cũ); chỉ re-measure theo `rAF` khi `scroll`, `resize`, `HMR done`, hoặc sau `applyOptimistic`. |

---

## 3. Cấu trúc Module Sprint 2

```text
apps/web/src/canvas-v2/
├── protocol.ts                    # Typed postMessage contracts (Sensor <-> Host)
├── thin-sensor-script.ts          # Inline sensor script (< 260 dòng) nhúng vào iframe preview
├── esbuild-browser.ts             # Singleton init esbuild-wasm (CDN/public wasm + cache)
├── geometry.ts                    # iframe->host rect mapping, Alt+Hover distance math, DropLine index math, Tailwind scale snap
├── useCanvasSelection.ts          # Selection state, contextual/deep hit-stack resolver, oidRemap handler
├── ReactTailwindPreviewFrame.tsx  # Bundles virtual .tsx files via bundlePreviewProject & mounts iframe + Host Overlay
├── HostSelectionOverlay.tsx       # Hover outline, Selected box, 8 Resize Handles, Alt-Guides, Reorder DropLine
├── LayerTreePanel.tsx             # Cây JSX 2 chiều (listJsxTree), search/collapse, Dynamic/Loop badge
├── CanvasBreadcrumb.tsx           # Thanh breadcrumb chân canvas (section > div > button)
├── starter-template.ts            # Built-in React + Tailwind v4 starter screen (để test ngay trên localhost)
└── CanvasV2.module.css            # Styling chuẩn UI craft (tokens, tabular-nums, crisp 1px hairlines)
```

Điểm nối tối giản vào codebase hiện tại:
- `apps/web/src/components/PrototypeWorkspace.tsx`: nhận diện file `.tsx`/`.jsx` bên cạnh `.html`, thêm tab **Layers** trong sidebar trái, thêm nút **New React+Tailwind Screen** (dùng `starter-template.ts`) khi tạo màn hình thử nghiệm.
- `apps/web/src/components/FileViewer.tsx`: khi `detectProjectSourceKind(file.name, source) === 'react-tailwind'`, render `<ReactTailwindPreviewFrame>` + nối `onOidRemap` vào `<VisualEditPanel>`.
- `apps/web/app/canvas-v2-demo/page.tsx` (tùy chọn dev route sạch): route độc lập `/canvas-v2-demo` chạy 100% client-side (không cần daemon/backend auth) để mở `http://localhost:3000/canvas-v2-demo` test toàn bộ Sprint 1 + Sprint 2 ngay lập tức!

---

## 4. Hợp đồng Giao tiếp `postMessage` (`protocol.ts`)

Mọi thông điệp đều gắn prefix `proto-canvas-v2:` và kiểm tra `frameId` để hỗ trợ nhiều artboard song song trên cùng Canvas:

### Iframe Sensor → Host (`SensorToHostMessage`)
```ts
export interface RectBox {
  x: number; y: number; width: number; height: number;
}

export interface HitStackItem {
  oid: string;
  tagName: string;
  dynamicFlags: string[]; // ['map'] | ['partial'] | ['expr']
  rect: RectBox;
  isTextLeaf: boolean;
}

export type SensorToHostMessage =
  | { type: 'proto-canvas-v2:ready'; frameId: string; viewport: { width: number; height: number } }
  | {
      type: 'proto-canvas-v2:hover';
      frameId: string;
      stack: HitStackItem[];
      altKey: boolean;
    }
  | {
      type: 'proto-canvas-v2:select';
      frameId: string;
      stack: HitStackItem[];
      modifiers: { metaKey: boolean; ctrlKey: boolean; shiftKey: boolean; altKey: boolean };
      detail: number; // 1 = single click, 2 = double click
    }
  | {
      type: 'proto-canvas-v2:rects';
      frameId: string;
      selectedRect: RectBox | null;
      hoverRect: RectBox | null;
      parentInfo: {
        oid: string;
        display: string;
        flexDirection: string;
        rect: RectBox;
        siblings: Array<{ oid: string; rect: RectBox }>;
      } | null;
      computedSummary: Record<string, string> | null;
    }
  | {
      type: 'proto-canvas-v2:inline-text-commit';
      frameId: string;
      oid: string;
      value: string;
    }
  | { type: 'proto-canvas-v2:inline-text-cancel'; frameId: string; oid: string };
```

### Host → Iframe Sensor (`HostToSensorMessage`)
```ts
export type HostToSensorMessage =
  | { type: 'proto-canvas-v2:set-mode'; frameId: string; enabled: boolean }
  | { type: 'proto-canvas-v2:highlight'; frameId: string; selectedOid: string | null; hoverOid: string | null }
  | { type: 'proto-canvas-v2:measure'; frameId: string; selectedOid: string | null; hoverOid: string | null }
  | { type: 'proto-canvas-v2:start-inline-text'; frameId: string; oid: string }
  | {
      type: 'proto-canvas-v2:optimistic';
      frameId: string;
      oid: string;
      patch: { styles?: Record<string, string | null>; classes?: string[]; text?: string };
    }
  | { type: 'proto-canvas-v2:clear-optimistic'; frameId: string; oid?: string };
```

---

## 5. Phân rã Task chi tiết (T2.1 → T2.8)

### Task T2.1 — Thin Iframe Sensor & Typed Protocol
- **Files:** `apps/web/src/canvas-v2/protocol.ts`, `apps/web/src/canvas-v2/thin-sensor-script.ts`
- **Chi tiết:**
  - Chặn default click/navigation của `<a>` / `<button>` khi `enabled === true` (chế độ Visual Edit).
  - Trên `pointermove` (throttle 1 lần / `rAF`): gọi `document.elementsFromPoint(e.clientX, e.clientY)`, lọc các node có `[data-oid]`, gom thành `HitStackItem[]` (từ sâu nhất → gốc) gửi `proto-canvas-v2:hover`.
  - Trên `pointerdown` / `click` / `dblclick`: gửi `proto-canvas-v2:select` kèm `stack`, `modifiers`, `detail`.
  - Khi nhận `start-inline-text`: bật `contentEditable="plaintext-only"` (fallback `"true"`) trên đúng node tĩnh, focus + select text; `Enter` (nếu không giữ `Shift`) hoặc `blur` gửi `inline-text-commit`, `Escape` hoàn tác và gửi `inline-text-cancel`.
  - **Không** dùng `MutationObserver` trên `document.body`; chỉ re-measure khi `scroll` (capture), `resize`, hoặc nhận `proto-canvas-v2:measure`.

### Task T2.2 — Smart Nested Selection Resolver (`useCanvasSelection.ts`)
- **File:** `apps/web/src/canvas-v2/useCanvasSelection.ts`
- **Quy tắc chọn chuẩn Figma (giải quyết Painpoint #1):**
  - **`Cmd/Ctrl + Click` (Deep Select):** Luôn chọn `stack[0]` (phần tử lá có `data-oid` sâu nhất dưới con trỏ).
  - **`Shift + Click`:** Chọn phần tử cha gần nhất của `selectedOid` trong `stack`.
  - **Single Click (Contextual):**
    - Nếu `selectedOid` nằm trong `stack` (user đang bấm lại vào bên trong phần tử đang chọn) → giữ nguyên (hoặc không nhảy loạn).
    - Nếu `selectedOid` là anh em / con của 1 phần tử trong `stack` (cùng cha) → chọn anh em đó trực tiếp để chọn nhanh các card/nút ngang hàng.
    - Ngược lại → chọn phần tử khối semantic cao nhất dưới root container (`section`/`header`/`nav`/`article`/`form`/`div` cấp 1).
  - **Double Click (Drill-Down / Inline Text):**
    - Nếu `selectedOid` có con nằm trong `stack` → đi sâu xuống 1 cấp con (`stack[idx - 1]`).
    - Nếu `selectedOid === stack[0].oid` và `isTextLeaf && dynamicInfo.canDirectEditText` → gửi `start-inline-text` bật sửa text ngay trên canvas!
  - **Auto-Remap:** Expose `applyOidRemap(remap: Record<string, string>)` để sau mỗi AST commit, `selectedOid` tự cập nhật sang byte offset mới mà không mất focus hay nháy overlay.

### Task T2.3 — Geometry, `Alt+Hover` Spacing Guides & Tailwind Snap (`geometry.ts`)
- **File:** `apps/web/src/canvas-v2/geometry.ts`
- **Hàm thuần (100% unit-testable không cần DOM):**
  - `toHostRect(domRect, iframeOrigin, zoom): RectBox`
  - `computeSpacingGuides(selected: RectBox, target: RectBox): SpacingGuide[]`:
    - Hỗ trợ cả 2 trường hợp: **Lồng nhau (cha–con)** (đo 4 cạnh padding thực giữa 2 box) và **Tách rời (anh–em)** (đo khoảng cách ngang/dọc ngắn nhất + đường gióng mờ nếu lệch trục).
  - `snapPxToTailwindScale(px: number, shiftPressed: boolean): { px: number; token?: string }`:
    - Khi giữ `Shift`, snap vào bậc Tailwind v4 (`4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128, 160, 192, 256, 320, 384...`).
  - `computeReorderDropTarget(pointer: { x: number; y: number }, parent: ParentLayoutInfo, draggedOid: string): { toIndex: number; dropLine: { x: number; y: number; width: number; height: number } } | null`:
    - Tự nhận biết trục `flex-row` (so sánh `pointer.x` với tâm ngang sibling), `flex-col` (so sánh `pointer.y` với tâm dọc sibling), hoặc `grid` (tìm ô gần nhất theo khoảng cách Euclid).

### Task T2.4 — Host Selection Overlay, 8-Handle Resize & Flex/Grid Drag Reorder
- **File:** `apps/web/src/canvas-v2/HostSelectionOverlay.tsx`
- **Các lớp vẽ (đều nằm ngoài iframe, `pointer-events: none` ngoại trừ các handle tương tác):**
  1. **Hover Outline:** viền mảnh `1px` xanh dương + pill tag tên nhỏ (`<button>`).
  2. **Selected Box:** viền `1.5px` + top tag pill (`<Button> · 120 × 40`, font `tabular-nums`) + badge màu cam **`Loop (.map)`** / **`Dynamic`** khi `dynamicFlags.length > 0`.
  3. **`Alt/Option + Hover` Guides:** đường đo đỏ `#ef4444` + nhãn px nền đỏ sắc nét.
  4. **8 Resize Handles (4 góc + 4 cạnh):**
     - `pointerdown` → `setPointerCapture` → `pointermove` gửi `proto-canvas-v2:optimistic` (`width`/`height`) ở 60fps + hiện pill `W × H` (kèm token Tailwind nếu giữ `Shift`).
     - `pointerup` → commit 1 lần qua `applyAstPatches` (`set-tailwind-styles`) → nhận `oidRemap` → giữ nguyên vùng chọn.
     - `Escape` → gửi `clear-optimistic` hủy kéo mượt.
  5. **Drag Reorder (kéo từ thanh drag handle trên tag pill hoặc giữ drag > 6px trong lòng element khi cha là Flex/Grid):**
     - Vẽ **`DropLine`** xanh `2px` kèm 2 chấm tròn 2 đầu tại vị trí chèn `toIndex`.
     - `pointerup` → commit 1 lần qua `applyAstPatches` (`reorder-jsx-child`) → cập nhật thứ tự JSX thật trong `.tsx`.

### Task T2.5 — Bidirectional Layer Tree & Canvas Breadcrumb
- **Files:** `apps/web/src/canvas-v2/LayerTreePanel.tsx`, `apps/web/src/canvas-v2/CanvasBreadcrumb.tsx`
- **Chi tiết:**
  - `LayerTreePanel`: đọc cây từ `listJsxTree(source, filePath)` (của Sprint 1); tự expand nhánh chứa `selectedOid`; hỗ trợ tìm kiếm nhanh, hover highlight sang canvas (`hoverOid`), click chọn đồng bộ (`selectedOid`), và hiển thị icon badge cho node `map`/`partial`/`expr`.
  - `CanvasBreadcrumb`: thanh cố định ở chân canvas hiển thị chuỗi cha → con (`section › div › ul › li › button`), hover hiện khung trên canvas, click chọn ngay bất kỳ cấp cha nào (cứu cánh tức thì cho layout lồng sâu).

### Task T2.6 — Browser `esbuild-wasm` Preview Host (`ReactTailwindPreviewFrame.tsx`)
- **Files:** `apps/web/src/canvas-v2/esbuild-browser.ts`, `apps/web/src/canvas-v2/ReactTailwindPreviewFrame.tsx`
- **Chi tiết:**
  - Khởi tạo singleton `esbuild-wasm` một lần duy nhất trong session trình duyệt (`wasmURL` trỏ về `https://unpkg.com/esbuild-wasm@0.25.12/esbuild.wasm` hoặc local `/esbuild.wasm` trong `public/`).
  - Gọi `bundlePreviewProject({ entryFile, files, globalCss, esbuild })` từ `@open-design/tailwind-ast-engine` (Sprint 1), gắn thêm `thin-sensor-script.ts` vào HTML `srcDoc`.
  - Tự động re-bundle debounce nhẹ (~60ms) khi `source` thay đổi sau commit, đồng thời giữ nguyên `scrollTop` của iframe và re-measure ngay sau `proto-canvas-v2:ready` để không bị giật màn hình.

### Task T2.7 — Host Wiring & Live Localhost Playground (`/canvas-v2-demo`)
- **Files:**
  - `apps/web/src/components/PrototypeWorkspace.tsx` (mở rộng hỗ trợ `.tsx`/`.jsx` + tab Layers trong sidebar)
  - `apps/web/src/components/FileViewer.tsx` (mount `<ReactTailwindPreviewFrame>` khi `detectProjectSourceKind === 'react-tailwind'` + truyền `onOidRemap` vào `<VisualEditPanel>`)
  - `apps/web/src/canvas-v2/starter-template.ts` & `apps/web/app/canvas-v2-demo/page.tsx` (route độc lập chạy thẳng trên `http://localhost:3000/canvas-v2-demo` gồm: Layer Tree trái + Canvas Preview giữa với Host Overlay + Right VisualEditPanel phải + tab xem Live TSX Code diff để kiểm chứng trực tiếp từng thao tác click/resize/reorder/sửa text/sửa Tailwind class!).

### Task T2.8 — Vitest Test Suite & Local Verification
- **Tests cần viết trong `apps/web/tests/canvas-v2/`:**
  1. `geometry.test.ts` (≥ 12 cases): `toHostRect` ở zoom `0.5 / 1 / 1.5`, `computeSpacingGuides` (cha–con & anh–em & lệch trục), `snapPxToTailwindScale`, `computeReorderDropTarget` (Flex row, Flex col, Grid 2×2).
  2. `selection-resolver.test.ts` (≥ 10 cases): Contextual single-click, `Cmd+Click` deep select, `Shift+Click` parent select, Double-click drill-down, Double-click text leaf trigger, `applyOidRemap` giữ selection sau commit.
  3. `overlay-and-tree.test.tsx` (≥ 8 cases): Render `HostSelectionOverlay` (hover, selected, Alt spacing guides, Dynamic badge, Resize gesture `preview` → `commit`), `LayerTreePanel` + `CanvasBreadcrumb` đồng bộ 2 chiều.
- **Verification Gate:**
  - `pnpm --filter @open-design/web typecheck` PASS (0 errors).
  - `pnpm --filter @open-design/web test tests/canvas-v2/ tests/edit-mode/` PASS 100%.
  - Bật `pnpm --filter @open-design/web dev` tại `/Users/tuanvuong/proto.dsgn`, mở `http://localhost:3000/canvas-v2-demo` kiểm chứng trực tiếp toàn bộ tương tác Canvas + live TSX code output.

---

## 6. Tiêu chí Nghiệm thu Sprint 2 (Exit Gate)

| # | Tiêu chí | Cách kiểm chứng |
| :-: | :--- | :--- |
| 1 | Mở được `http://localhost:3000/canvas-v2-demo` (và file `.tsx` trong workspace) thấy UI React+Tailwind v4 render thật | Chạy local dev server, không lỗi console |
| 2 | `Cmd+Click` chọn thẳng layer sâu nhất; Double-click đi sâu 1 cấp hoặc bật Inline Text Edit; `Shift+Click` chọn cha | Unit test + thao tác thật trên `/canvas-v2-demo` |
| 3 | Giữ `Alt/Option` và hover hiện thước đo px đỏ chuẩn Figma (cả cha–con lẫn anh–em) | Unit test `geometry.test.ts` + visual check |
| 4 | Kéo 8 Resize Handle chạy mượt 60fps (Optimistic), nhả chuột ghi sạch `w-*`/`h-*` vào `.tsx`, không sinh `style=""`, không mất selection (`oidRemap`) | Unit test + xem tab Live TSX |
| 5 | Kéo Reorder con trong Flex/Grid hiện `DropLine` và đổi đúng thứ tự phần tử JSX trong `.tsx` | Unit test + xem tab Live TSX |
| 6 | Layer Tree + Breadcrumb đồng bộ 2 chiều với Canvas; node `.map()` / `cn()` hiện badge rõ ràng | Component test + visual check |
| 7 | Không phá bất kỳ test `legacy-html` / `bridge.test.ts` nào hiện có (89/89 vẫn xanh) | `vitest run tests/edit-mode/` |
