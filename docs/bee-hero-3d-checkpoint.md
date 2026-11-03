# Bee Hero 3D — 03/11/2026

## Nền và phạm vi

- Worktree `D:/ui-resources/bee-vtv-story-tabs-20261102`, nhánh `feat/bee-vtv-story-tabs-20261102`, nền `e32e17c2b3cde8e6ded9d9bc39b16ac65f679456`. Giữ các ghi chép chẩn đoán local và toàn bộ worktree cũ; không reset/clean/stash.
- Chỉ sửa runtime ở `index.html`, `public/index.html` (giống nhau), thêm `public/assets/hero-3d.css` và `public/assets/hero-3d.js`. CSS giới hạn `.home-premium`/Hero. Giữ nguyên phần copy/CTA/navbar, các section khác, dữ liệu nghề, trình phát, tab Video/Truyện, Chat, backend và cấu hình dịch vụ.
- Tái sử dụng wrapper entrance/float/tilt và pause theo videoID từ d5557d2/f0be84c; không tìm lại 200 video, không thay ba URL/thumbnail. Thêm thân, viền, mặt, kim, kính và halo riêng bằng CSS 3D; bỏ riêng hình la bàn phẳng cũ trong SVG, giữ nguyên hai path đường vàng và trang trí.
- Production đọc lại ở đầu nhiệm vụ: `5b5cceb0eea1707febcb499b44cf06e4212fe108`, deployment `dpl_9AnSnFSzZjnyNuF6vWvDYVk3wfwP`, khác mốc chẩn đoán cũ. Project thực tế `khkt3/khkt`, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`, không tạo/đổi project. GitHub main từ `ls-remote`: `775019cf70c52fc5090a2eeedf142ebbfe82f4bb`.

## Tương tác đã triển khai

- `perspective`/`preserve-3d`/`translateZ` tách thân–mặt–kim–kính. Con trỏ trong Hero điều khiển ±10° X/±13° Y, lớp đường vàng phản ứng ở 1/4 biên độ; rời vùng trở về. Chỉ dùng rAF khi có pointer event, không chạy vòng JS liên tục.
- Nút la bàn native: click/chạm/Enter/Space xoay kim một vòng rồi dừng; bấm nhanh không khởi động lại animation đang chạy. Có nhãn trợ năng và focus rõ.
- Float ba thẻ PC 16/20/13px, chu kỳ 5,4/6,2/5,8s; mobile 9/11/8px, lệch pha. Giữ góc −5/+4/−3°, hover thẳng 0°, translateZ 32px, scale 1.04. Chạm có trạng thái nhấn; không dựa vào hover.
- Nét đứt sáng chuyển động dọc đúng path vàng cũ; không nhận pointer events. Có nút tạm dừng/tiếp tục cho các chuyển động tự động.
- Khi mở video, thẻ đúng ID đứng yên; đóng hủy iframe và tiếp tục timeline. Reduced-motion tắt entrance/float/path/spin và tương tác nghiêng; không ép bật chuyển động. Có CSS fallback phẳng khi thiếu preserve-3d.
- Cache key mới `/assets/hero-3d.css?v=bee-space-1` và `.js?v=bee-space-1`; HTML, CSS và JS phải triển khai cùng bundle.

## Kiểm thử mới trên code cuối

Chrome headless Windows, viewport/touch mô phỏng, server FastAPI local cô lập không nạp dotenv/dịch vụ thật. Đây **không phải** bằng chứng UI của Preview/Production và không phải thiết bị thật.

| Chiều rộng | Float đo được thẻ 1/2/3 (px) | Bố cục/chạm hoặc hover/bàn phím/reduce |
|---|---|---|
| 320 | 8,99 / 10,99 / 8,00 | PASS |
| 360 | 9,00 / 10,99 / 7,98 | PASS |
| 390 | 8,99 / 10,99 / 7,99 | PASS |
| 412 | 9,00 / 10,99 / 7,99 | PASS |
| 1280 | 15,99 / 19,99 / 12,99 | PASS |
| 1440 | 15,98 / 19,98 / 13,00 | PASS |

- Mỗi width đo >6,2s, nhiều mẫu `getComputedStyle`, matrix3d, tọa độ, stroke-dashoffset; kiểm tra cả pause/resume và media preference đổi lúc chạy. Lần tải mới với reduce cũng PASS, tất cả thẻ hiện ngay. Không tràn ngang; AABB toàn thẻ không giao nhau/la bàn/chú thích/vùng bấm tại các mẫu idle, hover/touch và quét chuột desktop. Đã tăng khoảng hở sau khi phát hiện giao mép trong các bản thử, rồi chạy lại bộ cuối đủ sáu width.
- Kim quay thực trong các mẫu; Enter/Space và bấm liên tiếp PASS. PC matrix thay đổi theo con trỏ, rời Hero trở lại; hover có Z và scale 1.04. Chạm hai lần/cancel giữ thao tác bình thường. Nút tạm dừng/tiếp tục PASS.
- Hai video VTV1 LIVE từ trang local: `S2jMYvxqau4` và `N43JWY1-4BU`, đúng ID, player state1, đồng hồ tăng >1s, pause thẻ/đóng hủy iframe/resume PASS. VTV24 `STMVMqsehH8` là link nguồn đúng; **BLOCKED nhúng bởi nhà phát hành**, không thử vượt hạn chế. Không tự tải iframe khi vào trang.
- Video/Truyện: đổi nhanh, giữ lựa chọn/cảnh, reload và Back PASS. Python `tests/test_bee_brand.py`: 5 PASS +7 subtests (gồm 200 nghề/12 nhóm/200 video); Node chat21/stories2:11 PASS. Không chạy lại 200 video. 0 exception JS trong bộ Chrome.
- Bằng chứng số liệu: `docs/bee-hero-3d-qa.json`. Công cụ tái hiện: `tests/browser_hero_3d.py`, `tests/record_hero_3d.py` (phụ thuộc công cụ QA ngoài website).

## Ảnh và video

`docs/qa/hero-3d-20261103/`: ảnh PNG cả sáu width; MP4 PC1440 dài 7,83s và mobile390 dài 8,00s; ảnh kim ở giây4,5. Đây là frame Chrome screencast thật, mã hóa theo timestamp gốc, không tăng tốc hoặc dựng chuyển động giả. Agent đã xem ảnh toàn Hero và các frame0/2/4/4,5/6; thấy chiều sâu và kim đổi hướng, các thẻ lệch nhịp. Việc nghiệm thu trực quan của người dùng còn chờ; không coi xem frame là người dùng đã xem/duyệt clip.

Hash, độ dài và số frame trong `manifest.json`; footage mô phỏng local, không phải Preview/điện thoại thật. Docs/tests/artifacts không nằm trong deployment.

## Preview và giới hạn

- Runtime commit **`b72c1ac95a79d5ebf665dad787a5720fa0557a36`**. Preview **https://khkt-6838nslfw-khkt3.vercel.app/**, deployment **`dpl_Ggn63WgHm3fajnwGeqhrh8h7imze`**, READY/target Preview. Vercel source tree **113/113 file khớp SHA-1**, chỉ file đã commit; docs/tests/artifacts và secrets bị loại. Kế thừa cấu hình Preview đầy đủ từ `dpl_78rxTUurp4ty4w48t4kUQNY3Gfso`, không dùng env QA local. Receipt: `docs/bee-hero-3d-preview.json`.
- **Preview UI BLOCKED**: GET thật302; Chrome156.0.8078.80 trên Windows truy cập đúng URL mới và chuyển sang `https://vercel.com/login`, Hero count0. Không đọc được computed styles/motion của app trên Preview, không suy PASS từ local hoặc từ READY/source match. Giữ nguyên Authentication, không tạo bypass. Cần phiên Vercel có quyền để kiểm UI và người dùng duyệt trước giai đoạn D.
- Chưa kiểm thiết bị thật, Safari/Firefox, NVDA/VoiceOver hoặc browser thiếu CSS3D; fallback đã viết nhưng legacy runtime chưa kiểm. Không có ảnh/mã demo ChatGPT trong file đính kèm để đối chiếu pixel; thực hiện theo đặc tả chữ được cung cấp.
- AI/Firebase/Neon/quota/quyền hội thoại không đổi và không gọi LIVE lại trong nhiệm vụ Hero. Kiểm thử trạng thái Node dùng dữ liệu tổng hợp của test, không đưa vào sản phẩm. Giữ bằng chứng cũ của 200 video; không nâng thành PASS mới.
- **Dừng trước Production.** Chỉ thực hiện giai đoạn D khi Preview được kiểm và người dùng xác nhận duyệt. Không push/merge main, thay domain/env/database/API hoặc triển khai Production trong bước này.

### Hậu kiểm tạo Preview

Vercel API xác minh Production vẫn5b5cceb/9AnSnFSz, project/config/env/auth fingerprint không đổi. `git ls-remote` xác minh main vẫn775019c. Chưa push/merge main/deploy Production/migration/resetDB/quota. Commit receipt sau runtime chỉ thay docs; SHA nguồn triển khai vẫn b72c1ac. Các chẩn đoán local trước task giữ ngoài commit.
