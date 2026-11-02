# Bee — VTV Hero và tab truyện nghề

## Mốc local trước khi tiếp tục

- Worktree `D:/ui-resources/bee-vtv-story-tabs-20261102`, nhánh `feat/bee-vtv-story-tabs-20261102`, nền027a9d6. Section riêng trên trang chủ đã thêm3thẻ với title/thumbnail/source YouTube thật, PC3cột/mobile1cột, trình phát chỉ tải khi bấm; Hero/HTML cũ giữ nguyên. UI tabs đã sửa thành segmented control; có thêm khôi phục cảnh/lựa chọn khi reload do kiểm thử phát hiện lỗi cũ.
- Python5/5 và Node11/11 PASS; UI6viewport320/360/390/412/1280/1440 PASS, thumbnail16:9, keyboard/tab/rapid-switch/BackForward/cảnh/lựa chọn/reload/reduced-motion. Chỉ mô phỏng Chrome, không điện thoại thật hoặc AI/auth/database LIVE.
- Hai nguồn đã có trong catalog được tái sử dụng riêng cho section, không sửa catalog200: `S2jMYvxqau4` (Công tác xã hội, VTV1, kênh Viện Đào tạo Y học Dự phòng & Y tế Công cộng) và `N43JWY1-4BU` (Hải quan, VTV1, kênh Hải quan Việt Nam). Đã đối chiếu oEmbed/ảnh thật, logo VTV1 và khung hình chương trình; LIVE state1, đúng ID, clock tăng hơn1.5s, mẫu20s. Đóng bằng nút X dừng/hủy iframe PASS. Chưa xem/nghe toàn bộ nội dung.
- Nguồn thứ ba `STMVMqsehH8` từ kênh VTV24 chính thức, title “Hướng nghiệp cho học sinh không chỉ dừng lại ở việc dạy các em chọn nghề gì | VTV24”; oEmbed/thumbnail200 nhưng phát nhúng báo chủ sở hữu cấm nhúng. **BLOCKED**, không coi oEmbed/nhãn nguồn là bằng chứng phát được. Có link nguồn thật dự phòng; chưa thay video vì người dùng bổ sung yêu cầu giữ thumbnail/URL/dữ liệu video.
- Trạng thái: phần VTV/tab và bài kiểm thử `tests/browser_vtv_tabs.py` **còn local, chưa commit/Preview**; giữ nguyên để xử lý nguồn bị chặn sau quyết định của người dùng. Không tìm lại200video. Commit Hero riêng được ghi ở `docs/bee-hero-tilt-checkpoint.md`, không gom source VTV/tab.
- Chưa có Preview mới; không push main hoặc deploy Production. Production Bee bab8867 giữ nguyên. Không đổi AI/Firebase/Neon/DDGS/API/database/quota.

## Hoàn thiện và kiểm thử local — 2026-11-02

- Theo yêu cầu tiếp tục mới, đã thay **đúng ba thẻ nghề quanh la bàn Hero** bằng ba khung VTV thật. Giữ lớp card-code/card-design/card-health, tọa độ và kích thước đã duyệt ở51c43eb, góc−5/+4/−3°, hover/focus/chạm/reduced-motion. Không sửa hoặc làm lại hai file hiệu ứng của51c43eb. Thumbnail16:9/Play; tiêu đề compact2dòng để giữ khung cũ, tên đầy đủ có trong accessible name/title, hộp thoại và section VTV bên dưới.
- Hero và section dùng chung ba nguồn đã xác minh. VTV24 STMVMqsehH8 là liên kết YouTube chính thức, thumbnail thật, không aria-haspopup/dialog/iframe, không cố vượt cấm nhúng. Hai video VTV1 mở trình phát nhúng trong Bee; không autoplay hoặc tải iframe khi mở trang. Mọi khung khi đóng bằng X hủy iframe/dừng âm thanh; không tạo tab mới ngoài ý muốn.
- Hai tab hiện đại giữ đúng IDs/ARIA/keyboard/history. Bổ sung riêng điều kiện resume khi reload trong stories.js để giữ cảnh/lựa chọn đã lưu, không sửa nội dung/phân nhánh/kết quả. HTML root/public đồng bộ; cache key stories.js mới.
- Mới kiểm Chrome mô phỏng320/360/390/412/1280/1440: vị trí/kích thước Hero khớp51c43eb, mobile la bàn không che/chồng/tràn, ảnh thật, hover/chạm/reduced-motion, section3cộtPC/1cộtmobile, tab/keyboard/đổi nhanh/cảnh/lựa chọn/reload/BackForward PASS;0JSerrors. Python5/5 và Node11/11 PASS. Không fixture trên website.
- Phát nhúng LIVE mới **từ Hero mới**: S2jMYvxqau4 state1, clock1.063→2.578s; N43JWY1-4BU state1, clock1.014→2.522s; đúng ID và khung hình mẫu20s. VTV24 chỉ SOURCE_LINK_PASS; phát nhúng vẫn bị chủ sở hữu chặn, không thử vượt hoặc ghi PASS nhúng. oEmbed/title/kênh/thumbnail của cả3nguồn vừa đối chiếu lại, nguồn tải ảnh thật PASS.
- File runtime: index.html/public/index.html, stories.html/public/stories.html, public/assets/stories.js, home-vtv.js, home-vtv-videos.js, home-vtv.css, story-tabs.css. Bài kiểm thử tests/browser_vtv_tabs.py, bằng chứng docs/bee-vtv-tabs-qa.json, ghi nhớ/decisions chỉ nối thêm mốc. Không đổi200catalog, backend/API/auth/AI/quota/database/config triển khai.
- Chưa kiểm phần cứng hoặc Google/Member/Neon/DeepSeek LIVE; kế thừa bằng chứng cũ theo phạm vi không đổi. Sau commit nguồn sạch sẽ tạo **Preview** trong project hiện có và ghi riêng deployment/SHA/filehash/giới hạn Authentication; chưa coi các kết quả local là hậu kiểm Preview. Không push main hoặc Production.


## Preview đã tạo và xác minh — 2026-11-02

- Commit nguồn VTV/tab: **`ea8d53cda15c986ab6da08a46feb357af9182f71`**, là hậu duệ của51c43eb; không sửa/amend hai file hiệu ứng của51c43eb.
- Preview **https://khkt-fonbmdvmq-khkt3.vercel.app**, deployment **`dpl_6hz6daDLjZ4xc861jycrVCtdvjyG`**, **READY**, targetnull/Preview, dirty0, SHA khớp. Project hiện có **khkt3/khkt**, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`.
- CLI dry xác nhận đúng worktree sạch/111file committed; source Vercel111/111file khớpSHA-1 upload, không đưa artifacts/tests/docs/secrets lên. Kế thừa cấu hình Preview từ `dpl_9nUF8X4Zvc8iWZoQ5KvtHJsgyb1Y`, không dùng binding Production.
- Domain Preview trả302 sang Vercel Authentication hiện có. **Kiểm giao diện trực tiếp trên Preview BLOCKED** bởi lớp đăng nhập; không tạo bypass/tắt bảo vệ hoặc ghi các kiểm local thành PASS Preview. Người dùng cần tài khoản Vercel có quyền project để xem. Ảnh `artifacts/vtv-hero-{390,1440}.png`, `vtv-home-{390,1440}.png`, `story-tabs-{390,1440}.png` là ảnh Chrome local.
- Metadata/source oEmbed và2LIVEembed mới là bằng chứng riêng: VTV24 chỉ dùng link chính thức, chủ video vẫn cấm nhúng; trạng thái SOURCE_LINK_PASS theo yêu cầu, không tuyên bố3/3nhúng. Điện thoại thật/Google/Member/Neon/DeepSeek LIVE chưa thử trong nhiệm vụ UI.
- Production vẫn **`dpl_DYibhD2PL1BfAEaGgAYFpmnWdUA5`**, SHA bab8867, domain chính không đổi. Fingerprint env/project/auth trước/sau giống nhau; không database/migration/reset/quota, không push/merge main hoặc deploy Production. Worktree đã commit phần nhiệm vụ; tài liệu hậu kiểm commit riêng, không deploy lại chỉ vì tài liệu.
- Receipt: `docs/bee-vtv-preview-deployment.json`. Nguồn, kiểm thử và phạm vi file: `docs/bee-vtv-tabs-qa.json`.
