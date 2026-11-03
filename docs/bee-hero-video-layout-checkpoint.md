# Bee — khung video Hero lớn hơn, 03/11/2026

## Phạm vi đã hoàn thành ở local

- Tiếp tục worktree `D:/ui-resources/bee-vtv-story-tabs-20261102`, nhánh `feat/bee-vtv-story-tabs-20261102`, HEAD ban đầu `08ea7df`. Worktree sạch khi bắt đầu; không reset/clean/stash hoặc thay worktree cũ. Kế thừa bản VTV/tab `ea8d53c` và hiệu ứng `51c43eb`, không làm lại chức năng.
- Chỉ đổi HTML ba khung Hero và CSS Hero trong `public/assets/home-vtv.css`. Thumbnail thật 16:9 chiếm phần lớn thẻ; Play tròn 44px; nguồn 11px, tên 14px/20px, hai dòng không cắt chữ. Tên ngắn theo yêu cầu: Hướng nghiệp học sinh / Ngành Công tác xã hội / Giám sát hàng hóa thông minh. Tên gốc đầy đủ vẫn ở aria-label/title, hộp thoại và section hiện có.
- Giữ góc −5° / +4° / −3°, hover/focus PC về 0° và nâng 4px; chạm giữ góc, phản hồi 1px; reduced-motion giữ góc và không dịch chuyển. Không sửa hai file hiệu ứng gốc `home-premium.css`/`interaction-motion.js`.
- Mảng cam được xác định là vòng tròn dấu tích `#ef7356` ở nhóm SVG `translate(106 377)`, chi tiết trang trí có sẵn. Không xóa SVG; chỉnh vị trí/chiều cao để dấu tích, toàn bộ mặt la bàn, nhãn đầu và chú thích đều không bị thẻ che, kể cả hover/focus. Giữ đường vàng/nét đứt/nền chấm/ngôi sao và nội dung Hero bên trái; không thêm section.

## Kích thước và vị trí

Tọa độ CSS `(x,y; rộng×cao)` tính từ góc trên trái vùng minh họa, chưa tính góc xoay; số đo làm tròn px. Thứ tự: trên trái / bên phải / dưới trái.

| Viewport | Trước, ea8d53c | Sau | Chiều cao minh họa trước → sau |
|---|---|---|---|
| 320 | (10,49;203×63) / (66,263;204×63) / (12,348;176×63) | (18,52;176×175) / (86,410;176×175) / (18,635;176×175) | 464 → 900 |
| 360 | (10,49;203×63) / (106,263;204×63) / (12,348;176×63) | (18,52;187×181) / (115,410;187×181) / (18,635;187×181) | 464 → 900 |
| 390 | (10,49;203×63) / (136,263;204×63) / (12,348;176×63) | (18,52;203×190) / (129,410;203×190) / (18,635;203×190) | 464 → 900 |
| 412 | (10,49;203×63) / (158,263;204×63) / (12,348;176×63) | (18,52;214×196) / (140,410;214×196) / (18,635;214×196) | 464 → 900 |
| 1280 | (12,74;247×73) / (298,185;248×73) / (24,362;217×73) | (20,20;230×205) / (308,430;230×205) / (28,489;230×205) | 480 → 720 |
| 1440 | (12,74;247×73) / (336,185;248×73) / (24,362;217×73) | (20,20;240×211) / (336,430;240×211) / (28,483;240×211) | 480 → 720 |

Thumbnail trước 60×34 mobile / 70×39 PC; sau 158×89 đến196×110 mobile và212×119 /222×125 PC. Giữ cấu trúc Hero hai cột ở PC, tăng chiều cao minh họa trên điện thoại để cả ba khung lớn và la bàn có khoảng riêng, không ép tọa độ PC vào320px.

## Nguồn và phát video

1. [Hướng nghiệp học sinh — VTV24](https://www.youtube.com/watch?v=STMVMqsehH8): kênh VTV24, ảnh thật giữ nguyên. Chỉ liên kết cùng tab tới nguồn chính thức; nguồn cấm nhúng, không thử vượt hoặc ghi PASS phát nhúng.
2. [Ngành Công tác xã hội — VTV1](https://www.youtube.com/watch?v=S2jMYvxqau4): chương trình VTV1, kênh đăng Viện Đào tạo Y học Dự phòng & Y tế Công cộng. LIVE mới từ Hero: state1, đúng ID, clock1.003→2.512s, ảnh mẫu20s. Đóng X hủy iframe/dừng phát PASS.
3. [Giám sát hàng hóa thông minh — VTV1](https://www.youtube.com/watch?v=N43JWY1-4BU): chương trình VTV1, kênh đăng Hải quan Việt Nam. LIVE mới từ Hero: state1, đúng ID, clock1.098→2.604s, ảnh mẫu20s. Đóng X hủy iframe/dừng phát PASS.

Không khẳng định hai kênh đăng lại là kênh chính thức VTV. Giữ nguyên ID/URL/thumbnail/module nguồn/trình phát; không tải iframe hoặc YouTube API trước tương tác, không tự phát lúc mở trang. Không tìm hay phát lại200video.

## Kiểm thử và giới hạn

- Chrome mô phỏng320/360/390/412/1280/1440 PASS: ảnh thật, tỷ lệ16:9, Play44px, tiêu đề hiện đủ trong hai dòng, đúng góc; bounding box cả ba thẻ không giao nhau, không che mặt la bàn/dấu tích/nhãn/chú thích, không vượt Hero hoặc tràn ngang. Hover/focus từng thẻ, chạm/hủy nhanh3lần từng thẻ, reduced-motion PASS. 0lỗi JavaScript.
- Cùng lượt kiểm thử: section VTV hiện có vẫn3cộtPC/1cộtmobile, tab Video/Truyện có bàn phím/đổi nhanh, cảnh/lựa chọn/feedback giữ nguyên khi reload và Back/Forward PASS. Không sửa các file truyện.
- Python `test_bee_brand.py`:5/5 PASS; Node `chat21.test.mjs` và `stories2.test.mjs`:11/11 PASS. So sánh phạm vi: phần HTML ngoài Hero/khóa cache và CSS section/hộp thoại không đổi; backend/AI/auth/Neon/API/quota/dữ liệu và cấu hình không đổi.
- Bằng chứng: `docs/bee-hero-video-layout-qa.json`; ảnh Chrome local `artifacts/vtv-hero-large-390.png`, `artifacts/vtv-hero-large-1440.png`. Đây là kiểm thử mô phỏng, không điện thoại thật. Google/Member/Neon/DeepSeek LIVE không kiểm mới; không dùng dữ liệu học sinh.
- Preview mới chưa tạo ở mốc local này; sẽ ghi receipt riêng sau commit nguồn. Không coi kết quả local là kiểm UI trên Preview. Không push/merge main hoặc deploy Production.

## Mốc bảo toàn triển khai

API đọc mới xác nhận project hiện có là `khkt3/khkt`, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`. Production được quan sát lúc chuẩn bị Preview là `dpl_7vghFyBNZTqNyDLsGMaZ8N71S693`, source `ea8d53cda15c986ab6da08a46feb357af9182f71`; khác mốc Production trong báo cáo trước, không do nhiệm vụ này phát hành. Chỉ kế thừa cấu hình Preview đầy đủ từ deployment Preview `dpl_6hz6daDLjZ4xc861jycrVCtdvjyG`, không lấy database/binding Production. Vercel CLI làm mới phiên xác thực đã có; không đổi bảo vệ hoặc biến môi trường.

## Preview đã xác minh — 03/11/2026

- Commit nguồn **`5b5cceb0eea1707febcb499b44cf06e4212fe108`**, gitDirty0, gồm ba file runtime `index.html`, `public/index.html`, `public/assets/home-vtv.css` và kiểm thử/tài liệu liên quan. Không sửa lại commit51c43eb hoặc nguồn/trình phát/tab/200nghề.
- Preview **https://khkt-b9hgs7c9l-khkt3.vercel.app**, deployment **`dpl_AB2hXUwnmhsT4mQQKEzFZURQkfrW`**, **READY**, targetnull/Preview, đúng project/SHA. CLI dry đúng worktree,111file committed; cây source Vercel **111/111SHA-1 khớp** dữ liệu tải lên. Không tải env/artifacts/test/docs hoặc thông tin bí mật.
- Project/env/auth fingerprint trước/sau bằng nhau; Production vẫn `dpl_7vghFyBNZTqNyDLsGMaZ8N71S693`/ea8d53c, không do lượt này phát hành. Không push/merge main, đổi domain/config/database hoặc deploy Production.
- **BLOCKED kiểm UI trực tiếp Preview**: URL trả302 sang Vercel Authentication hiện có. Không tạo bypass hoặc tắt bảo vệ. Người xem cần đăng nhập Vercel bằng tài khoản có quyền project. READY/sourcehash không được ghi thành PASS giao diện Preview.
- Ảnh390px/1440px là Chrome local mô phỏng. Hai nhúng VTV1 LIVE mới PASS ở local, VTV24 chỉ link nguồn; nhúng bị chủ video chặn vẫn BLOCKED, không thử vượt. Chưa điện thoại thật hoặc Google/Member/Neon/DeepSeek LIVE mới.
- Receipt `docs/bee-hero-video-preview.json`. Tài liệu hậu kiểm commit riêng; không deploy lại chỉ vì tài liệu, SHA runtime luôn là5b5cceb ở trên.
