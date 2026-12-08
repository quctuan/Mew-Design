---
description: Quy trình điều phối triển khai theo version/sprint — Chia ticket theo Wave (1 Agent = 1 mục tiêu trên worktree riêng) → Review độc lập chéo model → Circuit Breaker tự chẩn đoán 3 tầng (Brief → Quy trình → Nâng cấp Model) → Tích hợp & Ship
---

# PIPELINE 4: VERSION LOOP (ORCHESTRATE → BUILD → CROSS-MODEL REVIEW → META-DIAGNOSE → SHIP)

> **Áp dụng khi:** Triển khai một version, sprint hoặc feature lớn gồm nhiều ticket độc lập/phụ thuộc (ví dụ: `proto.dsgn` Sprint 2, Share & Publish, v0.7.0).
> **Tiêu chuẩn bắt buộc:** Mọi ticket có chạm UI tự động áp dụng 9 skill mặc định trong [ui-craft-standards](../rules/ui-craft-standards.md) và nguyên tắc [designer-in-the-loop](../rules/designer-in-the-loop.md). Không nới rộng quyền ghi của các role read-only.

---

## 0. Đội hình mặc định (T3 Code + Magpie)

| Vai trò | Model mặc định | Nhiệm vụ & Giới hạn |
|---|---|---|
| **Orchestrator** (Thread chính) | `Gemini 4 Neon` (Medium/High) | Đọc spec, chia Wave/Ticket, khóa phạm vi file, tổng hợp kết quả, chạy chẩn đoán 3 tầng khi kẹt. Không tự viết hết code của các ticket lớn. |
| **Builder** (Thực thi) | `magpie · Codex / codex/gpt-6.2-sol` (`effort: medium`) | Nhận đúng **1 ticket** trên `isolation: "worktree"` (khi chạy song song). Code + viết/chạy test trong phạm vi file được giao. |
| **Escalation Builder** *(chỉ dùng khi xin phép User)* | `magpie · Codex / codex/gpt-6.2-sol` (`effort: high`) | Chỉ kích hoạt sau khi đã loại trừ lỗi Brief & Quy trình (Tầng 1 & 2) mà Builder mặc định vẫn không giải được sau ngưỡng Circuit Breaker. |
| **Reviewer** (Kiểm duyệt độc lập) | `Antigravity / gemini-4-neon` (`thought_level: high`) | Mỗi lượt review là một `delegate_task` mới hoàn toàn (blind review, không gửi tiếp bằng `t3_thread_send`). Chỉ đọc & báo cáo lỗi có bằng chứng. |

*(Nếu provider/model mặc định chưa sẵn sàng trong `orchestrator_capabilities`, báo rõ cho User trước khi đổi; không tự ý đổi model khi chưa được duyệt.)*

---

## Stage 1 — Đọc Spec & Chia Wave / Ticket (Orchestrator)

1. Đọc tài liệu spec, kiến trúc và trạng thái git hiện tại (ví dụ: `PRD`, `TECH-ARCH`, `SPRINT-SPEC`).
2. Chia version thành các **Wave** (Wave sau phụ thuộc Wave trước; các ticket trong cùng 1 Wave **không được chạm chung file** để chạy song song an toàn).
3. Mỗi Ticket gửi cho Builder bắt buộc có đủ **5 phần**:
   - **Mục tiêu 1 câu:** Kết quả cụ thể cần đạt.
   - **Context tối thiểu:** Chỉ dẫn đúng các file/spec liên quan (tránh nhồi thừa).
   - **File Ownership (Phạm vi được phép sửa):** Danh sách file/thư mục được tạo hoặc sửa, và các file **cấm đụng / giới hạn dòng** (ví dụ: không phình monolith `FileViewer.tsx` quá 60 dòng).
   - **Tiêu chuẩn chất lượng:** Convention codebase + `ui-craft-standards` (nếu có UI).
   - **Tiêu chí thành công kiểm chứng bằng máy (Verifiable DoD):** Lệnh `typecheck`, `test`, `build` phải pass và đầu ra mong đợi.

---

## Stage 2 — Thực thi song song theo Wave (Builder Agents)

1. Gọi `orchestrator_capabilities` một lần ở đầu thread.
2. Với mỗi ticket trong Wave hiện tại, khởi chạy `delegate_task` cho **Builder** (`isolation: "worktree"` nếu nhiều ticket chạy song song).
3. Mỗi Builder chỉ xử lý đúng 1 ticket, tự chạy lệnh xác minh (`typecheck` / `test` / `build`) trước khi bàn giao tóm tắt: file đã sửa, kết quả test, rủi ro còn lại.
4. Không poll trạng thái bằng vòng lặp; chờ hệ thống đánh thức khi agent hoàn thành.

---

## Stage 3 — Review độc lập chéo Model (Reviewer Agent)

1. Khi Builder hoàn thành, khởi chạy một `delegate_task` **mới** cho **Reviewer** (không dùng chung thread với Builder).
2. Brief gửi Reviewer gồm: Spec/DoD của ticket, diff hoặc danh sách file đã sửa, và kết quả test Builder báo cáo.
3. Reviewer kiểm tra 4 trục:
   - **Đúng Spec & Edge cases:** Đáp ứng đủ yêu cầu và không bỏ sót trạng thái lỗi/trống.
   - **Bằng chứng kiểm thử:** `typecheck`, unit/integration test và build có thực sự pass và phủ đúng logic mới không.
   - **Kỷ luật kiến trúc:** Có vi phạm File Ownership, phình monolith hay phá vỡ module khác không.
   - **Chuẩn UI (nếu có):** Đạt 9 skill `ui-craft-standards` (không AI slop, accessibility, layout, copy, token).
4. **Xử lý lỗi nhỏ:** Nếu chỉ có lỗi vụn (typo, import thừa, format), Orchestrator tự sửa nhanh — không mở thêm vòng delegate mới.

---

## Stage 4 — Meta-Loop & Circuit Breaker 3 Tầng (Chống vòng lặp vô hạn)

**Ngưỡng kích hoạt (Circuit Breaker):** Nếu một ticket bị **Review fail 2 vòng liên tiếp** (hoặc Builder kẹt lặp lỗi không tiến triển), **DỪNG retry ngay lập tức**. Orchestrator bắt buộc chẩn đoán theo đúng thứ tự 3 tầng:

1. **Tầng 1 — Quy tắc & Brief (Sửa trước, rẻ nhất):**
   - Mục tiêu hoặc tiêu chí DoD có mơ hồ / mâu thuẫn không?
   - Context đưa cho Builder có thiếu file/type/contract quan trọng không?
   - Tiêu chuẩn chất lượng có quá chung chung không?
   → *Hành động:* Viết lại Brief & DoD rõ hơn rồi giao lại.

2. **Tầng 2 — Quy trình phối hợp (Sửa khi Brief đã rõ):**
   - Ticket có quá to, ôm nhiều mối quan tâm cùng lúc không?
   - Thứ tự Wave có sai (thiếu contract/interface từ ticket trước) hoặc format output handoff chưa thống nhất không?
   → *Hành động:* Chẻ nhỏ ticket, sắp xếp lại thứ tự Wave hoặc chốt lại interface trung gian.

3. **Tầng 3 — Nhân sự / Nâng cấp Model (Biện pháp cuối):**
   - Chỉ khi Tầng 1 và Tầng 2 đã kiểm tra đạt chuẩn mà model thực thi vẫn không xử lý được độ phức tạp kỹ thuật (ví dụ: AST transform, worker concurrency, thuật toán layout khó).
   → *Hành động:* **Dừng lại và xin phép User** trước khi chuyển ticket đó sang `Escalation Builder` (`codex/gpt-6.2-sol`, `effort: high`). Nêu rõ: ticket nào kẹt, 2 vòng đã fail vì gì, và lý do cần nâng cấp model.

---

## Stage 5 — Tích hợp, Xác minh toàn cục & Báo cáo Ship

1. Merge lần lượt các worktree đã pass review theo thứ tự Wave.
2. Chạy kiểm tra toàn cục trên nhánh tích hợp: `typecheck`, toàn bộ test suite (cả sprint cũ lẫn mới), `build` và kiểm tra trực quan (nếu là UI).
3. Báo cáo ngắn gọn cho User:
   - Danh sách Ticket đã hoàn thành theo từng Wave.
   - Các điều chỉnh quy trình/brief đã thực hiện trong Meta-Loop (nếu có).
   - Các ticket đã xin nâng cấp model (nếu có) và kết quả kiểm thử cuối cùng.

---

## Mẫu lệnh gọi nhanh

```text
Áp dụng workflow version-loop triển khai [tên version / sprint, ví dụ: Sprint 2 theo docs/projects/proto_dsgn/SPRINT-2-SPEC.md].
- Thực thi: magpie · Codex (gpt-6.2-sol, medium) — escalate lên gpt-6.2-sol (high) nếu fail sau chẩn đoán 2 vòng (xin phép trước).
- Review: Antigravity (gemini-4-neon, high).
- Ràng buộc cứng: [liệt kê giới hạn file/test nếu có].
```
