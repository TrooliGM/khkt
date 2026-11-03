# Bee — chuyển động thật cho ba video Hero, 03/11/2026

## Nền và nguyên nhân đã kiểm chứng

- Worktree `D:/ui-resources/bee-vtv-story-tabs-20261102`, nhánh `feat/bee-vtv-story-tabs-20261102`, HEAD đầu `3451e5245d0844d3c816eda3ea3bc4f23868fb4f`, sạch. Giữ các commit51c43eb/ea8d53c/5b5cceb và toàn bộ công việc trước.
- Bản trước chỉ có rotate và transition hover/focus/press, không có keyframes idle. Đã tái hiện ở390/1440px bằng nhiều mẫu browser: cả ba thẻ dịch chuyển0px trong hơn0,8giây sau khi stylesheet tải xong; không có lớp float. Đây không phải lỗi CSS bị JavaScript xóa.
- `home-premium.css` tắt animation ở lớp Hero cha, không tự tạo animation ở thẻ con; quy tắc `animation:none!important` toàn homepage chỉ nằm trong reduced-motion. Tôn trọng quy tắc đó, không dùng!important để ép chạy.

## Thay đổi

- Ba lớp độc lập: `.hero-vtv-slot` giữ vị trí và fade-in/nâng4px trong620ms, lệch0/120/240ms; `.hero-vtv-float` trôi đều; nút/link bên trong giữ rotate−5/+4/−3°, hover/focus/chạm hiện có. Không thư viện mới và không dùng chung transform cho các chuyển động.
- Float đi từ vị trí nền xuống4/5/3px rồi trở lên, chu kỳ4,8/5,4/6giây, pha0/−1,8/−3,2giây; ease-in-out. Chọn hướng khởi đầu để không giao nhãn/la bàn; **tọa độ và kích thước nền của cả ba thẻ ở đủ6viewport giống5b5cceb**, không cần dịch bố cục.
- PC hover về0°, nâng4px/tăng bóng; hover và focus bàn phím giữ nguyên pha float khi dừng. Rời hover/focus tiếp tục từ pha đã dừng, không restart hoặc nhảy. Mobile tự trôi và có phản hồi nhấn1px; dùng pointer feedback hiện có, touchcancel/nhấn nhanh không để kẹt trạng thái.
- `home-vtv.js` chỉ bổ sung thuộc tính `data-video-active` cho slot đúng video khi hộp phát mở, kể cả gọi từ section VTV có sẵn; pause cả khi đang tải và đang phát. Đóng hộp xóa thuộc tính và hủy player như cũ. Focus bàn phím được trả lại nút mở; float tiếp tục khi rời focus. Các thẻ khác tiếp tục chuyển động.
- Reduced-motion: không chạy keyframes, tất cả hiện đầy đủ ngay, giữ góc và không dịch chuyển; đã kiểm cả lần mở trang với reduce sẵn và chuyển thiết lập lúc đang chạy.
- HTML root/public đồng bộ, đổi cache key CSS/JS. Giữ nguyên từng nút gốc: tên/aria/thumbnail/URL/ID; SVG, nội dung Hero trái, section/hộp thoại, Video/Truyện/Chat và hệ thống không đổi.

## Bằng chứng theo thời gian — local, không chỉ ảnh

Chrome desktop/mobile mô phỏng, không fixture sản phẩm, không điện thoại thật. Mỗi viewport đo liên tục hơn6,2giây, đọc transform matrix lớp float, góc của nút và bounding box thực tế; kiểm biên hình học ở từng mẫu và cả khi xuất hiện/tương tác.

| Viewport | Biên độ đo thẻ1 /2 /3, px | Kết quả |
|---|---|---|
|320|3,999 /4,995 /2,999|PASS|
|360|3,999 /4,995 /2,999|PASS|
|390|3,996 /4,998 /2,997|PASS|
|412|3,999 /4,995 /2,999|PASS|
|1280|3,999 /4,995 /2,998|PASS|
|1440|3,999 /4,995 /2,999|PASS|

Ví dụ390px, giá trị translateY thực của ba lớp float: t0ms `[1,3456;4,9942;2,0570]`, t1727,6ms `[3,8755;1,1586;0,0064]`, t3447,3ms `[0,2057;0,9528;1,7005]`, t6311,6ms `[3,9907;3,6179;1,5287]`. Tọa độ y thẻ1 tương ứng44,8695→47,3994→43,7296→47,5146px; góc luôn−5°. Có mẫu opacity/translateY entrance cho thấy ba thẻ xuất hiện lệch nhau, không chỉ kiểm tên animation.

- Cả6viewport: hover hoặc chạm/hủy3lần mỗi thẻ, resume, focus bàn phím, reduce, không tràn/chồng/che mặt la bàn/dấu tích/nhãn/chú thích PASS;0JSexceptions. Reduced-motion có0px dịch chuyển, không keyframes đang chạy.
- Hai nhúng VTV1 LIVE mới PASS: `S2jMYvxqau4` state1/đúngID/clock1,142→2,311s; `N43JWY1-4BU` state1/đúngID/clock1,123→2,282s. Mỗi lần phát đo8mẫu: float và tọa độ y thẻ đang phát đều biến thiên0,000000px; hai thẻ khác vẫn trôi. Đóng X hủy iframe và rời focus: biên độ phục hồi1,42228px /0,81764px trong đoạn đo ngắn. Không xem toàn bộ nội dung hoặc phát lại200video.
- VTV24 `STMVMqsehH8` vẫn thumbnail/link YouTube chính thức cùng tab. Source-link PASS; nhúng **BLOCKED_BY_PUBLISHER_NOT_RETRIED**, không thay nguồn hoặc vượt hạn chế.
- Hồi quy local sáu viewport: section VTV3cộtPC/1cộtmobile, tab/keyboard/đổi nhanh/cảnh/lựa chọn/reload/BackForward PASS. Python5/5, Node11/11, JS syntax và diff-check PASS. Không sửa Truyện/Chat hoặc backend/API/auth/database/quota.
- Bằng chứng đã lưu: `docs/bee-hero-motion-qa.json`; raw đầy đủ `artifacts/hero-motion-qa.json`, trước sửa `artifacts/hero-motion-before.json`. Ảnh local390/1440: `artifacts/hero-motion-390.png`, `artifacts/hero-motion-1440.png`; ảnh chỉ minh họa, bằng chứng chuyển động là chuỗi số đo.
- Chưa điện thoại thật, Google/Member/Neon/DeepSeek LIVE mới. Preview mới chưa được tạo ở mốc local này; kết quả local không được ghi thành PASS giao diện Preview. Chỉ được commit nhánh hiện tại/tạo Preview; không push main/Production/env/database.

## Preview đã tạo và đối chiếu — 03/11/2026

- Source **`d5557d2419a8dcffe58c1370e90708d13ad934bb`**, gitDirty0. Runtime chỉ `index.html`, `public/index.html`, `public/assets/home-vtv.css`, `public/assets/home-vtv.js`; hai bài browser test và tài liệu liên quan commit cùng nhiệm vụ. Các file hiệu ứng cũ/nguồn/player/Truyện/Chat/backend không đổi.
- **https://khkt-c7d1zfk7s-khkt3.vercel.app**, deployment **`dpl_78rxTUurp4ty4w48t4kUQNY3Gfso`**, **READY**, targetnull/Preview, đúng project hiện có **khkt3/khkt**, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`. CLI dry đúng worktree sạch; source Vercel **111/111file SHA-1 khớp** file đã upload, không có env/artifacts/tests/docs/secrets.
- Kế thừa cấu hình Preview đầy đủ từ `dpl_AB2hXUwnmhsT4mQQKEzFZURQkfrW`. Project/env/auth fingerprint trước/sau giống nhau. Production vẫn `dpl_7vghFyBNZTqNyDLsGMaZ8N71S693`, SHA ea8d53c; không đổi domain/config/database, không deploy Production hoặc push/merge main.
- URL trả **302 sang Vercel Authentication**. Kiểm chuyển động trực tiếp trên Preview **BLOCKED** nếu chưa đăng nhập tài khoản có quyền project; không tạo bypass/tắt bảo vệ. READY/sourcehash không phải bằng chứng animation đã được quan sát trên Preview.
- Bằng chứng thực thi là đo Chrome **local** sáu viewport, có mẫu opacity/transform/bounding-box trước/sau và pause/resume cùng hai video LIVE. Không đổi nhãn thành điện thoại thật, kiểm Preview hoặc AI/auth/database LIVE. Receipt `docs/bee-hero-motion-preview.json`; tài liệu hậu kiểm commit riêng, không redeploy docs-only.
