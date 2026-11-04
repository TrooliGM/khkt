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

## Giao diện và kiểm thử cuối

- Commit hiệu năng: `7fc2726`; sửa giữ phiên khi chuyển nhanh: `40c07fc`. UI dùng lưới nhóm gọn, icon/tên/count phân cấp, hover/focus/press nhẹ. Quay về nhỏ phía trên, giữ tên nhóm và số nghề. Skeleton chỉ nằm trong vùng nghề đang tải, một nhãn trạng thái; hủy/timeout 15s và kết thúc loading khi có dữ liệu. Truyện nghề giữ thiết kế hiện có.
- Chat: welcome/card gọn, toàn văn và heading phẳng, chỉ tạo độ sâu trên panel/nút/thẻ gợi ý. Giữ nguyên logic accordion. CSS chat nạp từ HTML để tránh đổi bố cục muộn; module không chèn link CSS trùng. Giữ cơ chế visualViewport cho ô nhập. Đã thử viewport cao 500px như mô phỏng hình học bàn phím, chưa phải bàn phím thật.
- Banner cam chuyển Grid: vùng chữ tại 600px từ 20.9px lên 488px; tại 640px từ 60.9px lên 528px. PASS 320/360/390/412/576/600/640/760/768/1280/1440px, không tràn ngang. Hero markup/CSS/JS/nguồn VTV và catalog video giữ hash như nền; không phát lại 200 video.
- Chrome 157.0.8103.38 trên Windows: nhóm/Quay về/thứ tự, Enter/focus, touch, thao tác nhanh/tìm kiếm, đủ 200 nghề, resize không thêm request, popup/Video-Truyện/scene reload, chat dài/toàn văn/kết luận, disclosure không nhảy vị trí, khảo sát 5 câu/nháp/reload/chuyển home, retry cùng request ID, mic tổng hợp, boot failure/retry đều PASS; 0 exception. 12 Python + 7 subtests và 13 Node PASS.

| Đo local cùng 3 lượt, config giả lập chờ 500ms | Trước, trung vị | Sau, trung vị | Kết luận |
|---|---:|---:|---|
| Khung chat hiện trong DOM | 571.0ms | 31.6ms | Hiện sớm hơn trong kịch bản này |
| Điều khiển sẵn sàng | 571.1ms | 575.4ms | Chưa chứng minh nhanh hơn |
| Tạo phiên tới UI sẵn sàng | 164.7ms | 171.2ms | Có polling 150ms, không kết luận tăng/giảm tốc |

Firebase là stub nên không gọi auth/config; delay cấu hình chỉ thực thi trên AI config. Đây không phải số đo Neon/DeepSeek LIVE. Request Production trước sửa, riêng từng bước: Guest 3.581s; config 5.671s; history 3.584s (song song config); tạo phiên 5.554s. Config Server-Timing có 2 kết nối, connect 2.712s, SQL 1.798s. Không cộng các đoạn lồng/chồng nhau. Cold start, first token, DDGS, model và phân tích LIVE trước/sau còn chưa xác minh. Backend gốc trả JSON hoàn chỉnh, không có first-token streaming để báo số giả.

54 ảnh/clip tại `docs/qa/bee-experience-20261104/`, có manifest hash. Bốn clip thực tế dài 8.00/8.23/8.30/8.26 giây từ Chrome compositor, giữ timestamp giữa các frame. Đã xem frame đối chiếu banner, nhóm, disclosure và ô nhập. Đây là QA mô phỏng, chưa phải nghiệm thu của người dùng hay thiết bị thật. Chi tiết: `docs/bee-experience-qa.json`.

Tiếp theo: commit giao diện và tạo Preview; đối chiếu source, Production và fingerprints project/env/auth. Nếu Vercel Authentication chặn, ghi BLOCKED riêng; không dùng local PASS thay cho Preview.


## Preview đã tạo — không phát hành Production

- URL: https://khkt-3onk6pieq-khkt3.vercel.app/
- Deployment: `dpl_GUHDwJUF2fEZPQhVqyqfBCeo2R5U`, READY, target null.
- Runtime SHA: `395e9fcdd54407fcce1be43fcc1fca8c75289c1a`, nhánh `feat/bee-performance-ui-20261104`, gitDirty0, 116/116 file source khớp.
- Project thực tế: `khkt3/khkt`, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489` (giữ project cũ đã đổi tên, không tạo project). Kế thừa Preview đầy đủ `dpl_8Kc2rgx6YijmC8zLac4ALnBPeDWY`, không dùng môi trường QA/SQLite/demo để deploy.
- URL thật HTTP302; Chrome157 chuyển tới `https://vercel.com/login`, không có Hero trong DOM. **Preview UI BLOCKED**, không coi READY/source hash hoặc local PASS là nghiệm thu Preview. Không bật bypass/tắt Authentication.
- Production vẫn `dpl_AW6BEFNsqsZ4FEeTdBZxDiqBrcji` / `910d4a24269acebb9d15d134505242de2bcf4fce`; origin/main vẫn `775019cf70c52fc5090a2eeedf142ebbfe82f4bb`. Fingerprints project/env/auth không đổi. Không push/merge main hoặc deploy Production.
- Chưa có số đo LIVE sau sửa cho DeepSeek/DDGS/phân tích 5 câu. Không khẳng định giảm thời gian mô hình hay hoàn thành kiểm tra LIVE. Thiết bị/mic/OS keyboard thật và Google/Member LIVE mới chưa kiểm. Kế thừa bằng chứng video cũ, không phát lại200.
- Một Guest QA riêng qua luồng Production bình thường tạo một hội thoại tạm để đo; không gửi câu hỏi AI tại Production, không thay danh tính/reset quota. Các câu trả lời/AI/mic tổng hợp chỉ dùng trong tests/, không đưa lên website.
- Receipt: `docs/bee-experience-preview.json`. Commit hậu kiểm tài liệu sau runtime không được coi là SHA đang chạy.

## Các file runtime đã sửa

- `app.py`: reuse kết nối trong config request; giữ API và transaction/quyền hiện có.
- `deepseek_client.py`: chỉ thêm thời gian `llm_completion`, không đổi payload/model/prompt.
- `chat.html`, `public/chat.html`: shell kết nối sớm, trạng thái lỗi/retry và CSS nạp sớm.
- `index.html`, `public/index.html`: link CSS mới và phiên bản module nghề; Hero markup nguyên vẹn.
- `public/assets/chat.js`: trạng thái khởi tạo, timeout request thường và khôi phục hội thoại khi chuyển nhanh.
- `public/assets/career-library.js`: snapshot/hủy/tải nghề, back nhỏ, focus và trạng thái tải.
- `public/assets/career-results.js`: tải tối đa3trang đồng thời, giữ thứ tự, cache catalog công khai có giới hạn.
- `public/assets/bee-experience.css`: giao diện Khám phá/chat và responsive About/banner cam, không CSS Hero.
- `public/assets/mobile-career-grid.js`: tùy chọn compactBack/loadingLabel; Truyện dùng mặc định cũ.
- `public/assets/mobile-chat.js`, `public/assets/interaction-motion.js`: tránh chèn link CSS đã có; logic accordion/animation không đổi.

Các file tests/, checkpoint, bộ nhớ/quyết định, receipt và54ảnh/clip chỉ phục vụ QA/tài liệu; đã xác minh loại khỏi deployment.
