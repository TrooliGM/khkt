# Bee — chuyển động dễ nhận biết hơn, 03/11/2026

## Xác minh trước khi sửa

- Worktree `D:/ui-resources/bee-vtv-story-tabs-20261102`, nhánh `feat/bee-vtv-story-tabs-20261102`, HEAD đầu `2e47d90e4e097a59a9c315341c8b1103805a7abf`, sạch; kế thừa runtime d5557d2. Không reset/clean/stash hoặc sửa worktree khác.
- Preview trước `dpl_78rxTUurp4ty4w48t4kUQNY3Gfso`, https://khkt-c7d1zfk7s-khkt3.vercel.app, READY/SHA d5557d2, cùng project hiện có `khkt3/khkt`. URL302 cần Vercel Authentication; không coi metadata là đã quan sát UI trên Preview.
- Production vẫn `dpl_7vghFyBNZTqNyDLsGMaZ8N71S693`, SHA ea8d53c. CSS thật `/assets/home-vtv.css?v=1` trả200, **khớp byte với commit Production** và không có keyframes idle. `x-vercel-cache:HIT`, `max-age=0,must-revalidate`; không có bằng chứng trả nhầm stylesheet của deployment. Không thể kỳ vọng thấy motion d5557d2 trên domain Production chưa phát hành bản đó.
- d5557d2 có chuyển động thật nhưng chỉ3–5px/4,8–6s, không dao động góc/bóng; dịch chuyển nhỏ so với thẻ cao175–211px/vùng minh họa720–900px. Entrance kết thúc sau khoảng1giây nên người xem sau khi tải không thấy lại. Đã quay bản trước để đối chiếu.
- Chrome QA mặc định báo `prefers-reduced-motion:reduce=true`; đây là trạng thái môi trường QA, không suy luận thiết lập trên máy người dùng. Clip bình thường dùng giả lập no-preference; reduce được kiểm riêng và giữ tắt animation, không ép thay lựa chọn của người dùng.

## Bản sửa

- Giữ nguyên toàn bộ HTML Hero, vị trí/kích thước thẻ và nội dung. HTML chỉ đổi cache key CSS thành `hero-depth-1`; root/public đồng bộ. Runtime chỉ `index.html`, `public/index.html`, `public/assets/home-vtv.css`; JS pause/player/URL/thumbnail/nội dung không đổi.
- Entrance780ms, lệch0/150/300ms, opacity0→1, scale0,96→1; hướng lần lượt từ trái-dưới `(−10,+6)`, phải-trên `(+10,−6)`, dưới hơi lệch trái `(−4,+10)`px. Dùng lớp slot đã có, không làm lại Hero.
- PC float10/12/9px, chu kỳ4,8/5,4/6s, pha0/−1,8/−3,2s; góc dao động quanh−5/+4/−3° khoảng±1°. Mobile nhẹ hơn8/9/7px và±0,6°. Trôi xuống rồi trở lên theo ease-in-out, không xoay vòng. Bóng drop-shadow đổi rất nhẹ theo nhịp.
- Góc dùng custom property kiểu angle `--bee-hero-rock` nội suy trên lớp float; thẻ tính base+rock. Hover/focus PC bỏ rock, về0°, nâng8px, scale1,04 và tăng bóng; mobile focus nâng3px/scale1,01, chạm scale0,985/nâng1px. Timeline pause/resume giữ nguyên pha, không restart.
- Dừng float/góc/bóng của đúng video trong toàn thời gian hộp phát mở; các thẻ khác vẫn trôi. Đóng hủy iframe và rời focus cho chuyển động tiếp tục. VTV24 vẫn link nguồn, không thử nhúng/vượt hạn chế.
- Reduce: tắt entrance/float/rock/bóng động và scale/translate tương tác không thiết yếu, giữ góc nền và thẻ hiện đầy đủ. Không framework, thư viện animation hoặc dependency website mới.

## Bằng chứng video và xem bằng mắt

Clip là **khung hình compositor Chrome thực tế**, không dựng ảnh từ số đo. Mỗi clip khoảng8s (giải mã7,93–8,00s), H.264/30fps, thời gian theo timestamp capture, không tăng/giảm tốc. PC1440×1000/mobile mô phỏng390×1000 để thấy đủ ba thẻ; không thiết bị thật. Bản cuối ghi khoảng30fps nguồn và đã chờ trang/cuộn ổn định; sửa lỗi cuộn của bản ghi thử, không sửa scroll của sản phẩm.

- [PC bản mới](qa/hero-depth-20261103/after-pc-1440.mp4) · [PC d5557d2](qa/hero-depth-20261103/before-pc-1440.mp4) · [PC xuất hiện](qa/hero-depth-20261103/entrance-pc-1440.mp4).
- [Mobile bản mới](qa/hero-depth-20261103/after-mobile-390.mp4) · [Mobile d5557d2](qa/hero-depth-20261103/before-mobile-390.mp4) · [Mobile xuất hiện](qa/hero-depth-20261103/entrance-mobile-390.mp4).
- Đã kiểm bằng mắt các khung hình0/2/4/6s trích từ clip: mép/góc thẻ đổi rõ hơn bản cũ, bóng thay nhẹ, mặt la bàn/nội dung nền đứng yên và chữ vẫn đọc được. Mobile đã tăng từ bản thử6/8/6 lên8/9/7 sau đối chiếu. Đây là đánh giá qua chuỗi khung hình của agent; chưa có người dùng nghiệm thu playback hoặc kiểm điện thoại thật.
- Ảnh thời điểm ở `artifacts/hero-depth-after-{390,1440}-t{0,2,4,6}.png`; manifest SHA-256 video được lưu cùng thư mục clip. Clip/bằng chứng nằm trong docs, bị `.vercelignore` loại khỏi website; không đưa footage/demo vào sản phẩm.
- Công cụ ghi hình riêng: `tests/record_hero_depth.py`, package imageio-ffmpeg0.6.0 chỉ cài trong `artifacts/qa-recording-tools`, không thêm requirements website. Chạy lại bằng `python -m pip install --target artifacts/qa-recording-tools --no-deps imageio-ffmpeg==0.6.0`, rồi `python tests/record_hero_depth.py after` với server QA local cô lập. Dùng Chrome CDP screencast/FFmpeg để mã hóa footage thật, không thư viện animation.

## Kiểm thử local

- `tests/browser_hero_depth.py`: PASS320/360/390/412/1280/1440px, đo nhiều thời điểm/opacity/translate/scale/angle/shadow và vị trí thật, biên độ PC gần10/12/9, mobile gần8/9/7. Hover/chạm-hủy nhanh/focus/paused-video/resume/reduce cả lần tải mới và khi đổi thiết lập PASS;0JSexceptions.
- Kiểm va chạm dùng tứ giác thẻ sau rotate/scale và separating-axis với thẻ khác, cả mặt la bàn và hộp bao chi tiết trang trí; kiểm toàn bộ đỉnh trong Hero/không tràn trang. Không dùng hộp bao xoay để kết luận nhầm chồng lấn. Sai số dựng quad so với bounding box DOM dưới0,001px. Tất cả mẫu entrance/idle/tương tác đều clear.
- Hai VTV1 LIVE mới đúngID/state1/clock tăng; trong lúc phát thẻ tương ứng có biến thiên tọa độ và góc bằng0, thẻ khác tiếp tục; đóng X hủy frame/resume PASS. VTV24 SOURCE_LINK_PASS, nhúng vẫn **BLOCKED_BY_PUBLISHER_NOT_RETRIED**. Không phát lại200video.
- `browser_vtv_tabs.py --layout-only`: sáu viewport PASS; kiểm Hero tĩnh bằng reduce riêng, phần motion chuyển sang suite chuyên biệt; section VTV/tabs/keyboard/cảnh/lựa chọn/reload/BackForward giữ nguyên. Python5/5, Node11/11, diff-check PASS. Không sửa Truyện/Chat/backend/Firebase/Neon/API/quota/dữ liệu.
- Bằng chứng số và metadata clip: `docs/bee-hero-depth-qa.json`; raw `artifacts/hero-depth-qa.json`. Native reduced-motion là true nhưng clip và kiểm bình thường dùng media emulation no-preference, không phải ép CSS của sản phẩm.
- Chưa kiểm điện thoại thật, AI/auth/database LIVE mới. Preview mới sẽ được ghi nhận sau commit nguồn; không gọi local PASS là Preview UI PASS. Không push/merge main, deploy Production hoặc đổi môi trường/domain/database.

## Preview đã xác minh — 03/11/2026

- Commit nguồn **`f0be84cfa1bf010884885c858d4db8f4410bb536`**, hậu duệ d5557d2, worktree sạch khi đóng gói/gitDirty0. Clip và tài liệu đã commit cùng nhiệm vụ, không thuộc gói website.
- **https://khkt-b4fwukzad-khkt3.vercel.app**, deployment **`dpl_3aUTThz9PR5gYZCwnzk32nREDwZe`**, **READY**, targetnull/Preview, project hiện có **khkt3/khkt**, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`. Dry xác nhận đúng worktree, chỉ111filecommitted; source Vercel **111/111file SHA-1 khớp** upload. Không chứa docs/clip/artifacts/tools/test hoặc thông tin bí mật.
- Kế thừa cấu hình Preview đầy đủ từ `dpl_78rxTUurp4ty4w48t4kUQNY3Gfso`. Env/project/auth fingerprint trước/sau bằng nhau; Production vẫn **`dpl_7vghFyBNZTqNyDLsGMaZ8N71S693` / ea8d53c**, domain chính giữ nguyên. Không push/merge main, phát hành Production hoặc đổi database/API/env.
- URL Preview trả302 sang Vercel Authentication. **Kiểm trực tiếp UI/animation trên Preview BLOCKED** cho phiên chưa có quyền; không tạo bypass hoặc thay bảo vệ. Người dùng cần đăng nhập tài khoản Vercel được cấp quyền để xem. READY/sourcehash không đồng nghĩa UI Preview đã PASS.
- Video/ảnh/đo chuyển động là Chrome **local mô phỏng**, không thiết bị thật hay Preview thật. Sáu clip thật trước/sau/entrance khoảng8s có checksum/giải mã kiểm tra, xem frame bởi agent; nghiệm thu playback bằng mắt của người dùng chưa thực hiện. Reduced-motion thực tế bật sẽ chủ động giữ thẻ đứng yên, không phải lỗi cache.
- Receipt: `docs/bee-hero-depth-preview.json`. Tài liệu hậu kiểm commit riêng, không redeploy docs-only; SHA runtime vẫn làf0be84c ở trên.
