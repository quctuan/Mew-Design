# Mew-Design Studio

Guidelines, roles, skills và workflows cho công việc thiết kế có AI hỗ trợ.

Bắt đầu tại [AGENTS.md](AGENTS.md). Hệ thống giữ sáu file rule làm nguồn chính thức,
bổ sung [lớp ontology](ontology/README.md) để agent tra cứu phạm vi áp dụng,
quan hệ và căn cứ trước khi hành động.

```text
Brief → Track → Rule + source → Skill/Role/Workflow → Decision → Evidence
```

```sh
python3 tools/ontology.py build
python3 tools/ontology.py check
python3 tools/ontology.py query --track figma --subject Button
python3 -m unittest discover -s tests -v
```

- `.agents/rules/`: chính sách và giải thích gốc.
- `.agents/roles/`: trách nhiệm và giới hạn quyền từng role.
- `.agents/skills/`: quy trình và công cụ chuyên môn.
- `.agents/workflows/`: phối hợp các bước theo track.
- `ontology/catalog.json`: định danh policy và phạm vi track.
- `ontology/graph.json`: bản đồ sinh từ nguồn, không chỉnh tay.
- `tools/ontology.py`: dựng, kiểm tra và truy vấn bản đồ, không gọi model.
- `docs/projects/`: tri thức riêng của từng sản phẩm, chưa được tự suy ra thành ontology.

Xem [phạm vi chuyển đổi và khoảng trống](ontology/MIGRATION.md).
README và charter cũ được giữ trong `ontology/legacy-*.md` để đối chiếu.
