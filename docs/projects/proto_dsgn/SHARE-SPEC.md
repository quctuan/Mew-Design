# Share & Publish Spec — Collaborate, Access Control & Public Site Publishing

> **Parent Docs:** [PRD-v1.md](PRD-v1.md) · [TECH-ARCH-v1.md](TECH-ARCH-v1.md) · [SPRINT-1-SPEC.md](SPRINT-1-SPEC.md) · [SPRINT-2-SPEC.md](SPRINT-2-SPEC.md)  
> **Target Repo:** `quctuan/proto.dsgn` (base `main` @ `f0dca826b`)  
> **Tham khảo UX:** Magic Pattern Share Modal (2 tab `Collaborate` | `Publish` + `Site Metadata`)  
> **Trạng thái:** Draft — Chờ duyệt spec trước khi triển khai  
> **Mục tiêu:** Nâng cấp tính năng **Share** trên Proto Cloud Workbench từ dialog publish đơn giản hiện tại thành hệ thống chia sẻ hoàn chỉnh gồm: (1) cộng tác & phân quyền chi tiết theo từng project (`Collaborate`), (2) xuất bản trang preview công khai có URL ổn định & cấu hình `Site Metadata` (`Publish`), và (3) trải nghiệm xem `Preview` độc lập / chế độ `View only` mượt mà cho người được mời.

---

## 1. Đánh giá Hiện trạng & Khoảng trống (Gap Analysis)

Audit thực tế trên `quctuan/proto.dsgn` (`apps/web/app/_workbench/share-preview.tsx`, `api/workbench-cloud.ts`, `supabase/migrations/20261207143831_cloud_workbench.sql`, `supabase/migrations/20261208004500_team_workspaces_realtime.sql`, `apps/web/app/_workbench/entry.tsx`, `cloud-entry.tsx`, `workbench.tsx`):

| Hạng mục | Hiện trạng trong codebase | Khoảng trống so với Magic Pattern |
| :--- | :--- | :--- |
| **Modal Share** | `SharePreview` là 1 `<dialog>` đơn giản, chỉ có nút `Publish vN`, input link và `Revoke link`. | Thiếu bố cục 2 tab **`Collaborate`** \| **`Publish`**, chưa tách rõ luồng cộng tác nội bộ với xuất bản public. |
| **Link Preview & Editor** | Chỉ có link Editor (`/?project=<id>`) và link publish snapshot (`/#share=<token>`). | Thiếu cụm 2 link trong `Collaborate`: **Preview** (xem bản live của project, có dropdown chọn bản mới nhất/version) & **Editor** (mở Workbench). |
| **Phân quyền theo Project** | Chỉ phân quyền ở cấp Workspace (`proto_workspace_members`: `owner`/`editor`/`viewer`). | Chưa mời được từng người bằng email (`Emails, comma-separated`), chưa có danh sách `Who has access` riêng cho từng project, chưa đổi/gỡ quyền từng người. |
| **Chế độ truy cập chung** | Mặc định toàn bộ thành viên workspace xem/sửa được mọi project trong workspace. | Thiếu dropdown **`Who has access`**: `Only those invited` / `Anyone in <Workspace>` / `Anyone with the link (Can view)`. |
| **Chế độ Viewer Read-Only** | DB (`proto_put_state`) chặn ghi bằng lỗi `403/404` nếu là `viewer`. | UI `Workbench` chưa nhận `accessRole` nên vẫn cho bấm sửa rồi mới báo lỗi. Cần khóa read-only chủ động + badge `View only`. |
| **Public URL khi Publish** | Dùng `/#share=<token>` (hash fragment) và `proto_publish_preview` **đổi `token` mới** mỗi khi publish revision mới. | (1) Gửi link cũ bị gãy khi update version mới. (2) URL hash không gửi lên server nên Slack/Zalo/FB không đọc được OG Title/Description/Image. |
| **Site Metadata** | Bảng `proto_shared_previews` chỉ lưu `{ title, html, react }`, không cho chỉnh sửa. | Thiếu khối **`Site Metadata`** (Title, Description, OG Image) có preview card trực tiếp trong tab `Publish`. |

---

## 2. Kiến trúc Tổng thể & Luồng dữ liệu

```mermaid
flowchart LR
    subgraph UI["Workbench Header → ShareModal"]
        T1["Tab 1: Collaborate\n• Preview & Editor links\n• Give access (emails + role)\n• Workspace toggle banner\n• Who has access dropdown + member list"]
        T2["Tab 2: Publish\n• Publish / Update vN / Unpublish\n• Stable public URL (/p/:token)\n• Site Metadata (Title, Desc, OG Image)"]
    end

    subgraph API["Vercel API: api/workbench-cloud.ts"]
        A_ACCESS["GET/PATCH ?action=access"]
        A_MEM["POST/PATCH/DELETE ?action=members"]
        A_SHARE["GET/POST/PATCH/DELETE ?action=share"]
        A_LIVE["GET ?action=live-preview"]
        A_SITE["GET ?action=site (rewrite /p/:token)\nSSR OG Meta Tags + Sandboxed Preview"]
    end

    subgraph DB["Supabase Postgres + RLS"]
        P["proto_projects\n(+ link_access)"]
        PM["proto_project_members\n(project_id, email, user_id, role)"]
        WM["proto_workspace_members"]
        SP["proto_shared_previews\n(stable token + meta_title/desc/image)"]
    end

    T1 --> A_ACCESS
    T1 --> A_MEM
    T2 --> A_SHARE
    A_ACCESS <--> P
    A_ACCESS <--> WM
    A_MEM <--> PM
    A_SHARE <--> SP
    A_LIVE --> P
    A_LIVE --> PM
    A_SITE --> SP
```

---

## 3. Thiết kế Chi tiết UX / UI

### 3.1. Component `ShareModal` (thay thế `SharePreview`)
- **Files:** `apps/web/app/_workbench/share-preview.tsx` (hoặc tách thêm `share-modal.module.css`).
- **Phong cách:** Dark surface đồng bộ với Proto Workbench (`var(--raised)`, `var(--stroke)`, `border-radius: 16px`, backdrop mờ nhẹ), hỗ trợ đóng bằng `Escape` / click backdrop / nút `X`, trả focus về nút `Share` khi đóng.
- **Header Modal:** Tab bar canh giữa gồm 2 tab có underline active:
  - `Collaborate` (mặc định khi mở)
  - `Publish` (hiện chấm xanh nhỏ cạnh chữ nếu project đang ở trạng thái Published)

### 3.2. Tab 1 — `Collaborate`

1. **Khối Copy Links (2 dòng nằm trong 1 card viền mảnh, chia bằng divider ngang):**
   - **Dòng 1 — Preview:**
     - Icon trạng thái: `Lock` (khi `link_access !== 'public_view'`) hoặc `Globe` (khi `link_access === 'public_view'`).
     - Nhãn `Preview` + URL rút gọn (`proto-dsgn-cloud.vercel.app/?project=…&mode=preview`).
     - Nút **Copy** (đổi sang icon `Check` trong 2 giây sau khi copy).
     - Nút dropdown `▾`: cho chọn chế độ link Preview:
       - `Latest version` (`/?project=<id>&mode=preview`) — luôn hiển thị bản mới nhất.
       - `Current version (vN)` (`/?project=<id>&mode=preview&v=<N>`) — ghim cố định phiên bản đang mở.
   - **Dòng 2 — Editor:**
     - Icon trạng thái (`Lock` / `Users`).
     - Nhãn `Editor` + URL rút gọn (`proto-dsgn-cloud.vercel.app/?project=…`).
     - Nút **Copy**.

2. **Khối `Give access`:**
   - Tiêu đề mục `Give access` (chỉ hiển thị cho `owner` / `editor`; `viewer` thấy thông báo quyền xem).
   - Hàng nhập liệu:
     - Input `Emails, comma-separated` (hỗ trợ paste/nhập nhiều email cách nhau bởi dấu phẩy hoặc khoảng trắng, validate định dạng email và loại bỏ trùng lặp).
     - Select chọn quyền mặc định cho lượt mời: `Can edit` (`editor`) | `Can view` (`viewer`).
     - Nút **`Invite`** (disabled khi input rỗng hoặc đang gửi).
   - Sau khi mời thành công: thêm ngay vào danh sách `Who has access` + hiển thị thanh thông báo gọn kèm nút **`Copy link`** để gửi trực tiếp cho đồng đội qua Slack/Zalo (không cần phụ thuộc dịch vụ email).
   - *(Không đưa banner "earn 100 credits" của Magic Pattern vì `proto.dsgn` không dùng cơ chế credits.)*
   - **Banner Workspace:**
     - Nền nhấn xanh nhạt (dark accent surface): `[Avatar Workspace] Share with workspace: <Tên Workspace>` + nút hành động:
       - Nếu `link_access === 'invited'`: nút **`Invite`** (bật `link_access = 'workspace'` để cả workspace truy cập được).
       - Nếu đã chia sẻ cho workspace: badge **`Shared`** + nút mở nhanh/copy link mời thành viên vào workspace.

3. **Khối `Who has access`:**
   - Tiêu đề mục `Who has access`.
   - Select kiểm soát phạm vi truy cập chung (`link_access`):
     - `Only those invited` — Chỉ Owner và danh sách email được mời trực tiếp.
     - `Anyone in <Workspace Name>` — Toàn bộ thành viên trong Workspace (theo role của workspace) + người được mời trực tiếp.
     - `Anyone with the link` — Ai có link `Preview` đều xem được không cần đăng nhập; link `Editor` mở ở chế độ read-only nếu đã đăng nhập hoặc điều hướng sang Preview.
   - Danh sách thành viên có quyền truy cập (cuộn gọn nếu > 5 người):
     - Dòng đầu tiên luôn là **Owner**: `[Avatar] owner@email.com` — nhãn `Owner` (khóa, không đổi/xóa).
     - Các thành viên mời theo project (`proto_project_members`): `[Avatar] member@email.com` + tag nhỏ `Pending` (nếu email chưa có tài khoản đăng ký) + dropdown quyền:
       - `Can edit`
       - `Can view`
       - Divider + `Remove access` (chữ đỏ nhạt).

### 3.3. Tab 2 — `Publish`

1. **Khối trạng thái xuất bản (Card viền mảnh):**
   - **Khi chưa publish (`Not published`):**
     - Chấm tròn xám + tiêu đề **`Not published`** + 1 dòng phụ `"Publish to make this design available at a public URL."`
     - Nút chính **`Publish`** (xuất bản revision hiện tại `vN`).
   - **Khi đã publish (`Published`):**
     - Chấm tròn xanh lá + tiêu đề **`Published · vN`** + dòng link public có thể click mở tab mới (`https://proto-dsgn-cloud.vercel.app/p/<token>`).
     - Hàng nút hành động:
       - **`Copy URL`** + **`Open ↗`**
       - Nếu revision hiện tại `vM > vN`: nút chính **`Update to vM`** (build & cập nhật snapshot nhưng **giữ nguyên Public URL cũ**).
       - Nút phụ **`Unpublish`** (thu hồi link công khai, có bước xác nhận ngắn).

2. **Khối `Site Metadata`:**
   - **Khi chưa publish:**
     - Tiêu đề `Site Metadata` (muted) + ghi chú `"Publish your site to edit its metadata."`
     - Preview card disabled: khung ảnh trống (`—`) bên trái + `Title not set` / `Description not set` in nghiêng bên phải (đúng tinh thần Magic Pattern).
   - **Khi đã publish:**
     - Form chỉnh sửa trực tiếp (gọi `PATCH ?action=share`, lưu tức thì không cần rebuild HTML):
       - **Title** (input, tối đa 100 ký tự, mặc định lấy `project.title`)
       - **Description** (textarea 2 dòng, tối đa 200 ký tự)
       - **Social preview image URL** (tùy chọn, validate `https://...`; nếu bỏ trống dùng ảnh OG mặc định của `proto.dsgn`)
     - Nút **`Save metadata`** (chỉ bật khi có thay đổi).
     - **Live Social Card Preview** ngay bên dưới để xem trước cách thẻ link hiển thị khi gửi lên Slack/Zalo/Facebook.

### 3.4. Chế độ `Preview` & `View only` trên Workbench
- **Route `/?project=<id>&mode=preview(&v=<N>)`:**
  - Mở giao diện Preview toàn màn hình gọn gàng (header mỏng gồm tên project, bộ chuyển màn hình nếu có nhiều screen, nút chọn viewport Desktop/Mobile, và nút **`Open in Editor`** nếu người dùng có quyền `owner`/`editor`).
  - Không hiển thị Agent panel, Visual Edit hay Code tab.
- **Chế độ `Viewer` (`accessRole === 'viewer'`) trên Workbench Editor:**
  - `Workbench` nhận prop `accessRole` từ `CloudProjectEntry`.
  - Khi là `viewer`: hiển thị badge `View only` trên header, tự động bật `readOnly` (khóa Agent submit, Visual Edit save, Code save, Return revision) để tránh lỗi ghi DB bất ngờ.

---

## 4. Thiết kế Database & Phân quyền (Supabase Migration)

Tạo file migration mới: **`supabase/migrations/20261208120000_project_share_and_publish.sql`**.

### 4.1. Thay đổi Schema

1. **Mở rộng `public.proto_projects`:**
   ```sql
   alter table public.proto_projects
     add column if not exists link_access text not null default 'workspace'
     check (link_access in ('invited', 'workspace', 'public_view'));
   ```
   *(Mặc định `'workspace'` để tương thích 100% với các project team hiện có.)*

2. **Tạo bảng `public.proto_project_members`:**
   ```sql
   create table if not exists public.proto_project_members (
     id uuid primary key default gen_random_uuid(),
     project_id uuid not null references public.proto_projects(id) on delete cascade,
     email text not null check (length(trim(email)) between 3 and 254),
     user_id uuid references auth.users(id) on delete set null,
     role text not null check (role in ('editor', 'viewer')),
     invited_by uuid references auth.users(id) on delete set null,
     created_at timestamptz not null default now(),
     unique (project_id, email)
   );
   create index if not exists proto_project_members_user_idx
     on public.proto_project_members(user_id, project_id);
   create index if not exists proto_project_members_email_idx
     on public.proto_project_members(lower(email), project_id);
   ```
   - `email` luôn được chuẩn hóa `lower(trim(email))` khi insert.
   - `user_id` tự động tra cứu từ `auth.users` khi mời (nếu user đã có tài khoản) hoặc tự gắn khi người được mời mở project lần đầu.

3. **Mở rộng `public.proto_shared_previews`:**
   ```sql
   alter table public.proto_shared_previews
     add column if not exists meta_title text not null default '',
     add column if not exists meta_description text not null default '',
     add column if not exists meta_image text not null default '',
     add column if not exists updated_at timestamptz not null default now();
   ```

### 4.2. Quy tắc Phân quyền (RLS & Helper Functions)

Cập nhật `proto_can_read_project(p_project)` và `proto_can_edit_project(p_project)`:
- **Quyền đọc (`proto_can_read_project`):**
  1. `p.owner_id = auth.uid()`
  2. Hoặc có bản ghi trong `proto_project_members` khớp `user_id = auth.uid()` hoặc `lower(email) = lower(coalesce(auth.jwt()->>'email', ''))`
  3. Hoặc `p.link_access in ('workspace', 'public_view')` VÀ user là thành viên trong `proto_workspace_members` của `p.workspace_id`
  4. Hoặc `p.link_access = 'public_view'` (cho phép đọc qua RPC preview).
- **Quyền sửa (`proto_can_edit_project`):**
  1. `p.owner_id = auth.uid()`
  2. Hoặc có bản ghi trong `proto_project_members` với `role = 'editor'`
  3. Hoặc `p.link_access in ('workspace', 'public_view')` VÀ user là `owner`/`editor` trong `proto_workspace_members` của `p.workspace_id`.
- **Hàm xác định vai trò (`proto_project_role(p_project)`):** trả về `'owner' | 'editor' | 'viewer' | null` để Frontend bật read-only chính xác.

### 4.3. Danh sách RPC mới & cập nhật

| RPC | Quyền gọi | Mô tả |
| :--- | :--- | :--- |
| `proto_get_project_access(p_project uuid)` | `authenticated` (can read) | Trả về `{ link_access, caller_role, workspace: { id, name }, owner: { user_id, email }, members: [{ id, email, user_id, role, pending, created_at }] }`. |
| `proto_set_project_access(p_project uuid, p_link_access text)` | `authenticated` (owner/editor) | Cập nhật `proto_projects.link_access` (`invited` \| `workspace` \| `public_view`). |
| `proto_invite_project_members(p_project uuid, p_emails text[], p_role text)` | `authenticated` (owner/editor) | Upsert tối đa 20 email/lần (tự map `user_id` nếu tồn tại trong `auth.users`), trả về danh sách `members` mới nhất. |
| `proto_update_project_member(p_project uuid, p_member_id uuid, p_role text)` | `authenticated` (owner/editor) | Đổi quyền `editor` ↔ `viewer`. |
| `proto_remove_project_member(p_project uuid, p_member_id uuid)` | `authenticated` (owner/editor) | Xóa quyền truy cập của thành viên khỏi project. |
| `proto_publish_preview(...)` *(cập nhật)* | `authenticated` (owner/editor) | Khi `on conflict (project_id) do update`: **giữ nguyên `token` hiện có**, chỉ cập nhật `revision_id`, `snapshot`, `updated_at`, giữ nguyên `meta_title`/`meta_description`/`meta_image` nếu đã cấu hình. |
| `proto_update_preview_metadata(p_project, p_title, p_description, p_image)` | `authenticated` (owner/editor) | Lưu `Site Metadata` cho bản đang publish mà không cần rebuild HTML. |
| `proto_preview_link(p_project uuid)` *(cập nhật)* | `authenticated` (can read) | Trả về `{ token, revision_id, meta_title, meta_description, meta_image, updated_at }`. |
| `proto_read_preview(p_token uuid)` *(cập nhật)* | `anon`, `authenticated` | Trả về `{ title, html, react, meta_title, meta_description, meta_image, revision_id }`. |
| `proto_read_live_preview(p_project uuid, p_revision int default null)` | `anon`, `authenticated` | Đọc files của revision chỉ định (hoặc mới nhất) nếu user có quyền đọc HOẶC `link_access = 'public_view'`. |

---

## 5. Thiết kế Backend API & Routing

### 5.1. Mở rộng `api/workbench-cloud.ts`

| Endpoint | Method | Auth | Mô tả |
| :--- | :--- | :--- | :--- |
| `?action=access&project=<id>` | `GET` | Bearer | Gọi `proto_get_project_access`. |
| `?action=access&project=<id>` | `PATCH` | Bearer | Body `{ link_access }`, gọi `proto_set_project_access`. |
| `?action=members&project=<id>` | `POST` | Bearer | Body `{ emails: string[], role: 'editor' \| 'viewer' }`, validate email format (tối đa 20 email), gọi `proto_invite_project_members`. |
| `?action=members&project=<id>` | `PATCH` | Bearer | Body `{ memberId, role }`, gọi `proto_update_project_member`. |
| `?action=members&project=<id>` | `DELETE` | Bearer | Query/body `memberId`, gọi `proto_remove_project_member`. |
| `?action=share&project=<id>` | `GET` / `POST` / `DELETE` | Bearer | Đọc / Publish (giữ nguyên `token`) / Unpublish. |
| `?action=share&project=<id>` | `PATCH` | Bearer | Body `{ title, description, image }`, validate URL `https://` cho `image`, gọi `proto_update_preview_metadata`. |
| `?action=live-preview&project=<id>&revision=<opt>` | `GET` | Optional Bearer | Gọi `proto_read_live_preview`, bundle React nếu cần và trả về `{ title, html, react, revision_id, can_edit }`. |
| `?action=site&token=<uuid>` | `GET` | Public | Trả về `text/html; charset=utf-8` chứa đầy đủ `<title>`, `<meta name="description">`, `<meta property="og:title|og:description|og:image|og:type">`, `<meta name="twitter:card">` + full-viewport sandboxed iframe render bản publish. |

### 5.2. Rewrite Public URL trong `vercel.json`
Thêm rule rewrite để có đường dẫn công khai gọn gàng và crawler mạng xã hội đọc được OG metadata:

```json
"rewrites": [
  { "source": "/p/:token", "destination": "/api/workbench-cloud?action=site&token=:token" }
]
```

- Link công khai mới: `https://proto-dsgn-cloud.vercel.app/p/<token>`
- Link cũ (`/#share=<token>`) vẫn giữ nguyên trong `SharedPreview` để đảm bảo tương thích ngược.

---

## 6. Kế hoạch Triển khai theo Task

| Task | Phạm vi & Files chính | Đầu ra |
| :--- | :--- | :--- |
| **T1 — SQL Migration** | `supabase/migrations/20261208120000_project_share_and_publish.sql` | Schema `link_access`, `proto_project_members`, metadata cột mới trên `proto_shared_previews`, RLS & toàn bộ RPC. |
| **T2 — Cloud API & Public `/p/:token`** | `api/workbench-cloud.ts`, `vercel.json` | Actions `access`, `members`, `share` (`PATCH`), `live-preview`, `site` (HTML + OG tags) + rewrite `/p/:token`. |
| **T3 — `ShareModal` UI (2 tab)** | `apps/web/app/_workbench/share-preview.tsx`, `share-modal.module.css` | Modal 2 tab `Collaborate` \| `Publish`, Copy Preview/Editor links, Invite nhiều email, Workspace banner, `Who has access`, Publish/Update/Unpublish, `Site Metadata` + Live preview card. |
| **T4 — Live Preview & Viewer Read-Only** | `apps/web/app/_workbench/entry.tsx`, `cloud-entry.tsx`, `workbench.tsx` | Hỗ trợ `/?project=<id>&mode=preview(&v=<N>)`; truyền `accessRole` vào `Workbench` để bật chế độ `View only` cho `viewer`. |
| **T5 — Unit Tests & Verification** | `apps/web/tests/canvas-v2/share-modal.test.tsx`, `cloud-workbench.test.ts` | Test đầy đủ 2 tab, parse comma-separated emails, đổi quyền/xóa member, Publish/Update giữ nguyên URL, lưu Site Metadata, typecheck & Next.js cloud build. |
| **T6 — Deploy & E2E Smoke Check** | Supabase SQL migration + push `main` → Vercel | Chạy migration lên Supabase, verify live trên `proto-dsgn-cloud.vercel.app` (tạo share, mở `/p/:token` kiểm tra OG meta tags, mở link Preview & test quyền `viewer`). |

---

## 7. Tiêu chí Nghiệm thu (Exit Gate)

| # | Tiêu chí | Cách kiểm chứng |
| :-: | :--- | :--- |
| 1 | Bấm **Share** trên header mở modal 2 tab **`Collaborate`** \| **`Publish`** đúng bố cục tham khảo Magic Pattern, hỗ trợ `Escape` và quản lý focus | Component test + kiểm tra trực quan |
| 2 | Tab **Collaborate** có đủ 2 dòng link **Preview** (kèm dropdown Latest / Current vN) & **Editor** với nút Copy hoạt động | Unit test + mở trực tiếp 2 link trên trình duyệt |
| 3 | Nhập nhiều email cách nhau bằng dấu phẩy (`a@x.com, b@x.com`) + bấm **Invite** thêm được vào `Who has access`, đổi quyền `Can edit`/`Can view` và `Remove` cập nhật ngay | API test + kiểm tra thực tế trên DB |
| 4 | Đổi dropdown `Who has access` (`Only those invited` / `Anyone in Workspace` / `Anyone with the link`) có hiệu lực thật ở RLS/API | Test với tài khoản owner, thành viên, và ẩn danh |
| 5 | Tài khoản `Viewer` mở link Editor tự động ở trạng thái `View only` (không sửa được) | Kiểm tra trên Workbench |
| 6 | Tab **Publish** xuất bản ra `/p/<token>`, bấm **Update to vM** cập nhật nội dung nhưng **giữ nguyên URL cũ**; bấm **Unpublish** trả về 404 | `curl` + trình duyệt |
| 7 | Chỉnh **Site Metadata** (Title, Description, OG Image) và kiểm tra `curl https://proto-dsgn-cloud.vercel.app/p/<token>` thấy đúng thẻ `<title>` và `og:*` | `curl` kiểm tra HTML head |
| 8 | `npm --prefix apps/web run typecheck`, unit test suite, và Cloud Next.js build pass 100% | CI / local build log |

---

## 8. Điểm cần duyệt trước khi triển khai (Open Decisions)

1. **Thông báo khi mời qua email (`Give access`):**
   - *Đề xuất (mặc định):* Lưu quyền theo email vào `proto_project_members` (người được mời đăng nhập đúng email sẽ thấy & mở được project ngay) + hiện nút **`Copy link`** sau khi bấm Invite để gửi qua Slack/Zalo — không cần cấu hình thêm dịch vụ SMTP/Resend.
   - *Tùy chọn mở rộng sau:* Nối Resend API nếu có API key và domain gửi mail.
2. **Public URL khi Publish:**
   - Dùng `/p/<token>` (hỗ trợ đầy đủ OG metadata cho Slack/Zalo/FB) và **giữ nguyên URL** khi bấm `Update` lên version mới (giữ tương thích ngược link `/#share=<token>` cũ).
3. **Phạm vi triển khai:**
   - Làm trọn bộ 1 đợt cả `Collaborate` + `Publish` + `Site Metadata`, hay tách Phase 1 (`Publish` + `Site Metadata` + khung 2 tab) và Phase 2 (`Collaborate` phân quyền theo project)?
4. **Áp dụng Migration SQL lên Supabase:**
   - Chạy file `supabase/migrations/20261208120000_project_share_and_publish.sql` qua Supabase SQL Editor (hoặc cấp quyền CLI để agent chạy trực tiếp).
