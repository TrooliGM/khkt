# Bee — phát hành Production ngày 2026-11-02

- **Đã xác minh web chính:** https://labanhuongnghiep.vercel.app/ phục vụ deployment **`dpl_DYibhD2PL1BfAEaGgAYFpmnWdUA5`**, target **Production**, trạng thái **READY**.
- **SHA mã đang chạy:** `bab8867c27b151c4965b9678f0727dc87cc4bb06`, dirty `0`. Không dùng SHA tài liệu hậu kiểm thay cho SHA mã chạy.
- **Project hiện tại:** `khkt3/khkt`, ID `prj_ZYNrx6mJp1SUWEX7vGO8c98G7489`; trùng ID project của Preview `dpl_9nUF8X4Zvc8iWZoQ5KvtHJsgyb1Y`. Không tạo hoặc đổi tên project/domain.
- **Repository:** GitHub xác nhận `TrooliGM/khkt`, ID `1407467933`. URL remote cũ `TrooliGM/quocan4` chuyển tới cùng repository ID, không phải hai repository khác nhau; không tự sửa remote.
- **Main:** GitHub `main` trước/sau vẫn `775019cf70c52fc5090a2eeedf142ebbfe82f4bb`; không push, merge hoặc force-push. Nhánh tài liệu local `preview/bee-brand` được giữ riêng.

## Trước và trong phát hành — PASS

- Checkout nguồn sạch, detached tại `D:/ui-resources/bee-preview-bab8867`, HEAD đúng SHA Bee. Giữ nguyên HEAD/nhánh/status/diff local tại `D:/khkt` và worktree UI cũ.
- Đối chiếu source Vercel của Preview với checkout: đủ 107 file, mọi SHA-1 khớp. So với Production cũ, đúng 19 file thực thi thay đổi thương hiệu; không có thay đổi runtime ngoài phạm vi, không sửa CSS/data/database/env/auth logic.
- Python 5/5, Node 11/11 PASS. Kiểm tra biến môi trường theo tên/phạm vi Production có `DATABASE_URL`, Firebase, DeepSeek, `AI_DEMO_MODE`, `SEARCH_PROVIDER` và các biến hiện hữu; không in/lưu giá trị bí mật.
- Baseline Production cũ trả 200 cho các trang chính/API công khai, health nhận diện AI/Firebase, catalog đủ 200. Ghi mốc rollback trước phát hành.
- Dùng **Vercel Promote to Production** đối với Preview đã xác minh. Vercel tạo deployment Production mới từ cùng source với môi trường Production hiện có. Không đổi biến môi trường project hoặc mang database Preview sang Production.

## Hậu kiểm mới trên domain chính

- **PASS thực tế HTTP/Vercel:** alias domain trỏ đúng deployment Bee; target Production/READY/SHA chính xác; cả 107 file source Production khớp Preview; 6 file JS đổi nhãn tải về khớp SHA-256 nguồn. `/`, `/mot-ngay-lam-viec`, `/ai-career-advisor`, `/chat` trả 200/title Bee chính xác. HTML chat có nhãn **Bee AI** cho desktop/mobile; chưa coi kiểm tra HTML là tương tác chat đã đăng nhập.
- **PASS thực tế API:** health `ok`, AI/Firebase nhận diện cấu hình; fingerprint public Firebase config không đổi. 12 nhóm/200 nghề, 200 truyện và mỗi nghề một video; API chi tiết nghề/video/truyện mẫu hoạt động. API AI riêng tư không có xác thực trả 401 đúng yêu cầu bảo vệ.
- **PASS Chrome trên web thật, mô phỏng viewport/touch:** 320/360/390/412/1280/1440px; home/navbar/footer/metadata Bee, popup đăng nhập/đăng ký tải SDK Firebase thật nhưng không submit, nhóm nghề/Quay về, popup nghề đủ 5 phần, tìm kiếm, thumbnail 16:9, Video/Truyện, đổi cảnh và Back/Forward. Không tràn ngang, 0 JS errors, 0 request ghi dữ liệu cùng origin. Không fixture trên Production.
- Timeout ban đầu tại bước chờ SVG là lỗi script kiểm thử: CDP trả DOM node thành `{}` khiến Python coi là false. Chẩn đoán thấy tab Truyện được chọn, SVG đã hiển thị và 0 JS errors. Chỉ sửa điều kiện chờ của script bằng `Boolean(...)`, không sửa mã sản phẩm; chạy đủ 6 kích thước sau đó PASS.
- **BLOCKED:** cookie Guest QA Production cũ không được chấp nhận (401) khi đọc config. Không cấp Guest khác, không reset hoặc tiêu quota; không coi đây là kiểm thử Guest LIVE đạt hoặc tự kết luận lỗi mới của Bee.
- **CHƯA KIỂM LIVE:** Google popup/login mới, hội thoại Member/lưu-tải lại trên Neon và suy luận DeepSeek. Không dùng dữ liệu học sinh thật hoặc gửi chat mới. Nhãn/cấu hình/contract và kiểm thử local tương ứng là bằng chứng riêng, không đổi thành PASS LIVE.
- **Kế thừa:** bằng chứng khởi chạy video trước đây; lần này chỉ kiểm catalog/thumbnail/tab/truyện, không phát nhúng mẫu hay cả 200 video. Chưa thử điện thoại, mic hoặc bàn phím phần cứng.
- **FAIL sản phẩm:** chưa ghi nhận hồi quy trong phần đã kiểm. Không khẳng định các mục BLOCKED/chưa kiểm là PASS.

## Bảo toàn và rollback

- Fingerprint toàn bộ env và cấu hình xác thực/project trước/sau giống nhau; không sửa `DATABASE_URL`, domain, Firebase/Neon/DeepSeek/DDGS, quota 8 hoặc quyền hội thoại. Không chạy migration/reset, không tạo database/Firebase mới, không ghi dữ liệu QA vào website và không khôi phục Hồ sơ hướng nghiệp.
- **Rollback còn READY:** `dpl_5kkYaL7LTVqstUBD5Zd9panxmFJh`, SHA `bb469a2778beb038e7a39c7f89a9eff90a9cfc63`. Chưa rollback vì không thấy hồi quy nghiêm trọng trong phạm vi kiểm tra. Nếu cần, rollback deployment, không phục hồi/reset database.
- Receipt máy: `docs/bee-production-release.json`. Ảnh web thật trong `artifacts/bee-production-{home,popup,stories}-{390,1440}.png`; các file artifacts không nằm trong deployment. Commit biên bản riêng sau phát hành, không deploy lại vì tài liệu.
