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

## Mốc B — lưu trữ và quyền khảo sát

Khảo sát v2 dùng đúng ngân hàng 5 câu/6 phương án cũ; lưu lựa chọn, 5 ý kiến riêng, sao/góp ý tùy chọn, response_id và thời điểm do server cấp, đồng ý scope conversation_only trong JSON hội thoại hiện có. Phiên mới không bắt khảo sát; phiên cũ được bỏ qua bằng thao tác cùng Origin/đúng owner. Kế thừa khảo sát giữa hội thoại chỉ sau kiểm owner, giữ response_id gốc và kết quả phân tích phù hợp, không tính phản hồi mới. Không sửa schema/cloud database, model/prompt/DDGS, Firebase hoặc quota.

Đã PASS 39 Python tests +213 subtests trên PostgreSQL loopback tạm (fixture dùng schema thử riêng), và 13 Node tests. Kiểm owner, Origin, retry/idempotency, kế thừa, survey-later, đủ200nghề, Guest quota8 và metadata đều đạt. Đây không phải bằng chứng Neon/Firebase/DeepSeek LIVE.

`advisor/survey_reporting.py` mới là helper kiểm quyền/định dạng thống kê và CSV chống công thức; không truy vấn toàn database, không có endpoint hay giao diện quản lý công khai. Bảng nghiên cứu độc lập, đồng ý riêng, thời hạn và danh sách quản lý cần phê duyệt trong proposal trước mọi migration. SQL chỉ review, chưa thực thi.


## Mốc C — giao diện, prompt và QA trước Preview

Đã tích hợp lựa chọn khảo sát/compass theo reference; 5câu thật +ý kiến, rating/feedback; skip/later/pause/reload; bỏ header phụ; giữ nháp/prompt nghề đúng UID/session, không tự gửi. Chrome157 matrix Guest/Member mới/cũ và360/390/1280/1440 PASS,0exception; kiểm Enter, ô0/5/back/order, bank thật, đồng ý/metadata/analysis fixture và reduced-motion. Đã sửa clip la bàn mobile do flex-shrink, xem lại ảnh. Native touch activation headless BLOCKED (nút thử độc lập cũng không tạo click), không gọi kiểm mouse/DOM là touch/điện thoại thật.

39Python+213subtests,13Node PASS;20hash/fragment Hero/Stories/catalog giữ nguyên. Không phát lại200video. Bằng chứng/ảnh được lưu docs/qa/bee-optional-survey; báo cáo và file list docs/bee-approved-survey-report.md. Phân tích/provider/Auth trong browser fixture là mô phỏng, PG loopback thật; chưa DeepSeek/DDGS/Firebase/Neon LIVE. Prompt fixture939.7/899.4/648.7/791.4ms gồm config delay500ms, một lượt/case; không nhận LIVE nhanh hơn. Chưa migration hay manager/export thật. Tiếp theo tạo Preview từ commit giao diện xác định rõ, kiểm source/READY và thử URL thật.


## Mốc D — Preview đã READY, nghiệm thu UI còn bị chặn

Runtime commit `963e49f69a2c5918729a79ad9a43ec02c440e07b`; Preview https://khkt-kc1ao4a1c-khkt3.vercel.app, deployment `dpl_5ijJmov6GjAnpib9b6wX37zQP5EG`, target Preview/null. Project thực tế khkt3/khkt, ID prj_ZYNrx6mJp1SUWEX7vGO8c98G7489 (cùng project trước đổi tên từ quocan4). Build READY; source121file khớp từng SHA1 từ commit, chỉ file tracked, không tests/docs/artifacts/credentials. Kế thừa cấu hình Preview đầy đủ dpl_GUHDwJUF2fEZPQhVqyqfBCeo2R5U, không nhập QA/demo env vào deploy.

Hậu kiểm URL thật trả302; Chrome157 thực sự tới vercel.com/login. Vì vậy **Preview UI và kiểm Firebase/Neon/DeepSeek/DDGS LIVE mới vẫn BLOCKED/chưa kiểm**, không dùng local PASS để thay. Không đổi Vercel Authentication hoặc tạo môi trường/database mới để vượt chặn. Biên bản docs/bee-approved-survey-preview.json.

Production trước/sau giữ deployment dpl_Hgpbu87Jjq7Te8fbtfbGNoWM8waw, SHA395e9fcdd54407fcce1be43fcc1fca8c75289c1a; đây là mốc đọc mới, khác mốc cũ trong tài liệu lịch sử. Main remote giữ775019cf70c52fc5090a2eeedf142ebbfe82f4bb. Project/env/auth fingerprint không đổi. Không push/merge main, promote/Production, migration/reset hoặc đổi quota. Commit biên bản sau runtime chỉ có tài liệu, không phải source Preview mới.

Kho nghiên cứu/manager/export cần người dùng duyệt proposal/schema/consent/thời hạn và UID quản lý trước triển khai tiếp. Các chức năng UI và lưu survey trong metadata hiện có đã hoàn tất phần được phép; không báo chức năng quản lý nghiên cứu hoàn chỉnh.
