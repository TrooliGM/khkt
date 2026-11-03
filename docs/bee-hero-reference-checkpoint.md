# Bee Hero theo file tham chiếu đã duyệt — 03/11/2026

## Nguồn đã đọc và chạy trước khi sửa

- Người dùng yêu cầu dùng thiết kế trong `C:/Users/Administrator/Pictures/bee-3d-reference.html`. SHA-256 file gốc: `547d3f69ddf83cfc72125fea0be9ae2eac9c493cd9cbe128bfe7e42f251fb630`.
- Đã đọc HTML/CSS/JS và mở **chính file nguyên gốc qua file://** trong Chrome156.0.8078.80 trước lần sửa runtime đầu tiên, thử PC1440 và nút mô phỏng mobile390, đo transform/tọa độ theo thời gian và xoay kim; không sửa file nguồn. Hash sau tích hợp vẫn khớp. Sau đó tiếp tục đối chiếu trực tiếp file gốc/Bee ở sáu width.
- File là nguồn thiết kế, không cấp quyền đưa các nút điều hướng/modal giả của demo lên sản phẩm. Giữ hành vi thật theo yêu cầu trực tiếp của người dùng. Không chép file demo hoặc ảnh screenshot base64 vào runtime.
- Worktree mới `D:/ui-resources/bee-hero-reference-20261103`, nhánh `feat/bee-hero-reference-20261103`, nền `00932e002548bde3e75f4741f2363294c9d0f27b`. Worktree trước cùng bốn thay đổi tài liệu local được giữ nguyên, không reset/clean/stash.

## Tích hợp

- Runtime chỉ sửa `index.html`, `public/index.html` (giống nhau), `public/assets/hero-3d.css`, `public/assets/hero-3d.js`.
- Dùng đúng cấu trúc scene/mist/world, SVG path, orbital, compass/face/needle từ reference; chuyển thành tên class giới hạn trong `.bee-reference-hero`. Một world `preserve-3d` nghiêng đồng bộ ±10° X/±13° Y; perspective950px, compassZ80px, cardZ70px; hoverZ140px/scale1.06 như bản gốc.
- Giữ nguyên **cả năm keyframes** `beeRoadV2`, `beeCompassSpin`, `beeFloatA/B/C` từ file nguồn, đã đối chiếu chuỗi bằng nhau. Kim1,6s, đường vàng10s, float5,4/6,2/5,8s. Scene PC540px; mobile **500px thực tế** do media query cuối trong file tham chiếu ghi đè 510px.
- Giữ tỷ lệ intro43%/scene57%, vật liệu/gradient/màu, vị trí phần trăm/góc−5/+4/−3°. Sửa riêng `text-wrap`/line-height từ CSS homepage cũ để tiêu đề và metadata xuống dòng theo reference, tránh quay hai lần bởi `rotate` cũ. Không tái sử dụng bố cục cao880/1040px của bản trước.
- Giữ các thẻ và player thật bằng `data-home-vtv-id`; thay ảnh screenshot nhúng trong demo bằng thumbnail video hiện có và Play SVG thật. VTV24 `STMVMqsehH8` vẫn là link nguồn chính thức; VTV1 `S2jMYvxqau4`/`N43JWY1-4BU` dùng hộp nhúng cũ. Không sửa URL, dữ liệu/video/truyện nghề hoặc source/player module.
- Khác biệt có chủ đích: giữ logo/navbar/CTA/account thật của Bee, bỏ khung demo/device switch/modal/nav giả, giữ nút pause và phản hồi focus/chạm/reduced-motion. Chỉ rAF khi có pointer event; reset khi rời/blur/resize, hủy spin khi giảm chuyển động; thẻ đang phát tạm dừng riêng.
- Xếp lớp/đan mép thẻ với la bàn theo **bản tham chiếu mới đã duyệt**; không tuyên bố các bounding box tách rời như thiết kế cũ. Hit-test tâm Play qua nhiều thời điểm xác minh cả ba vẫn bấm được; giới hạn clip trong Hero tương ứng frame gốc để không sinh cuộn ngang. Có fallback phẳng khi không hỗ trợ preserve-3d; browser legacy chưa được chạy.

## Kiểm thử và đối chiếu trực quan

Chrome headless Windows, local FastAPI cô lập, dotenv tắt, không gọi AI/đăng nhập/database LIVE. Đây là **mô phỏng**, không phải thiết bị thật hoặc UI Preview. Mỗi width mở file gốc và website thật local; so sánh scene, compass, slot/transform và màu/gradient, rồi lấy mẫu chuyển động >6,2s.

| Width | Scene gốc/Bee | Float đo được 1/2/3 (px) | Đối chiếu/interaction |
|---|---|---|---|
| 320 | 500px | 15,98 / 21,98 / 13,00 | PASS |
| 360 | 500px | 15,98 / 21,98 / 12,99 | PASS |
| 390 | 500px | 15,98 / 22,00 / 12,99 | PASS |
| 412 | 500px | 15,98 / 21,98 / 12,99 | PASS |
| 1280 | 540px | 16,00 / 21,98 / 13,00 | PASS |
| 1440 | 540px | 15,99 / 21,98 / 12,98 | PASS |

- Scene rộng/cao và slot x/width lệch dưới3px; gradient/transform compass và transform card khớp file gốc. Ảnh đối chiếu Hero PC/mobile và scene sáu width được xem trực quan; đã sửa cân dòng cũ sau vòng xem ảnh đầu tiên. Thumbnail thật khác ảnh base64 demo có sẵn biểu tượng Play là chủ đích.
- Idle float/path, quét chuột world, rời vùng, hoverZ140, Enter/Space xoay kim, nhấn/chạm-cancel, pause/resume và reduced-motion PASS. Không cuộn ngang; tâm cả ba Play hit-test đúng thẻ trong chuỗi idle. 0 exception JS.
- Hai nhúng VTV1 LIVE từ Bee local: đúng videoID, state1 và đồng hồ tăng >1s; thẻ pause, đóng hủy iframe, resume PASS. VTV24 link-only PASS; nhúng **BLOCKED bởi nhà phát hành**, không thử vượt chặn.
- Có một lần harness bấm ngay sau khi HTML được parse, trước khi module player gắn listener; đã đợi `document.readyState` và ba thẻ do module thật render rồi chạy lại riêng playback đạt. Không sửa mã player hoặc che lỗi thành PASS. Bằng chứng tách layout và playback/hash trong `docs/bee-hero-reference-qa.json`.
- Python5 PASS +7 subtests, gồm 200 nghề/12 nhóm/200 video; Node chat21/stories2:11 PASS. Backend/AI/auth/quota/Neon/200 truyện-video và tab không đổi; không phát lại toàn bộ200 video. Bằng chứng browser Video/Truyện/Back trước đó được kế thừa, không gọi là kiểm mới.

## Bằng chứng và Preview

- `docs/qa/hero-reference-20261103/`: cặp ảnh scene đủ6width, cặp ảnh toàn Hero390/1440, bốn MP4 tham chiếu/Bee ở PC1440 và mobile390 dài khoảng8s, cùng frame giây4,5 và manifest SHA-256/framecount. Quay Chrome compositor thật với timestamp gốc, không dựng motion hoặc tăng tốc. Agent đã xem ảnh/chuỗi frame và kim đổi hướng; việc nghiệm thu trực quan của người dùng còn chờ.
- Công cụ tái hiện `tests/browser_hero_reference.py`, `tests/record_hero_reference.py`; `BEE_REFERENCE_FILE` trỏ file gốc, `BEE_QA_TOOLS_PATH` trỏ công cụ FFmpeg QA đã có. Không thêm thư viện website.
- **Runtime SHA `9d6f03724892090517a94ced669a064776e385fc`**. Preview **https://khkt-cy6zgpigq-khkt3.vercel.app/**, deployment **`dpl_5Y86nASuRPo3fAoRssHaPFLhhLCB`**, READY/target Preview. Source tree **113/113 file SHA-1 khớp** commit; file demo/docs/tests/tools/secrets không được tải lên. Project hiện có `khkt3/khkt`, ID không đổi; kế thừa cấu hình Preview đầy đủ từ `dpl_Ggn63WgHm3fajnwGeqhrh8h7imze`, không dùng env QA. Receipt `docs/bee-hero-reference-preview.json`.
- **Preview UI BLOCKED**: GET thật302 và Chrome156 truy cập đúng URL mới chuyển sang `https://vercel.com/login`, không có Hero app trong DOM. Không thể đối chiếu computed styles/animation trực tiếp trên Preview trong phiên công cụ này; không suy PASS từ local/READY/sourcehash. Giữ bảo vệ, không tạo bypass. Chưa kiểm thiết bị thật/Safari/Firefox/screen reader.
- **Không push/merge main hoặc deploy Production.** Production đọc trước tạo Preview vẫn5b5cceb/9AnSnFSz; main775019c; không thay DB/API/env/auth/quota/các trang khác. Chờ người dùng duyệt Preview.

### Hậu kiểm Preview

Production5b5cceb/9AnSnFSz, main775019c, project/config/env/auth fingerprint giữ nguyên sau tạo Preview. Không migration/reset quota hoặc dữ liệu. Worktree cũ vẫn00932e0 và bốn thay đổi local ban đầu. Commit receipt chỉ sửa docs; Preview vẫn phục vụ source9d6f037.
