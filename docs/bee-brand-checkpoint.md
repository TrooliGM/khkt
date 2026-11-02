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
