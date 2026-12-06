# Ontology vận hành của Mew-Design

Lớp này tổ chức kiến thức hiện có theo **đối tượng → quan hệ → phạm vi → nguồn**.
Đây là ontology nhẹ cho chính sách studio, chưa phải ontology đầy đủ cho sản phẩm.
Markdown giữ hướng dẫn cho người đọc; catalog và graph JSON cung cấp dữ liệu cho công cụ.

## Cấu trúc

| Loại node | Nội dung |
| --- | --- |
| Track | web, figma, demo, documentation |
| RuleDocument | Một trong sáu nguồn policy; có track, hash và đường dẫn |
| RuleSection | Đoạn theo heading, giữ nguyên điều kiện, bullet và nguồn/dòng |
| Skill | Skill hiện có, phân tầng kích hoạt (`always_on` / `context_triggered` / `user_invoked`), đường dẫn và hash |
| Role | Trách nhiệm, phạm vi track và quyền (`write_scoped` / `read_only`) trong tài liệu role |
| Workflow | Pipeline đã có trong repository và phạm vi track áp dụng |

Quan hệ có hướng: `RuleDocument/Role/Workflow applies_to Track`, `RuleSection part_of RuleDocument`,
`RuleDocument/Role/Workflow mentions resource`. `mentions` chỉ ghi tên có backtick
và đích tồn tại, không diễn giải thành `requires`, không phải danh sách đầy đủ mọi
liên kết văn bản. Các đoạn được đánh `recorded`, không tự nâng thành `approved`.
Không có ngày hiệu lực hoặc owner được xác nhận thì không tự điền.

## AI đọc và áp dụng

1. Chọn track từ yêu cầu; nếu thiếu ngữ cảnh ảnh hưởng đến quyết định thì hỏi.
2. Kiểm tra graph còn khớp nguồn. Query theo track và subject.
3. Đọc cả nguồn bắt buộc, không chỉ kết quả khớp từ khóa.
4. Lấy bằng chứng sản phẩm: component key, token, slot, trạng thái và file đích.
5. Ghi lựa chọn với các rule ID được query trả về và lý do áp dụng.
6. Chạy bước kiểm phù hợp, báo giới hạn và chuyển đánh giá thẩm mỹ cho designer.

Ví dụ yêu cầu sửa Button trong Figma:

```sh
python3 tools/ontology.py query --track figma --subject Button
```

Kết quả nối Button với đoạn yêu cầu component-first, press state và build plan,
đồng thời trả mọi nguồn bắt buộc, bao gồm quyền ghi và explore/final.
Agent phải kiểm thư viện thật trước khi chọn component. Các ví dụ Export/primary
trong cuộc trao đổi không phải rule của Mew-Design nên không được đưa vào policy.
Nếu cần variant/slot mà repo chưa ghi, lấy từ dự án hoặc hỏi designer.

## Kiểm tra và giới hạn

`check` xác nhận ID duy nhất, quan hệ hợp lệ, phủ đầy đủ 6 file rule, 100% skills (đã phân tầng), roles (có quyền & track) và workflows (có track), hash nguồn và graph khớp build hiện tại. Query trả về toàn bộ Studio Context Map cho track (`mandatory_sources`, `default_ui_skills`, `workflows`, `roles`, `skill_tiers`, `matches`, `related_resources`) và luôn chạy check trước, không dùng graph cũ âm thầm.
`--subject` là tìm chuỗi, không phải tìm kiếm ngữ nghĩa hay RAG có model. Kết quả
rỗng không cho phép bỏ qua policy. Track quyết định phạm vi tài liệu; điều kiện
bên trong tài liệu vẫn cần được đọc, không tự resolve xung đột hay ngoại lệ.

Chưa có validator cho UI, canvas, bindings, contrast hoặc quyền công cụ. Các gate
trong tài liệu là hướng dẫn kiểm tra, không phải bằng chứng đã chạy. Không tuyên
bố UI đạt chuẩn chỉ vì `check` trả OK.

## Default UI skills

`catalog.json` khai báo `default_ui_skills` gồm chín skill mặc định. Build xác nhận
mọi skill tồn tại, ghi danh sách vào graph; query cho web/figma/demo trả danh sách
này để agent nạp trước khi thực hiện. Track documentation trả danh sách rỗng.
Đây là cấu hình kích hoạt rõ ràng, khác với quan hệ `mentions` chỉ để khám phá.
Quyền read-only của auditor/critic và các QA user-invoked vẫn giữ nguyên.


## Glossary liên kết Context Map

`ontology/glossary.json` là nguồn cho [GLOSSARY.md](../GLOSSARY.md). Thêm thuật ngữ
bằng ID ổn định, label, aliases, definition, distinction, sources, related_nodes
và defines_type (null nếu chưa mô hình hóa loại đó trong studio graph).

Graph bổ sung GlossaryDocument, Term và EntityType. `Term part_of GlossaryDocument`
ghi nơi định nghĩa; `Term defines EntityType` giải thích kiểu đối tượng;
`Term related_to resource` dẫn tới policy, role, skill hoặc workflow hiện có.
Chỉ chấp nhận tham chiếu thật, nguồn trong repo và cách gọi không mơ hồ giữa các term.
Nguồn được hash để phát hiện thay đổi. Term có status recorded, không tự gán approval.

Query nhận ID, tên hoặc alias chính xác (không phân biệt hoa/thường, chuẩn hóa
khoảng trắng), trả glossary_terms và glossary_resources. Nhãn và aliases mở rộng
phép tìm chuỗi ở RuleSection trong track đã chọn. Đây là tra cứu từ vựng, chưa phải
suy luận ngữ nghĩa hay RAG. Scope và mandatory_sources không bị bỏ qua vì một alias.

Ví dụ “nút bấm” trả term:button và các nguồn UI craft/Figma workflow. “Chỉ đọc” trả
term:read-only cùng role auditor. Các tài nguyên glossary chỉ là liên kết tra cứu;
không tự kích hoạt chúng hoặc mở rộng quyền. Thuật ngữ chưa có trả danh sách rỗng.
