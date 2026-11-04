# Bee — tích hợp demo khảo sát/Quay về đã duyệt

Nguồn: `D:/ui-resources/bee-hero-reference-20261103`, nhánh riêng `feat/bee-optional-survey-20261104`, nền `4585dad8d4b36200ccc04427725f77760847abe9`, Git sạch trước khi sửa. Giữ nguyên checkout bẩn `D:/khkt` và các worktree khác. Chỉ Preview, không push/merge main hoặc Production.

Tệp user đính kèm thực tế: `D:/Bee_Demo_KhaoSat_Chat_QuayVeGon_Codex.html.html`; đường dẫn `D:/khkt/Bee_Demo_KhaoSat_Chat_QuayVeGon_Codex.html` trong prompt không tồn tại. Đã đọc toàn bộ754dòng HTML/CSS/JS và chạy file gốc bằng Chrome trước sửa source; SHA256 `ba74d74395db28e78862dc1586cc4d47a503e13ecaf247307822f272736d1f12`. Không thay website bằng demo, không lấy câu hỏi/nghề/video/phản hồi giả từ demo. Xem `artifacts/survey-demo/reference-inspection.json` và chứng cứ được lưu lúc chốt QA.

| Hạng mục | Nền hiện có | Thay đổi theo demo |
|---|---|---|
| Quay về | Thanh nhỏ trên grid | Đúng slot nhóm đã chọn, button89px mobile/100px PC |
| Nhóm/nghề | 12 nhóm/200 nghề thật | Giữ nguyên; không dùng mẫu demo |
| Khảo sát | Bắt buộc trên session mới | Tự nguyện, bỏ qua, làm sau |
| Năm câu | Câu/phương án chính thức trong chat.js | Chuyển nguyên văn sang bank server, ý kiến riêng từng câu |
| Đánh giá | Chưa có | Sao1–5/góp ý tùy chọn, lưu sau consent |
| Prompt nghề | Dừng ở needsSurvey; chỉ điền sau khảo sát | Public detail fetch song song auth, chỉ bind sau owner/session verify |
| Header chat | Header phụ bên trong | Global Bee navbar, giữ sidebar/composer/quota/phản hồi |
| Lưu trữ | JSON trong hội thoại | Bổ sung metadata, giữ TTL/owner; không DDL |
| Nghiên cứu | Chưa có kho/role quản lý được xác nhận | Proposal riêng, không migration hoặc public export |

## Mốc A — component Quay về

Đã kiểm bằng Chrome157 tại360/390/1280/1440: nhóm đầu và thứ6, index0/5, height89/100px, khôi phục đủ12nhóm đúng thứ tự, không tràn ngang. `explore-compact-back.js` chỉ được gọi từ career-library.js; không sửa shared renderer/Truyện nghề. Group/card CSS nền và dữ liệu giữ nguyên. Nút mới ngắn trong cell theo demo, không stretch cao bằng card nghề; focus trở về đúng nhóm. CSS có hover/press và reduced-motion fallback.

Các thay đổi khảo sát/prompt/backend đang được kiểm tiếp; chưa coi là xong tại mốc A. Những sửa hiệu năng đã hoàn thành ở lượt trước được kế thừa, không làm lại. Kho nghiên cứu độc lập ở `docs/bee-survey-research-proposal.md` / `.sql` chỉ là đề xuất chưa duyệt, không chạy.
