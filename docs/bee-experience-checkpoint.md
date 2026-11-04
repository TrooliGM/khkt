# Bee — hiệu năng và giao diện, 04/11/2026

- Nguồn: worktree `D:/ui-resources/bee-hero-reference-20261103`, nhánh riêng `feat/bee-performance-ui-20261104`, nền `9180f69` (runtime Hero `910d4a2`). `origin/main` vẫn `775019c`; giữ nguyên các checkout/local khác. Production được đọc thực tế: `dpl_AW6BEFNsqsZ4FEeTdBZxDiqBrcji`, SHA `910d4a24269acebb9d15d134505242de2bcf4fce`.
- Yêu cầu mới thay cơ chế Quay về trong ô lưới Khám phá bằng điều hướng nhỏ phía trên. Không áp dụng thay đổi đó sang Truyện nghề. Giữ Hero 3D, dữ liệu200, nội dung AI/accordion, auth/quota8/quyền sở hữu; chỉ Preview, không main/Production.
- File yêu cầu đính kèm chỉ có văn bản, chưa có ảnh lỗi thực tế. Ảnh local trước sửa: trang Về dự án 320px không tái hiện chữ thành cột từng ký tự; chưa thể xác minh ảnh/phiên bản người dùng mô tả.

## Mốc hiệu năng

- Chrome Production, một Guest QA riêng qua luồng bình thường, không reset và không gửi AI ở lượt điều hướng: khung chat DOM hiện 13.405s, nút sẵn sàng19.073s tính từ navigation. Guest POST3.581s, configGET5.671s, lịch sửGET3.584s (song song config), tạoPOST5.554s. `Server-Timing` config báo2kết nối/2.712s connect/1.798s SQL; không cộng các số đo chồng nhau. Một mẫu, không phải p50 hay kết luận cold start.
- Xác minh mã: shell bị ẩn tới khi auth/config xong; request config không dùng lại kết nối trong phạm vi request. Sửa shell HTML hiển thị ngay với trạng thái kết nối và nút thử lại khi lỗi/chậm; dữ liệu và thao tác riêng vẫn đợi xác thực. Không dùng cache hội thoại công khai. Config tái sử dụng kết nối trong một request, vẫn transaction riêng, đóng sau response.
- Tìm nghề: snapshot query thay vì đọc input giữa các trang; hủy request cũ, chặn submit trùng cùng query đang tải, giữ thứ tự khi tải tối đa3trang song song. Cache chỉ catalog công khai60s/8query trong module; đổi breakpoint render lại dữ liệu hiện có, không tải lại.
- Giữ timeout AI100s, các request thường15s; không thay prompt/model/streaming. Bổ sung số đo `llm_completion` không ghi request/body/token. Backend hiện dùng JSON hoàn chỉnh (`stream:false`), không có first-token streaming để bảo toàn hay báo số đo giả.
- Trước/sau local cùng Chrome/harness có delay QA500ms config (Firebase Member stub không gọi auth/config nên delay đó không được thực thi): trước shell562–923ms, sau35ms ở lượt đầu; số liệu đủ3lượt và đánh giá cuối sẽ ghi sau kiểm tra giao diện. Đây là mô phỏng loopback, không chứng minh Neon/DeepSeek LIVE nhanh hơn.
- Kiểm thử mốc:6Python+7subtests và2Node PASS; Chrome trước/sau hiệu năng6width PASS/0exception. Các bài kiểm dùng dữ liệu tổng hợp, SQLite mới và stub tách trong tests/, không đưa demo vào sản phẩm, không migration/reset DB.

## Việc còn lại ở mốc này

Hoàn thiện giao diện Khám phá/chat/responsive; kiểm tra luồng tương tác, retry/giữ trạng thái; ảnh/clip trước-sau; kiểm thử và Preview. Phân tách các mốc PASS/FAIL/BLOCKED, không lấy local thay bằng chứng Preview. Chưa phát hành thay đổi này.

## Đối chiếu PDF và giữ phiên khi chuyển nhanh

- Đã đọc văn bản và xem toàn bộ11trang PDF `Bee_Bang_Chung_Loi_PC_Mobile.pdf`, SHA256 `9b61fece5051d253a45bbcb05af32953d0db55b4fba1dc3d726908f947f882e9`. Có10ảnh mobile, không có ảnh PC. PDF là bằng chứng UI, không dùng ảnh để suy thời gian chờ. Widget Zalo/nút nổi chưa xác minh nguồn nên giữ nguyên, không thêm/xóa.
- Ảnh06 là banner cam `.ai-banner` sau phần Về dự án, không phải `.about-visual`. Đã tái hiện đúng tại600px: khối copy rộng20.9px,640px rộng60.9px. Nguyên nhân flex row/min-width:0 tại khoảng576–991px, trong khi đổi thành cột chỉ bắt đầu575px. Đang sửa bằng trackgrid rõ ràng, không đổi màu/nội dung/CTA.
- Kiểm thử chuyển thật từ chat→home→HeroCTA ngay khi home mới có DOM (chưa chạy journey module) tái hiện việc bỏ mã hội thoại và tạo phiên mới. Sửa chat nhận lại hint hiện có của đúng owner sau xác thực; vẫn GET kiểm quyền tại server, không dùng hint làm quyền truy cập. Khởi tạo mới chủ động vẫn xóa hint như trước. Sau sửa cùng kịch bản giữ phiên/5câu khảo sát/bản nháp PASS.
- Chrome local đã PASS luồng nhóm/tìm kiếm/all200/resize0requestthêm, popup/Video-Truyện/scene reload, chat dài/toàn văn/kết luận/disclosure6width, retrycùngrequestid và mic tổng hợp;0exception. Phân tích LIVE không thử trong SQLite; chỉ kiểm trường hợp503/giữ câu trả lời/nút retry. Lượt thử đọc lại Guest QA Production không khôi phục được cookie nên dừng, không tạo danh tính thay thế/reset quota để đo AI. Chưa có số đo model/search/phân tích LIVE trước-sau.
