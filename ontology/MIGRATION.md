# Phạm vi chuyển đổi

Đã tổ chức lại lối vào AGENTS và README; giữ nguyên sáu nguồn rule để không mất
điều kiện và ngoại lệ. Graph bao phủ mọi heading của sáu nguồn, cùng toàn bộ file
role/workflow và các SKILL.md hiện diện. Hash phát hiện nguồn thay đổi.

Các tài liệu cũ lặp lại số lượng và danh sách skill: README ghi ba always-on,
charter và design-tracks ghi chín. Lối vào mới dẫn về nguồn rule thay vì tiếp tục
chép danh sách. Hai bản cũ được lưu để đối chiếu, không tự gán lịch sử phê duyệt.

Quy tắc gốc vẫn là văn bản. Chia theo heading là bước tạo đơn vị truy xuất có nguồn;
chưa phải chuyển mọi câu MUST thành predicate thực thi. Rule về explore cho phép
local values trong giai đoạn so sánh, trong khi craft có semantic tokens: phải đọc
cả phạm vi fidelity, không áp một kết quả search cho mọi trường hợp.

Figma workflow có thể cho sửa frame đã review tại chỗ; ui-builder giới hạn agent
đó trong section mới. Vì vậy quyền phụ thuộc actor; main session không được lấy
workflow để mở rộng quyền của subagent. Query chưa tự giải quyết các điều kiện này.

## Bổ sung tri thức sản phẩm

Mỗi project cần inventory đã kiểm chứng: token/component ID, variant, slot, screen,
flow, action group, owner, nguồn quyết định và phạm vi. Không tạo chúng từ tên file
research hoặc từ ví dụ minh họa. Khi có dữ liệu, thêm kiểu node và kiểm tra tương
ứng, tránh nối gần đúng khi tham chiếu chưa tồn tại.

Mỗi decision nên ghi: yêu cầu, track, fidelity, actor, đối tượng thật, rule/source,
phương án chọn, lý do, approval evidence (hoặc pending), kiểm tra đã chạy và kết quả.
Không đổi pending thành approved chỉ vì build hoặc graph validation thành công.
