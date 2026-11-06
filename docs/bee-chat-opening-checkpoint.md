# Mở Bee AI từ Trang chủ — 06/11/2026

Chỉ sửa tốc độ mở giao diện/ô nhập, giữ thiết kế đã duyệt. Không tối ưu thời gian sinh câu trả lời trong mốc này.

## Nguyên nhân đã xác minh

- `chat.js`: HTML có khung chat/textarea nhưng trạng thái `connecting` chỉ kết thúc sau Firebase → khôi phục danh tính → Guest session nếu cần → config. `updateControls()` còn khóa textarea khi `creating/loading`. Đã tái hiện bằng Chrome với độ trễ kiểm soát; chưa có số đo click LIVE.
- Config và GET/tạo session vốn đã gối nhau sau xác thực; lịch sử vốn đã tải song song. `await historyTask` cuối hàm kéo dài khởi tạo/timer, không chứng minh lịch sử đã chặn toàn bộ giao diện trước đây.
- Lần vào mới có thể tạo hội thoại ngay khi còn ở lựa chọn khảo sát. `loadSession()` xóa rồi khôi phục nháp sau await; chỉ mở khóa sớm sẽ gây ghi đè nội dung mới gõ.
- Các số 17–21 giây của POST chat cũ **không phải** thời gian mở trang, không dùng làm baseline nhiệm vụ này.

## Thay đổi

- Render ngay màn hình công khai hiện có; lựa chọn bỏ qua đã nhớ chỉ gợi ý mở composer trống. Không hiện tin nhắn/lịch sử cache trước xác thực backend. Bỏ qua khảo sát và gõ được ngay khi module thiết yếu tải xong.
- Cho nhập khi đang khởi tạo; nút gửi và `send()` vẫn chờ xác thực/config/session và gắn ngữ cảnh nghề, giữ quota/bảo mật server. Không tự gửi nội dung đã gõ sớm.
- Dùng revision bảo vệ sửa/xóa mới, giữ prompt nghề/nút khôi phục nháp cũ. Nháp chờ session lưu theo owner/entry/session, TTL 2 giờ, chỉ lưu/khôi phục sau phản hồi backend xác thực thành công. Nháp trước bước này chỉ giữ trong trang, không tự gán cho danh tính cache sau reload.
- Hoãn tạo hội thoại đến khi thực sự chọn chat/khảo sát hoặc có ngữ cảnh nghề. Giữ single-flight/con trỏ session thành công khi config lỗi; reload không tạo lại. History độc lập với timer khởi tạo. Không thêm request chat/AI tự động.
- Không đổi CSS, bố cục, nội dung/hiệu ứng. HTML chỉ thêm module đo click/đổi khóa cache script. API tư vấn, DeepSeek, DDGS, prompt/validator, Firebase client, schema, quota và thư viện nghề/truyện không đổi.
- `beeChatOpening.report()` có thời gian UI/composer/input/auth/config/session/history, tên nhóm request, HTTP, ID ngẫu nhiên; không UID/token/cookie/chat/URL query, không beacon/endpoint mới. Header tương quan không cấp quyền; log startup chỉ bật với Preview + `BEE_CHAT_STARTUP_TRACE=true`.

## Bằng chứng và giới hạn

- `bee-chat-opening-evidence.json`: số đo trước/sau Chrome headless 1440/390; Firebase/Member tổng hợp, PostgreSQL thật riêng tại loopback. Độ trễ chủ động: Firebase 900 ms, restore 300 ms, Guest 400 ms, config 500 ms, create 1500 ms, session GET 1100 ms, history 3000 ms. Một lượt mỗi ca, không phải thống kê hay tốc độ Vercel.
- Composer đã có sớm ở bản cũ nhưng vô hiệu hóa; đo riêng giao diện đầy đủ và nhập được. Baseline career-entry đổi actor tổng hợp mà chưa vô hiệu con trỏ bị GET 404 đã loại khỏi so sánh. Bản sau phải có `session_ready` và các request thành công mới được tính backend sẵn sàng.
- 19 Python tests PASS: quota/ownership PostgreSQL + trace; 2 Node tests PASS: nháp đúng owner/session, TTL, nháp rỗng/đầu vào lỗi.
- Browser PASS: chưa chọn không tạo session; Skip tạo một session, không gửi chat; Member mobile có 3 hội thoại tổng hợp tải sau ô nhập; bảo toàn nháp; config lỗi sau POST thành công/reload không tạo trùng; Back/Forward; đổi danh tính khi GET đang chờ không nhận dữ liệu riêng tư trả muộn.
- Hồi quy khảo sát/prompt nghề PASS: Guest/Member mới/cũ, nháp cũ, một fetch nghề, không auto-send, khảo sát đang dở → chat → reload → tiếp tục, đủ 5 câu, lựa chọn/ý kiến/sao/góp ý, reduced-motion/bố cục cũ. Provider tổng hợp chỉ ở fixture, loại khỏi deployment.
- Chưa thử điện thoại thật/mic thật/Google login LIVE. Touch tổng hợp ở harness nhóm nghề không tạo compatibility-click: BLOCKED, không coi là PASS thiết bị thật.
- Preview mới `dpl_3RvfKYFCHzKAEyST4Eqh9aKecguM`, https://khkt-lwivlsh5y-khkt3.vercel.app, READY; SHA nguồn `4e1e546b5a0ea66bf32145a87572317e08b15bf5`, 124/124 tệp đã đối chiếu, region `sin1`. Cùng project Vercel hiện có; xác minh hash môi trường/cấu hình/auth không đổi và Production vẫn `dpl_Ds3Acu6Tjy4z6BLfNRuVyfHnJZxh` / `963e49f69a2c5918729a79ad9a43ec02c440e07b`. Endpoint Preview yêu cầu Vercel Authentication (HTTP 302), vì thế UI/tốc độ trên deployment chưa được Codex trực tiếp xác nhận. Đang chờ người dùng mở đúng URL trong phiên có quyền để lấy report không gửi chat; chưa dùng kết quả local thay nghiệm thu Preview.

## Đo Preview không tiêu quota

Trong phiên Vercel được cấp quyền: mở Trang chủ đúng Preview → bấm Bee AI/Bắt đầu khám phá → nếu cần bỏ qua khảo sát → gõ thử, **chưa gửi**. Khi lịch sử tải xong, Console: `JSON.stringify(window.beeChatOpening.report())`. Không gửi Cookie/Authorization/HAR/storage. `from_click=true` xác nhận mốc click; `input_usable`, `session_ready`, `history_ready` là các mốc riêng. Ghép `opening_id` với startup log đúng deployment, không trộn Preview cũ.

Không push main/Production, không migration/reset. Receipt và SHA nguồn đã ghi riêng; giữ các mục LIVE chưa đo là BLOCKED.
