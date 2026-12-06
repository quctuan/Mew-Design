# Sprint 1 Detailed Spec — React + Tailwind AST Sync Engine (`proto.dsgn`)

> **Tài liệu liên quan:** [PRD-v1.md](PRD-v1.md) · [TECH-ARCH-v1.md](TECH-ARCH-v1.md)  
> **Phạm vi Sprint 1:** Xây dựng `packages/tailwind-ast-engine` + Preview Bundler React/Tailwind v4 + cơ chế `data-oid` không làm bẩn file nguồn + tích hợp vào `apps/web`.  
> **Nguồn tham khảo / Fork hợp lệ (Apache-2.0):** `https://github.com/onlook-dev/onlook` (cả tag `v1-final` và `v2.0.2` đều thuộc giấy phép **Apache-2.0**, hoàn toàn tương thích với giấy phép Apache-2.0 của `proto.dsgn`).

---

## 1. Bản đồ Fork / Tái sử dụng từ `onlook-dev/onlook` (Tiết kiệm ~60–70% công sức)

Qua kiểm tra thực tế cả 2 nhánh của Onlook (`v1-final` chuyên AST/Tailwind writer và `main`/`v2.0.2` chuyên Canvas/Overlay/Spacing), đây là danh sách chính xác những phần **nên fork trực tiếp**, phần **cần nâng cấp**, và phần **tuyệt đối không mang về**:

| Module / Nhu cầu của `proto.dsgn` | Đường dẫn chính xác trong `onlook-dev/onlook` | Chiến lược | Nâng cấp bắt buộc khi đưa vào `proto.dsgn` |
| :--- | :--- | :--- | :--- |
| **AST JSX Code Mutators** (`style`, `text`, `move`, `insert`, `remove`, `image`) | Tag **`v1-final`**: `packages/parser/src/code-edit/{style,text,move,insert,remove,helpers,transform}.ts` & `parse.ts` | **Fork trực tiếp (~85%)** | 1. **Bỏ ghi `data-oid` xuống file nguồn** (Onlook v1 ghi chết `data-oid` vào đĩa gây bẩn git diff; `proto.dsgn` chỉ inject ở preview transform).<br>2. **Đổi từ `@babel/generator` sang `magic-string`** để giữ nguyên 100% format/comments của file `.tsx`. |
| **Template Node & Source Mapping** | Tag **`v1-final`**: `packages/parser/src/template-node/{map,helpers}.ts`<br>Tag **`v2.0.2`**: `apps/studio/src/main/code/mapper/{pipeline,sources,stack}.ts` | **Fork & gộp (~75%)** | Dùng AST byte-offset `file:start:end` cho file trong project; giữ `sources.ts` làm fallback qua Source Map cho component bên ngoài. |
| **Spacing Bands, Mutation Guard, Reorder & Resize** *(dùng ở Sprint 2)* | Tag **`v2.0.2`**: `apps/studio/src/preload/{spacing,guest-mutations,guest-evidence}.ts`<br>`apps/studio/src/renderer/src/canvas/{NodeMeasure,NodeResizeHandles,useAltHeld}.tsx`<br>`apps/studio/src/renderer/src/reorder/{DropLine,useRowDrag}.ts` | **Đánh dấu Fork sẵn cho Sprint 2 (~80%)** | Toàn bộ là pure functions có sẵn unit test; chỉ đổi transport từ Electron `ipcRenderer` → `window.postMessage` để chạy chuẩn trên Web. |
| **Electron shell, DB, Stripe, Auth, Claude host** | `apps/studio/src/main/{window,cloud,claude}`, `packages/{db,stripe}` | **KHÔNG fork (0%)** | `proto.dsgn` là Web-first (`apps/web` Next.js 16 + `apps/daemon/src/agent-protocol` đã sẵn có). |

> **Tuân thủ Apache-2.0:** Khi copy/adapt bất kỳ file nào từ `onlook-dev/onlook`, bắt buộc thêm mục ghi nhận bản quyền `Onlook (Apache-2.0)` vào file `NOTICE` ở root `proto.dsgn` và giữ header nguồn gốc ở đầu module đã port.

---

## 2. Kiến trúc Package mới: `packages/tailwind-ast-engine`

```text
packages/tailwind-ast-engine/
├── package.json                     # @proto-dsgn/tailwind-ast-engine (ESM, isomorphic: browser + Node)
├── tsconfig.json
├── src/
│   ├── index.ts                     # Public barrel exports
│   ├── types.ts                     # Oid, DynamicNodeInfo, AstPatchCommand, AstPatchResult, StyleTokenMap
│   ├── parse.ts                     # @babel/parser (TypeScript + JSX, sourceType: 'module')
│   ├── instrument.ts                # Transient data-oid + data-od-dynamic injector (dùng riêng cho preview)
│   ├── inspect.ts                   # Đọc node theo oid → tagName, className AST kind, text, dynamicInfo
│   ├── tailwind/
│   │   ├── scale-v4.ts              # Bảng ánh xạ Tailwind v4 scale (spacing, font, radius, color, layout)
│   │   ├── css-to-tw.ts             # Chuyển Partial<VisualStylePatch> → danh sách Tailwind classes
│   │   ├── tw-to-css.ts             # Parse className tokens → cấu trúc cho Right Inspector đọc
│   │   └── merge.ts                 # Wrapper tailwind-merge + hỗ trợ cn() / clsx() / template literal
│   ├── patchers/
│   │   ├── style.ts                 # Patch className trên JSXOpeningElement (adapted from onlook v1)
│   │   ├── text.ts                  # Patch JSXText an toàn (chặn mixed inline trừ sole meaningful text)
│   │   ├── attrs.ts                 # Patch props tĩnh (href, src, alt, placeholder)
│   │   ├── reorder.ts               # Hoán đổi vị trí JSXElement con trong Flex/Grid (adapted from onlook move.ts)
│   │   └── remove.ts                # Xóa JSXElement sạch kể cả whitespace thừa
│   ├── apply.ts                     # Entrypoint applyAstPatches(source, commands[]) bằng magic-string
│   └── bundler/
│       ├── preview-bundler.ts       # esbuild-wasm virtual FS bundler + gọi instrument() trước khi bundle
│       └── tailwind-runtime.ts      # Tích hợp Tailwind v4 runtime cho preview iframe
└── tests/
    ├── fixtures/                    # StaticCard.tsx, DynamicMapList.tsx, CnButton.tsx, FlexGrid.tsx
    ├── instrument.test.ts
    ├── css-to-tw.test.ts
    ├── patchers.test.ts
    └── roundtrip.test.ts
```

### Dependencies chính của package (nhẹ, chạy được 100% trên trình duyệt & Node)
- `@babel/parser`, `@babel/traverse`, `@babel/types` — parse TSX chuẩn xác (giống Onlook v1).
- `magic-string` — cắt/vá đúng byte range `[start, end]`, giữ nguyên 100% indentation, comments và dấu nháy của người dùng.
- `tailwind-merge` — gộp & khử xung đột utility class Tailwind v4.
- `esbuild-wasm` — biên dịch React/TSX virtual FS ngay trên trình duyệt (đáp ứng cả Phase 1 Local và Phase 2 Multi-user Web).

---

## 3. Hợp đồng Dữ liệu (Core Contracts)

```ts
// packages/tailwind-ast-engine/src/types.ts

/** Format: "<relativePath>:<jsxOpenStart>:<jsxOpenEnd>" */
export type ElementOid = string;

export type ClassAttrKind =
  | 'missing'           // chưa có thuộc tính className
  | 'string-literal'    // className="flex gap-4"
  | 'cn-call'           // className={cn("flex gap-4", active && "bg-blue-500")}
  | 'template-literal'  // className={`flex ${extra}`}
  | 'dynamic-expr';     // className={props.className} -> không tự sửa, đề xuất AI

export interface DynamicNodeInfo {
  inMapLoop: boolean;          // nằm bên trong .map() / .flatMap()
  classAttrKind: ClassAttrKind;
  canDirectEditStyle: boolean; // true nếu missing | string-literal | cn-call (sửa arg0)
  canDirectEditText: boolean;  // true nếu chỉ có 1 JSXText tĩnh
  reason?: string;             // hiển thị trên badge "Dynamic" của Right Inspector
}

export type AstPatchCommand =
  | { kind: 'set-tailwind-styles'; oid: ElementOid; styles: Record<string, string | null> }
  | { kind: 'set-raw-classes'; oid: ElementOid; add: string[]; remove: string[] }
  | { kind: 'set-jsx-text'; oid: ElementOid; value: string }
  | { kind: 'set-jsx-attrs'; oid: ElementOid; attrs: Record<string, string | null> }
  | { kind: 'reorder-jsx-child'; parentOid: ElementOid; childOid: ElementOid; toIndex: number }
  | { kind: 'remove-jsx-node'; oid: ElementOid };

export interface AstPatchResult {
  ok: boolean;
  source: string;
  /** Ánh xạ oid cũ → oid mới sau khi dịch byte offset, giúp giữ nguyên selection không nháy */
  oidRemap: Record<ElementOid, ElementOid>;
  appliedClasses?: string[];
  error?: string;
}
```

> **Điểm sáng thiết kế (`oidRemap`):** Khi patch làm thay đổi độ dài chuỗi `className`, byte offset của các node phía sau trong cùng file sẽ dịch chuyển. `magic-string` cho phép tính chính xác offset mới ngay lập tức và trả về `oidRemap`, giúp Canvas **giữ nguyên selection đang chọn sau mỗi lần commit** mà không bị mất focus hay nhấp nháy!

---

## 4. Danh sách Task Chi tiết — Sprint 1 (7 Tasks tuần tự)

### Task T1.1 — Khởi tạo Workspace Package & Fork nền từ Onlook `v1-final`
- **Hành động:**
  1. Tạo `packages/tailwind-ast-engine` trong pnpm workspace của `proto.dsgn`.
  2. Khai báo dependencies (`@babel/parser`, `@babel/traverse`, `@babel/types`, `magic-string`, `tailwind-merge`, `esbuild-wasm`).
  3. Port có chọn lọc logic cốt lõi từ `onlook-dev/onlook@v1-final` (`packages/parser/src/parse.ts`, `code-edit/style.ts`, `code-edit/text.ts`, `code-edit/move.ts`) và thêm ghi nhận Apache-2.0 vào file `NOTICE`.
- **Tiêu chí đạt:** `corepack pnpm --filter @proto-dsgn/tailwind-ast-engine typecheck` pass 0 lỗi.

### Task T1.2 — Bộ Instrument `data-oid` & Nhận diện `DynamicNodeInfo`
- **File:** `src/instrument.ts`, `src/inspect.ts`
- **Hành động:**
  1. Duyệt JSX AST bằng `@babel/traverse`; bỏ qua `React.Fragment` (`<>...</>`).
  2. Chèn `data-oid="${filePath}:${node.start}:${node.end}"` vào mọi `JSXOpeningElement` trong bản build preview (dùng `magic-string`, **không sửa file gốc**).
  3. Phát hiện tự động `inMapLoop` (tổ tiên có `CallExpression` gọi `.map`/`.flatMap`) và phân loại `ClassAttrKind` (`missing`, `string-literal`, `cn-call`, `template-literal`, `dynamic-expr`) → gắn `data-od-dynamic` lên DOM preview.
- **Tiêu chí đạt:** Instrument 1 file 500 dòng < 15ms; file gốc trên đĩa không bị thay đổi 1 byte nào; nhận diện đúng 100% fixture `.map()` và `cn(...)`.

### Task T1.3 — Bộ Ánh xạ 2 chiều CSS ↔ Tailwind v4 + `tailwind-merge`
- **File:** `src/tailwind/{scale-v4,css-to-tw,tw-to-css,merge}.ts`
- **Hành động:**
  1. Xây dựng bảng scale chuẩn Tailwind v4 cho đủ 7 nhóm Properties v1:
     - **Layout:** `display`, `flexDirection`, `flexWrap`, `justifyContent`, `alignItems`, `gap`, `rowGap`, `columnGap`, `gridTemplateColumns`
     - **Spacing:** `padding*` (`p-*`, `px-*`, `py-*`, `pt-*`...), `margin*` (`m-*`, `mx-*`...)
     - **Size:** `width`/`height` (`w-fit`, `w-full`, `flex-1`, `w-[...]`), `minWidth`, `maxWidth`, `overflow`
     - **Typography:** `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`, `textAlign`, `fontStyle`, `textDecorationLine`, `color`
     - **Fill:** `backgroundColor`, `opacity`
     - **Border/Radius/Shadow:** `borderWidth*`, `borderStyle`, `borderColor`, `borderRadius*`, `boxShadow`
  2. Quy tắc chuẩn hóa: ưu tiên token có sẵn (`16px` → `p-4`, `8px` → `rounded-lg`), fallback arbitrary value sạch (`13px` → `p-[13px]`, `#1b2430` → `bg-[#1b2430]`).
  3. Tích hợp `tailwind-merge` để khử xung đột (ví dụ ghi `px-6` khi đang có `p-4` → giữ `p-4 px-6` hoặc đổi `px-4` → `px-6` không trùng).
- **Tiêu chí đạt:** 100% thuộc tính trong 7 nhóm Properties v1 ánh xạ 2 chiều sạch, không sinh trùng class, không ghi inline `style=""`.

### Task T1.4 — Surgical AST Patcher (`magic-string`) + `oidRemap`
- **File:** `src/patchers/{style,text,attrs,reorder,remove}.ts`, `src/apply.ts`
- **Hành động:**
  1. `style.ts`:
     - `missing` → chèn ` className="..."` ngay sau tên thẻ mở.
     - `string-literal` → thay đúng nội dung bên trong dấu ngoặc kép.
     - `cn-call` (`cn("...", ...)`, `clsx("...", ...)`) → chỉ thay tham số string literal đầu tiên, giữ nguyên toàn bộ nhánh điều kiện phía sau.
     - `dynamic-expr` → trả `{ ok: false, error: 'DYNAMIC_CLASS_USE_AI' }` để UI gợi ý mở Prompt/Annotation.
  2. `text.ts`: thay đúng byte range của `JSXText` tĩnh; chặn an toàn khi chứa expression `{user.name}` hoặc mixed inline children.
  3. `reorder.ts`: hoán đổi 2 `JSXElement` con hợp lệ bên trong cùng container cha (`parentOid`), giữ nguyên comments đi kèm nếu có.
  4. Tính `oidRemap` sau khi `magicString.toString()` hoàn tất.
- **Tiêu chí đạt:** Sau khi patch, `git diff` chỉ thay đổi đúng 1 dòng/thuộc tính, 0 thay đổi format ở phần còn lại của file `.tsx`.

### Task T1.5 — Client-side React + Tailwind v4 Preview Bundler
- **File:** `src/bundler/{preview-bundler,tailwind-runtime}.ts`
- **Hành động:**
  1. Thiết lập `esbuild-wasm` với Virtual FS plugin đọc trực tiếp map `Record<filePath, content>` của project.
  2. Hook `onLoad` cho `.tsx`/`.jsx` gọi `instrument(code, filePath)` trước khi `esbuild` biên dịch sang ESM.
  3. Nhúng Tailwind v4 browser runtime (hoặc JIT stylesheet generator) trong iframe preview để mọi arbitrary value (`p-[13px]`, `bg-[#1b2430]`) hiển thị tức thì không cần chạy lại CLI Tailwind.
  4. Expose hàm `window.__protoPreview.applyOptimistic(oid, classesOrStyles)` trong iframe để Sprint 2 & 3 đạt 60fps khi kéo scrub/resize.
- **Tiêu chí đạt:** Cold bundle 1 project 10 file `.tsx` < 400ms; incremental rebuild sau commit < 120ms; không có lỗi CORS/sandbox trên `apps/web`.

### Task T1.6 — Tích hợp Adapter vào `apps/web` (Dual-mode không phá project HTML cũ)
- **File đích trong `proto.dsgn`:**
  - `apps/web/src/edit-mode/visual-edit.ts`
  - `apps/web/src/edit-mode/source-patches.ts`
  - `apps/web/src/components/VisualEditPanel.tsx`
- **Hành động:**
  1. Thêm router kiểm tra định dạng project (`projectKind: 'react-tailwind' | 'legacy-html'`).
  2. Với project mới (`react-tailwind`), định tuyến `buildVisualEditSource` sang `applyAstPatches` từ `@proto-dsgn/tailwind-ast-engine`; xóa bỏ đường chạy `od-manual-edit-runtime-overrides` `<script>` trên nhánh React.
  3. Chuyển cơ chế lưu ở `VisualEditPanel` sang **Auto-commit khi nhả chuột/blur** + cập nhật `oidRemap` vào selection state thay vì khóa cứng panel khi `source !== base`.
- **Tiêu chí đạt:** Demo project React+Tailwind mới chạy mượt Visual Edit end-to-end; các project HTML demo cũ (như Atlas Field Guide) vẫn chạy bình thường không hồi quy.

### Task T1.7 — Bộ Test Tự động & Golden Fixtures (Vitest)
- **File:** `packages/tailwind-ast-engine/tests/*.test.ts`
- **Bộ test tối thiểu (25+ cases):**
  - Instrument `data-oid` giữ file gốc nguyên vẹn, bắt đúng `.map()` và `cn()`.
  - Ánh xạ 7 nhóm Properties sang Tailwind v4 + arbitrary values + `tailwind-merge` conflict resolution.
  - Patch `className` trên 4 case: chưa có `className`, string literal, `cn("...", cond && "...")`, dynamic expr (từ chối sạch).
  - Patch `JSXText` (tĩnh OK, `{expr}` chặn sạch).
  - Reorder 2 card trong Flex/Grid container + kiểm tra format/comment preservation.
  - Kiểm tra `oidRemap` khớp chính xác vị trí node sau chuỗi 5 patch liên tiếp.

---

## 5. Thứ tự Thực thi & Rủi ro cần kiểm soát

```mermaid
flowchart LR
    T1["T1.1 Setup & Fork Onlook v1"] --> T2["T1.2 data-oid Instrumentor"]
    T1 --> T3["T1.3 CSS ↔ Tailwind v4 Mapper"]
    T2 --> T4["T1.4 magic-string AST Patcher"]
    T3 --> T4
    T2 --> T5["T1.5 esbuild-wasm Preview Bundler"]
    T4 --> T6["T1.6 Wire vào apps/web"]
    T5 --> T6
    T4 --> T7["T1.7 Vitest Golden Suite"]
    T6 --> T7
```

### 3 Rủi ro kỹ thuật lớn nhất & Cách chặn ngay trong Sprint 1
1. **`esbuild-wasm` import thư viện bên ngoài (`lucide-react`, `clsx`, `framer-motion`...):**
   - *Giải pháp:* Dùng ESM import map (`esm.sh` hoặc bundle pre-built vendor chunk cho các thư viện chuẩn: `react`, `react-dom`, `lucide-react`, `clsx`, `tailwind-merge`, `motion`) để preview khởi động tức thì mà không cần `npm install` trên từng project web.
2. **Đụng độ giữa Tailwind v4 CSS `@theme` custom tokens và bảng scale mặc định:**
   - *Giải pháp:* Cho phép `scale-v4.ts` nạp thêm token map động đọc từ `globals.css` (`@theme { --color-brand: ... }`) của project; nếu màu khớp token project thì ưu tiên ghi `bg-brand` thay vì `bg-[#...]`.
3. **Lệch `data-oid` sau khi AI Agent sửa file bên ngoài:**
   - *Giải pháp:* Khi file watcher báo file đổi từ AI Agent, chạy lại `preview-bundler` và tái khớp selection theo bộ 3 `(filePath, componentName, structuralAstPath)` thay vì chỉ dựa vào byte offset cũ.

---

## 6. Tiêu chí Hoàn thành Sprint 1 (Exit Gate)
- [ ] `packages/tailwind-ast-engine` pass 100% `typecheck` và ≥ 25 Vitest tests.
- [ ] Mở 1 prototype React+Tailwind trên `apps/web`, click chọn 1 element → trả về đúng `filePath:start:end` và `DynamicNodeInfo`.
- [ ] Sửa bất kỳ thuộc tính nào trong 7 nhóm Properties → preview phản hồi tức thì, file `.tsx` được ghi class Tailwind sạch bằng `magic-string`, 0 inline `style=""`, 0 `data-oid` bị lọt vào file nguồn, giữ nguyên selection sau commit.
- [ ] `NOTICE` đã ghi nhận đầy đủ bản quyền Apache-2.0 cho các phần port từ `onlook-dev/onlook`.
