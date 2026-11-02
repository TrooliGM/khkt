# Bee – La Bàn Hướng Nghiệp: đổi thương hiệu — 2026-11-02

- Worktree `D:/khkt/.claude/worktrees/bee-brand-20261102`; nhánh `feat/bee-brand-20261102`, tạo từ UI đã hoàn thiện `775019cf70c52fc5090a2eeedf142ebbfe82f4bb`. Không dùng nền cũ99ace5f để sửa; giữ nguyên local tại workspace gốc và worktree UI. Commit chỉ gồm nhiệm vụ Bee; xem SHA bằng `git log -1` và báo cáo bàn giao.
- Tên chính thức **Bee – La Bàn Hướng Nghiệp**; tên ngắn **Bee**; trợ lý **Bee AI**; mọi title HTML/dynamic/fallback là **Bee | La Bàn Hướng Nghiệp**. Đổi logo chữ/navbar/footer/home/about/auth/loading/notice/placeholder/navigation accessibility, phiên bản chat chính và fallback; đồng bộ metadata description/application-name/Open Graph/Twitter. Không đổi route, URL hoặc cấu hình triển khai.
- Lời tự giới thiệu và các nhắc tên trợ lý trong prompt chỉ đổi thành Bee AI; chính sách tư vấn, model, DDGS, tool `present_laban_actions` và cơ chế lưu/quota không đổi. Không chỉnh nội dung hội thoại hoặc tiêu đề lịch sử đã lưu; nhãn sản phẩm mới dùng Bee/Bee AI. Đặc biệt không thay chuỗi trong dữ liệu người dùng.
- Ghi chú tác giả truyện chỉ đổi **cách hiển thị** cụm `do La Bàn biên soạn` thành `do Bee biên soạn`; API/nội dung truyện gốc giữ nguyên. Cả200 nghề/video/truyện và ID/URL/nguồn đều không chỉnh sửa. Không phát lại video vì đổi chữ.
- Logo/fav `/assets/compass.svg` là biểu tượng la bàn trừu tượng không chữ: giữ nguyên byte/hình/màu và đường dẫn. Chưa thiết kế logo ong hay ảnh chia sẻ mới chưa được duyệt. Không có PWA manifest/service worker trong bộ mã nguồn website hiện tại nên không tự tạo mới.
- Cố ý giữ: `La Bàn` trong tên đầy đủ và title đã chốt; câu `Một chiếc la bàn nhỏ` dùng nghĩa thường; nội dung lịch sử/nghiên cứu/minh chứng, dữ liệu cũ/ghi chú API và comment xuất xứ; storage/event/CSS/cookie `laban.*`, `laban_guest`, `__Host-laban_guest`, tên tool/biến/hàm/file và user-agent kỹ thuật. Không thay Firebase/Neon/schema/env/API/domain `labanhuongnghiep.vercel.app`, không Hồ sơ hướng nghiệp.
- Remote local thực tế vẫn là `https://github.com/TrooliGM/quocan4.git`, khác tham chiếu `TrooliGM/khkt` trong yêu cầu. Chỉ ghi nhận, không tự sửa remote hay đổi repository. Project Vercel/domain/mọi cấu hình liên quan giữ nguyên.

## File thuộc nhiệm vụ

| Nhóm | File |
| --- | --- |
| HTML và metadata | `index.html`, `chat.html`, `stories.html`, `stable-chat.html`, `public/index.html`, `public/chat.html`, `public/stories.html` |
| Chữ hiển thị JS | `public/assets/app.js`, `auth.js`, `chat.js`, `stable-chat.js`, `navigation-actions.js`, `stories.js` |
| Metadata/lỗi HTTP | `app.py`, `advisor/protection.py` — chỉ đổi chuỗi hiển thị |
| Danh tính trợ lý | `advisor/prompt.txt`, `stable-prompt.txt`, `graph.py`, `stable_graph.py` — chỉ đổi tên, giữ tên tool và hành vi |
| Kiểm thử | `tests/test_bee_brand.py`, `tests/browser_bee_brand.py`; cập nhật đúng kỳ vọng tên mới trong `tests/browser_mobile_layout.py` |
| Báo cáo mới | `docs/bee-brand-checkpoint.md`, `docs/bee-brand-qa.json`; chỉ nối thêm mốc Bee vào `docs/project-memory.md` và `docs/decisions.md`, không sửa nội dung cũ |

## Kiểm chứng

- Python5/5 và Node11/11 PASS. Kiểm HTML/public đồng bộ, title/metadata chính xác, không tên lặp/chuỗi cũ sai ngữ cảnh; lỗi fallback503 và CSRF403 dùng Bee, cookie/origin contract giữ nguyên; catalog12nhóm/200 nghề/200video và ghi chú API nguyên bản.
- Chrome mô phỏng320/360/390/412/1280/1440 PASS: brand/meta, home/footer, auth/register/email/Google/account bằng fixture, nghề/popup đầy đủ, Video/Truyện/BackForward, chat dài/thu gọn, lịch sử có chữ La Bàn giữ nguyên, draft `laban.draft.*`/reload/gửi, Guest UI dùng5/8 theo API fixture.0JSerrors, không tràn ngang. Hồi quy lưới200thẻ/6width, khảo sát/retry/mic/viewport bàn phím giả lập và hiệu ứng/focus/thao tác nhanh/reduced-motion PASS.
- Không có fixture trong mã sản phẩm; không gọi Firebase/DeepSeek LIVE, không ghi/reset database/quota hoặc dùng dữ liệu học sinh thật. Chưa thử thiết bị/mic/bàn phím phần cứng hoặc Google popup thật; không báo các phần đó PASS. Không phát nhúng mới/toàn200video vì player/nguồn không đổi.
- Bằng chứng máy: `docs/bee-brand-qa.json`; ảnh mô phỏng tại `artifacts/bee-{chat,careers,popup}-{390,1440}.png`. Không thay CSS/bố cục/hiệu ứng/bảng màu. Chưa push hoặc deploy bất kỳ môi trường nào; cần quyền riêng nếu muốn đưa bản Bee lên web.


## Preview Bee — đã tạo ngày 2026-11-02

- Theo yêu cầu mới của người dùng, tạo Preview từ mã nguồn `bab8867c27b151c4965b9678f0727dc87cc4bb06`; nhánh local `preview/bee-brand`. Không push GitHub/main và không deploy Production.
- URL: **https://khkt-a8ho8bogo-khkt3.vercel.app**; deployment **`dpl_9nUF8X4Zvc8iWZoQ5KvtHJsgyb1Y`**, **READY**, target `null` (Preview), Git SHA/ref khớp, dirty `0`.
- Project hiện có mang tên `khkt3/khkt`, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`; không tự đổi tên/project. Dùng checkout detached sạch `D:/ui-resources/bee-preview-bab8867` để tránh CLI chọn nhầm thư mục cha. API Vercel xác minh toàn bộ 107 file source đã triển khai khớp SHA-1 file upload, không thiếu/sai file, không đưa artifacts/fixture/secrets vào Preview.
- Kế thừa cấu hình bằng cơ chế redeploy `deploymentId` từ Preview đầy đủ `dpl_EVzJzsAG9SZnV4Nx3omtUecyV5WY` và cung cấp lại đúng 107 file của commit Bee. Không sửa env project, không đưa binding Production sang Preview, không migration hoặc reset dữ liệu/quota. Việc kế thừa cấu hình không được ghi thành bằng chứng kiểm thử dịch vụ LIVE mới.
- Lớp Vercel Authentication hiện có chuyển URL sang đăng nhập Vercel. Không có automation bypass có sẵn; giữ bảo vệ nguyên trạng, không tự tạo bypass hay tắt bảo vệ. Vì vậy smoke UI/API qua URL mới **BLOCKED_BY_VERCEL_AUTHENTICATION**; chưa xác minh runtime AI/auth/database hoặc chụp ảnh trên URL này. Người dùng cần đăng nhập tài khoản Vercel có quyền project để xem. Kế thừa riêng kết quả local 6 kích thước trong phần trước; không báo chúng là kiểm thử trên Preview mới.
- Production vẫn `dpl_5kkYaL7LTVqstUBD5Zd9panxmFJh`, domain `labanhuongnghiep.vercel.app` và fingerprint cấu hình/env project không đổi trước/sau. Receipt: `docs/bee-preview-deployment.json`. Commit tài liệu hậu kiểm có thể mới hơn commit mã chạy; không deploy lại chỉ vì tài liệu.


## Bee đã lên Production — xác minh ngày 2026-11-02

Người dùng đã cấp quyền phát hành riêng. Vercel Promote từ Preview Bee tạo Production `dpl_DYibhD2PL1BfAEaGgAYFpmnWdUA5`, READY, SHA `bab8867c27b151c4965b9678f0727dc87cc4bb06`; domain https://labanhuongnghiep.vercel.app/ trỏ đúng bản này. Project hiện tại `khkt3/khkt`, cùng ID Preview; 107 file source khớp. HTTP/API công khai và Chrome trên web thật mô phỏng 320/360/390/412/1280/1440 PASS, 0 JS errors/không tràn ngang. Guest QA cũ 401 BLOCKED, không reset/cấp mới; chưa thử Google popup, Member/Neon, DeepSeek LIVE mới hoặc phần cứng. GitHub main vẫn775019c, env/config/database/domain/quota không sửa. Rollback `dpl_5kkYaL7LTVqstUBD5Zd9panxmFJh` còn READY. Chi tiết và giới hạn: `docs/bee-production-release.md`, `docs/bee-production-release.json`.
