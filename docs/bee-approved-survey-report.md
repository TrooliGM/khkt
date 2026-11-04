# Bee — tích hợp demo khảo sát và Quay về

Nhánh `feat/bee-optional-survey-20261104`, worktree `D:/ui-resources/bee-hero-reference-20261103`, nền `4585dad8d4b36200ccc04427725f77760847abe9`. Các worktree bẩn khác được giữ nguyên. Chỉ Preview; chưa push/merge main hoặc phát hành Production.

## Đã sửa và nguyên nhân

- Quay về: trước nằm trên danh sách; nay đúng ô nhóm được nhấn, cao89px mobile/100px PC, xanh Bee, khôi phục12nhóm đúng thứ tự. Commit riêng `4754012`.
- Session mới trước gắn `survey_required=true` và frontend chặn prompt khi needsSurvey. Nay khảo sát tự nguyện; vào từ nghề đi thẳng chat, chỉ điền prompt sau khi xác minh owner/session. Tải thông tin nghề công khai song song cấu hình/xác thực, tái sử dụng một request. Tạo mới đã có exploration_journey nên bỏ được PUT lặp sau tạo.
- Prompt/bản nháp: giữ bản nháp cũ riêng nếu prompt nghề thay vào ô nhập, có nút khôi phục; không tự gửi. UID/identityEpoch và kiểm owner ở server ngăn lẫn tài khoản. Hội thoại có sẵn được mở lại thay vì tạo mới.
- Khảo sát: giữ nguyên văn5câu và6phương án/câu từ bank cũ; thêm ý kiến riêng tối đa400ký tự/câu, sao1–5 và góp ý2000ký tự đều tùy chọn. Có thể tạm dừng, tải lại và làm tiếp. Kế thừa khảo sát hoàn tất giữa hội thoại đúng owner, không tạo response_id mới hoặc phân tích lặp.
- Chat: bỏ header phụ bên trong, giữ navbar Bee, sidebar/lịch sử, account, composer/send/mic, quota, trạng thái phản hồi, phân tích và nguồn hiện có. Dùng bố cục/màu/la bàn của reference, không nhập demo questions/jobs/model replies.
- Qua đối chiếu ảnh, phát hiện flex-shrink làm cắt la bàn ở màn lựa chọn mobile. Sửa stage không co theo vùng cuộn; kiểm lại toàn bộ hình la bàn và dòng cuối trong bounds.
- Backend metadata và quyền đã commit riêng `0f032fc`. Lưu response_id, completed_at, version, đủ lựa chọn/ý kiến/rating/feedback/consent vào JSON hiện có, khóa hàng và kiểm owner; không DDL, không đổi TTL hay quyền lưu Member.

## File liên quan

| Phần | File |
|---|---|
| Quay về | `index.html`, `public/index.html`, `public/assets/career-library.js`, `public/assets/explore-compact-back.js` |
| Giao diện chat/khảo sát | `chat.html`, `public/chat.html`, `public/assets/bee-approved-survey.css`, `public/assets/optional-survey.js`, `public/assets/chat.js`, `public/assets/chat-journey.js` |
| Backend | `advisor/survey_questions.py`, `advisor/survey.py`, `advisor/store.py`, `advisor/postgres_store.py`, `advisor/postgres_adapter.py`, `advisor/routes.py` |
| Chuẩn bị nghiên cứu | `advisor/survey_reporting.py`, proposal `.md`/`.sql` — chưa endpoint/DDL/quyền quản lý |
| Kiểm thử | Các test optional_survey/survey_reporting và browser_optional_* mới; cập nhật browser_bee_experience và exact allowlist ARIA nghĩa thường “La bàn xanh” trong test_bee_brand |
| Bằng chứng/bộ nhớ | `docs/qa/bee-optional-survey/`, checkpoint này, project-memory, decisions |

Không sửa Hero, Truyện nghề hoặc thư viện200nghề/video/truyện; chứng cứ20hash/fragment tại [preservation.json](qa/bee-optional-survey/preservation.json). Không phát lại200video. Không đổi Firebase/Neon/DeepSeek/DDGS, model/prompt, database schema, quota8 hoặc khôi phục Hồ sơ hướng nghiệp cá nhân.

## Kiểm thử mới

- **PASS** 39 Python tests +213subtests; 13 Node tests. PostgreSQL thật nhưng là cluster loopback dùng một lần, schema fixture riêng; không migration Neon/Production. Kiểm metadata, idempotency, owner/Origin, giả source trái quyền, Guest quota8, giới hạn đầu vào, cùng các kiểm thử catalog/chat hiện có.
- **PASS** Chrome157.0.8103.38 mô phỏng360/390/1280/1440: ô đầu/ô6, Quay về/order/chiều cao/no-overflow; skip/later/5câu/Back/rating/reload; giữ nháp khi tạm dừng; Guest/Member mới/cũ giữ đúng prompt, không tự gửi, không lẫn UID. Phiên mới1POST/0PUT journey; phiên cũ0POST/1PUT cần thiết. Bàn phím Enter kích hoạt nhóm desktop và khôi phục focus.
- **PASS** la bàn không bị cắt, biểu mẫu cuộn được, composer nằm trong viewport, header phụ đã bỏ, reduced-motion tắt compass animation,0JavaScript exception. Tác giả đã xem và so sánh ảnh reference/sản phẩm, không coi đó là nghiệm thu người dùng.
- **BLOCKED** kiểm kích hoạt bằng touch tổng hợp: Chrome headless phát pointer/touch nhưng không tạo compatibility click, kể cả nút HTML thử độc lập (touch0click, mouse1click). Ca chức năng mobile dùng mouse/DOM trong viewport mô phỏng. Không gọi đây là touch activation PASS.
- **NOT TESTED** điện thoại/bàn phím/micro vật lý; Google login, Neon/DeepSeek/DDGS LIVE mới. Firebase/model trong harness là dữ liệu tổng hợp có nhãn, loại khỏi gói deploy. Bằng chứng browser mới không được thay nhãn thành LIVE.
- Kế thừa kiểm tìm kiếm/popup/video/nhánh truyện/retry/mic tổng hợp từ nền395e9fc khi phần tương ứng giữ hash; không áp dụng thay đổi Quay về cho Truyện nghề.

## Hiệu năng: điều đã đo và giới hạn

Nguyên nhân chặn prompt đã xác minh là guard khảo sát bắt buộc, không phải suy đoán DeepSeek chậm. Tải nghề song song và tạo journey ngay lúc tạo session giảm request lặp; vẫn giữ auth/owner/quota trước mọi thao tác riêng tư.

| Ca loopback PG + config cố ý chờ500ms | Prompt sẵn sàng từ navigation |
|---|---:|
| Guest mới |939.7ms|
| Guest đã có hội thoại |899.4ms|
| Member mới |648.7ms|
| Member đã có hội thoại |791.4ms|

Đo bằng polling25ms trong trình duyệt, một lượt/case; không coi là benchmark LIVE hoặc so phần chênh giữa Guest/Member thành tăng tốc. Trước sửa prompt bị khảo sát chặn nên không có thời gian sẵn sàng tương đương hợp lệ. Request/Server-Timing thực trong fixture lưu trong optional-matrix.json; auth dùng stub, PG loopback, model thay thế tổng hợp.

Kế thừa tối ưu mở shell của mốc trước: trung vị571.0→31.6ms trong fixture SQLite với config delay500ms; điều khiển571.1→575.4ms nên **chưa chứng minh điều khiển nhanh hơn**. Không trộn số liệu đó với PG mới. Hạ tầng hiện trả JSON hoàn chỉnh, không có first-token streaming; chưa triển khai lại giao thức. Thời gian Firebase/Neon/DeepSeek/DDGS/phản hồi đầu và hoàn tất LIVE trước/sau **chưa đo được ở lượt này**, không bịa con số hoặc đổi provider/prompt để giảm chờ.

## Cần phê duyệt, chưa triển khai

[Đề xuất kho nghiên cứu](bee-survey-research-proposal.md) và [SQL review](bee-survey-research-proposal.sql): đúng một bảng `bee_survey_responses` trên Neon Preview đã xác minh, đồng ý nghiên cứu riêng, thời hạn đề xuất90ngày và manager UID/nhóm quyền do người dùng xác nhận. Rollback additive/giữ dữ liệu được mô tả. Chưa chạy SQL, chưa cấp quyền, chưa mở thống kê/export toàn hệ thống. Helper CSV/quyền được unit test nhưng không phải chức năng quản lý hoàn chỉnh.

## Ảnh và chứng cứ

- [Mobile lựa chọn](qa/bee-optional-survey/approved-product-choice-390.png), [khảo sát](qa/bee-optional-survey/approved-product-survey-390.png), [đánh giá](qa/bee-optional-survey/approved-product-rating-390.png), [chat](qa/bee-optional-survey/approved-product-chat-390.png).
- [PC lựa chọn](qa/bee-optional-survey/approved-product-choice-1440.png), [Quay về ô6](qa/bee-optional-survey/approved-product-back-sixth-1440.png), [reference gốc](qa/bee-optional-survey/reference-choice-1440.png).
- [Ma trận browser](qa/bee-optional-survey/optional-matrix.json), [Python](qa/bee-optional-survey/optional-unit-tests.txt), [Node](qa/bee-optional-survey/optional-node-tests.txt), [chẩn đoán touch](qa/bee-optional-survey/native-tap-diagnostic.json).

Biên bản Preview sẽ ghi riêng deployment/source SHA và kiểm URL thật sau build. READY/hash không được dùng để báo PASS tương tác nếu Vercel Authentication chặn.


## Mốc D — Preview đã READY, nghiệm thu UI còn bị chặn

Runtime commit `963e49f69a2c5918729a79ad9a43ec02c440e07b`; Preview https://khkt-kc1ao4a1c-khkt3.vercel.app, deployment `dpl_5ijJmov6GjAnpib9b6wX37zQP5EG`, target Preview/null. Project thực tế khkt3/khkt, ID prj_ZYNrx6mJp1SUWEX7vGO8c98G7489 (cùng project trước đổi tên từ quocan4). Build READY; source121file khớp từng SHA1 từ commit, chỉ file tracked, không tests/docs/artifacts/credentials. Kế thừa cấu hình Preview đầy đủ dpl_GUHDwJUF2fEZPQhVqyqfBCeo2R5U, không nhập QA/demo env vào deploy.

Hậu kiểm URL thật trả302; Chrome157 thực sự tới vercel.com/login. Vì vậy **Preview UI và kiểm Firebase/Neon/DeepSeek/DDGS LIVE mới vẫn BLOCKED/chưa kiểm**, không dùng local PASS để thay. Không đổi Vercel Authentication hoặc tạo môi trường/database mới để vượt chặn. Biên bản docs/bee-approved-survey-preview.json.

Production trước/sau giữ deployment dpl_Hgpbu87Jjq7Te8fbtfbGNoWM8waw, SHA395e9fcdd54407fcce1be43fcc1fca8c75289c1a; đây là mốc đọc mới, khác mốc cũ trong tài liệu lịch sử. Main remote giữ775019cf70c52fc5090a2eeedf142ebbfe82f4bb. Project/env/auth fingerprint không đổi. Không push/merge main, promote/Production, migration/reset hoặc đổi quota. Commit biên bản sau runtime chỉ có tài liệu, không phải source Preview mới.

Kho nghiên cứu/manager/export cần người dùng duyệt proposal/schema/consent/thời hạn và UID quản lý trước triển khai tiếp. Các chức năng UI và lưu survey trong metadata hiện có đã hoàn tất phần được phép; không báo chức năng quản lý nghiên cứu hoàn chỉnh.
