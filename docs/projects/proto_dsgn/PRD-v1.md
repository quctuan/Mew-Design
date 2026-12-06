# PRD v1 — `proto.dsgn` (Visual Edit, React+Tailwind Engine & UI Annotation)

> **Trạng thái:** Approved Scope & Glossary v1  
> **Sản phẩm:** `proto.dsgn` (`https://github.com/quctuan/proto.dsgn`)  
> **Định hướng:** Prompt-to-UI & Visual Editing Workbench tương tự **Magic Patterns**, tích hợp mô hình **UI Annotation** từ **Agentation** (`agentation.com`).

---

## 1. Mục tiêu sản phẩm (North Star)

Nâng cấp `proto.dsgn` từ trình chỉnh sửa HTML/CSS cơ bản thành một **React + Tailwind Visual Workbench** mượt mà:

1. **Chuyển đổi Source Engine sang React + Tailwind CSS** (tham chiếu chuẩn `tailwindcss`), cho phép Visual Edit và Code cùng thao tác sạch trên 1 mã nguồn JSX/TSX duy nhất.
2. **Xử lý triệt để 2 điểm nghẽn lớn nhất của Canvas:**
   - Khó chọn đúng layer lồng nhau sâu bên trong iframe.
   - Sửa style bị trễ hoặc không ghi chính xác ngược vào mã nguồn.
3. **Hoàn thiện Right Inspector Panel (v1)** đầy đủ thuộc tính chuẩn Figma + kéo-thả trực tiếp (resize / reorder / inline text edit) + Prompt-to-Edit cục bộ.
4. **Thay thế hoàn toàn tính năng "Comment" bằng "UI Annotation"** (chuẩn Agentation): chuyển ghi chú trực quan trên giao diện thành ngữ cảnh có cấu trúc để đẩy thẳng vào AI Coding Agent.
5. **Kiến trúc 2 Phase rõ ràng:** Phase 1 vận hành bằng **Local CLI Agent** (Codex / Claude Code / Antigravity), thiết kế sẵn lớp trừu tượng để Phase 2 **deploy Web đa người dùng** giống Magic Patterns mà không viết lại Frontend.

---

## 2. Glossary — Từ điển Thuật ngữ & Thành phần Hệ thống

### A. Codebase & Sync Engine (React + Tailwind)
| Thuật ngữ | Định nghĩa trong `proto.dsgn` | Vai trò / Vấn đề giải quyết |
| :--- | :--- | :--- |
| **Prototype Source** | Mã nguồn giao diện chuẩn **React (TSX/JSX) + Tailwind CSS** (thay thế HTML/CSS thuần). | Đồng bộ với hệ sinh thái Magic Patterns và các thư viện component hiện đại. |
| **Source Instrumenting (`data-oid`)** | Gắn ID ánh xạ 1–1 từ mỗi JSX element (`file:line:col`) vào DOM ở bước preview transform (không làm bẩn file nguồn). | Chấm dứt chọn nhầm element và xác định chính xác vị trí ghi ngược vào mã nguồn. |
| **Tailwind AST Patcher** | Bộ đọc/ghi trực tiếp JSX AST + gộp class Tailwind thông minh (kiểu `tailwind-merge`), sinh class chuẩn (`p-4`, `rounded-lg`, `flex-col`) hoặc arbitrary value (`p-[13px]`) khi cần. | Đảm bảo sửa Visual luôn ra code Tailwind sạch, không sinh rác inline `style=""`. |
| **Optimistic Patch + Atomic Commit** | Áp thay đổi tức thì lên DOM (60fps) khi kéo/scrub → ghi 1 lần duy nhất vào AST khi nhả chuột thành 1 transaction Undo/Redo nguyên tử. | Khắc phục triệt để độ trễ và lỗi lệch giữa Preview và Code. |

### B. Canvas & Layer Selection
| Thuật ngữ | Định nghĩa trong `proto.dsgn` | Vai trò / Vấn đề giải quyết |
| :--- | :--- | :--- |
| **Host Selection Overlay** | Lớp overlay đặt **ngoài iframe** (ở tầng host) để vẽ khung hover, bounding box, thước đo khoảng cách (giữ `Alt`), tay cầm resize và pin annotation. | Tách biệt hoàn toàn khỏi DOM/CSS của prototype, giữ tương tác mượt ở mọi mức zoom. |
| **Smart Nested Selection** | Cơ chế chọn layer đa cấp: click chọn nhóm hợp lý, **double-click** đi sâu vào con, **`Cmd/Ctrl + Click`** xuyên thẳng tới phần tử lá sâu nhất, kèm **Breadcrumb + Layer Tree** đồng bộ 2 chiều. | Giải quyết triệt để lỗi khó chọn đúng layer lồng nhau trong iframe. |
| **Direct Manipulation** | Thao tác trực tiếp trên canvas: **Resize** (`w-*`/`h-*`), **Reorder** (kéo-thả đổi thứ tự con trong Flex/Grid cập nhật thứ tự JSX AST), **Inline Text Edit** (double-click sửa text). | Trải nghiệm chỉnh sửa trực tiếp mượt như Figma. |

### C. Right Panel — Visual Edit & Inspector (Phạm vi v1)
| Thuật ngữ | Định nghĩa trong `proto.dsgn` | Yêu cầu v1 |
| :--- | :--- | :--- |
| **Right Inspector Panel** | Cột bên phải duy nhất chứa toàn bộ công cụ Visual Edit (giống Magic Patterns), tự thích ứng theo element đang chọn. | Gồm 2 khối chính: **Design Properties** và **AI Edit / Prompt**. |
| **Properties Kit (v1)** | Đầy đủ 7 nhóm thuộc tính: **Layout** (Flex/Grid, direction, gap, align, justify), **Spacing** (padding/margin), **Size** (W/H, hug/fill/fixed), **Typography** (font, size, weight, line-height, align), **Fill/Color**, **Border/Radius**, **Inline Text Content**. | Đọc từ Tailwind classes + computed styles; input số hỗ trợ scrub (kéo ngang). |
| **Element-Scoped Prompt** | Khung prompt ở panel phải, tự đính kèm ngữ cảnh của element đang chọn (`data-oid`, JSX snippet, Tailwind classes) để AI sửa cục bộ. | Chuyển đổi liền mạch giữa chỉnh tay bằng Properties và chỉnh nhanh bằng Prompt. |

### D. UI Annotation (Thay thế hoàn toàn "Comment" — chuẩn Agentation)
| Thuật ngữ | Định nghĩa trong `proto.dsgn` | Chi tiết triển khai |
| :--- | :--- | :--- |
| **UI Annotation** | Đơn vị phản hồi gắn trực tiếp lên UI (**bỏ hẳn định nghĩa "Comment"**). Mỗi Annotation là 1 nhiệm vụ có ngữ cảnh kỹ thuật đầy đủ cho AI Coding Agent. | Biến phản hồi trực quan thành input chuẩn hóa cho AI thực thi. |
| **Capture Modes** | 4 chế độ bắt điểm: **Element Click**, **Area Drag** (khoanh vùng khoảng trống/layout), **Text Highlight** (bôi đen đoạn copy), **Animation Freeze** (tạm dừng CSS/transition để ghim đúng trạng thái động). | Bao phủ đủ mọi loại lỗi UI/copy/spacing/transition. |
| **Structured Context Payload** | Dữ liệu máy tự trích xuất: `note`, `file:line` (`data-oid`), `componentName`, `cssSelector`, `tailwindClasses`, `computedStyles`, `boundingBox`, `viewport`, `status` (`open` / `in_progress` / `resolved`). | Giúp AI Agent tìm đúng file/dòng và sửa chuẩn trong 1 lượt. |
| **Agent Handoff Output** | Nút **Send to AI Chat** (đẩy thẳng vào hộp chat AI) và **Copy Structured Markdown** (dán sang bất kỳ CLI/IDE nào), hỗ trợ gom nhiều Annotation thành 1 batch prompt. | Luồng chuẩn: *Click element → ghi note → đẩy vào AI box chat*. |

### E. AI Execution & Deployment Architecture
| Thuật ngữ | Định nghĩa trong `proto.dsgn` | Vai trò |
| :--- | :--- | :--- |
| **Agent Execution Adapter** | Lớp interface thống nhất (`runTask(prompt, structuredContext, workspace)`) tách biệt hoàn toàn Frontend khỏi backend AI. | Tránh viết lại UI khi chuyển từ Local sang Cloud Web. |
| **Local CLI Driver (Phase 1)** | Chạy qua daemon cục bộ gọi **Codex / Claude Code / Antigravity CLI**. | Tối ưu cho giai đoạn phát triển & dùng nội bộ không tốn API riêng. |
| **Web Multi-User Runtime (Phase 2)** | Kiến trúc triển khai Web công khai (sandbox container cho từng user/project + Cloud LLM API hoặc Local Companion Bridge). | Đạt mục tiêu cuối: deploy web cho nhiều người dùng giống Magic Patterns. |

---

## 3. Ràng buộc & Quy ước Kiến trúc (Non-Negotiables)

1. **Tách Phase rõ cho AI Backend:** Frontend không gọi trực tiếp tiến trình CLI; mọi lệnh AI (Element-Scoped Prompt & UI Annotation Batch) đều đi qua `AgentExecutionAdapter`.
2. **Xử lý an toàn các Node động trong React (`.map()` & Conditional Classes):**
   - Node tĩnh có `data-oid` duy nhất → cho phép Visual Edit đầy đủ (Properties, Resize, Reorder, Text).
   - Node sinh từ vòng lặp `.map()` hoặc class ghép động (`clsx`/`cn`/ternary) → hiển thị badge **`Dynamic`** trên Right Inspector (cảnh báo thay đổi áp dụng cho template hoặc đề xuất 1-click chuyển sang **UI Annotation / Prompt-to-Edit**).
3. **Không làm bẩn mã nguồn:** Thuộc tính `data-oid` chỉ tồn tại trong bộ preview bundler/iframe runtime, không ghi vào file `.tsx` của người dùng.
4. **Trạng thái nguồn duy nhất:** Mọi thao tác từ Properties Panel, Direct Manipulation hay AI Agent đều cập nhật cùng 1 bộ file React + Tailwind và hỗ trợ Undo/Redo thống nhất.

---

## 4. Phạm vi Bàn giao v1 (Deliverables Checklist)

- [ ] **Engine:** Chuyển đổi preview & code pipeline sang React (TSX) + Tailwind CSS với `data-oid` AST instrumentation + Tailwind AST Patcher.
- [ ] **Canvas:** Host Selection Overlay tách khỏi iframe + Smart Nested Selection (`Cmd+Click`, double-click drill-down, Breadcrumb + Layer Tree) + Resize & Reorder handles.
- [ ] **Right Inspector:** Đầy đủ 7 nhóm Properties + Inline Text + Element-Scoped Prompt + `Dynamic` node guard.
- [ ] **UI Annotation:** Loại bỏ legacy Comment UI/schema; xây dựng 4 chế độ capture + Structured Markdown/JSON payload + nút Send-to-AI-Chat / Copy + trạng thái `open`/`resolved`.
- [ ] **Adapter:** Chuẩn hóa `AgentExecutionAdapter` với `LocalCLIDriver` (Codex / Claude / Antigravity) sẵn sàng cho Phase 2 Web deploy.
