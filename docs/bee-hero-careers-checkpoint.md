# Gọn Hero và ba nghề VTV — 03/11/2026

- Worktree `D:/ui-resources/bee-hero-reference-20261103`; nhánh mới `feat/bee-hero-careers-20261103`, nền `d0e2a1860a335dc555d3f0e09a27c6cb5fdf75fa`. Giữ các nhánh/worktree/local trước đó; không reset/clean/stash.
- Đã gỡ nguyên wrapper chứa dòng “Chạm hoặc bấm để xoay kim” và nút tạm dừng, aria-describedby cũ, CSS/JS toggle liên quan. Không còn spacer: đo chiều cao `.bee-reference-art` bằng chiều cao scene (500 mobile/540 PC).
- Giữ nguyên năm keyframes, SVG path, la bàn, phép nghiêng chung, góc/anchor/bề rộng thẻ, hoverZ140, nhấn/chạm/focus và reduced-motion. Chỉ bỏ pause thủ công theo yêu cầu; giữ pause thẻ khi focus/đang phát video. Không sửa bố cục hoặc palette khác.

## Ba nguồn mới, chỉ Hero

| Nghề/lĩnh vực | Tiêu đề chính thức | Nguồn |
|---|---|---|
| Phi công — vận hành hàng không | Nghề phi công, hấp dẫn nhưng liệu có dễ? \| VTV24 | https://www.youtube.com/watch?v=ssArUHkixHI |
| Phóng viên — báo chí/xã hội | Nghề báo trong chúng tôi là...- Tin Tức VTV24 | https://www.youtube.com/watch?v=LBLVtjS2H1k |
| Họa sĩ — mỹ thuật/sáng tạo | Người họa sĩ dành trọn đời khắc họa hình ảnh Bác Hồ \| VTV24 | https://www.youtube.com/watch?v=LanmEWhDnfI |

Cả ba do kênh **VTV24** chính thức `https://www.youtube.com/@vtv24`, channel ID `UCabsTV34JwALXKGMqHpvUiA`, đăng tải. Tiêu đề/author đối chiếu oEmbed và `ytInitialPlayerResponse` của trang watch công khai khớp; URL/thumbnail do oEmbed trả về, HTTP200 và đã xem ảnh thật. Thumbnail hiển thị16:9 bằng CSS hiện có. Ngày nguồn: 24/08/2018,21/06/2018,18/05/2024 (metadata ở nguồn, không áp số liệu lịch sử thành tư vấn hiện tại).

**Cả ba chỉ mở nguồn chính thức.** Dù metadata trả `playableInEmbed:true`, kiểm IFrame thật trên Bee local trả thông báo chủ video không cho phép phát nhúng (nhánh101/150 trong player hiện có) cho cả ba. Đã lưu screenshot và kết quả, không suy LIVE PASS từ metadata hoặc thử vượt hạn chế. Runtime `embeddable:false`; ba thẻ native `<a>` giữ Play/thumbnail/title, mở cùng tab tới đúng URL YouTube. Không tạo iframe lỗi cho Hero nữa. Không khẳng định xem toàn bộ video trên trang nguồn; chỉ nguồn/metadata/thumbnail và điều hướng thật đã được kiểm.

## Phạm vi code

- `index.html`, `public/index.html`: ba thẻ mới, gỡ controls, cache keys mới.
- `public/assets/hero-3d.css`, `hero-3d.js`: chỉ gỡ CSS/logic controls, giữ hiệu ứng 3D/reduce.
- Thêm `public/assets/hero-vtv-videos.js` riêng cho Hero; `home-vtv.js` chỉ đổi lookup Hero sang module này. Toàn bộ vòng render/nguồn section VTV bên dưới và player cũ giữ nguyên; `home-vtv-videos.js` không đổi.
- Không sửa `data/career-videos.json`, 200 nghề/truyện/video, API/backend/Firebase/Neon/DeepSeek/DDGS/quota, Khám phá nghề/Truyện nghề/Chat hoặc database/env. Không tìm/thay lại thư viện200video.

## Kiểm thử mới

- Chrome156.0.8078.80 Windows mô phỏng **320/360/390/412/1280/1440px PASS**: không tràn ngang, 16:9, các tâm Play hit-test đúng, footer không còn chỗ thừa, scene/compass/slot x/width/matrix so với nền cũ giữ nguyên. Mỗi width đo >6,2s, float khoảng16/22/13px, đường vàng chạy, Enter/Space xoay kim, chuột nghiêng/hover/leave và chạm-cancel/reduce hoạt động. 0 exception JS trong suite.
- Native mouse ở1440 và touch ở390: **6/6 lượt** bấm Play mở đúng URL YouTube, Back cùng tab về Bee, không mở modal/iframe ngoài ý muốn;0 browser exceptions. Đây là kiểm điều hướng nguồn thật, không phải bằng chứng phát nhúng hoặc điện thoại thật.
- Ba nhúng đã ghi **BLOCKED_BY_PUBLISHER**, sau đó chạy lại bộ UI cuối với anchor nguồn đạt PASS. Không phát lại các video bị chặn sau khi xác nhận.
- Python `tests/test_bee_brand.py`:5 PASS+7subtests, gồm12nhóm/200nghề/200video. Các luồng khác giữ code và kế thừa bằng chứng trước, không gọi AI/auth/DB LIVE hay reset quota.
- Số liệu và hash: `docs/bee-hero-careers-qa.json`; nguồn/metadata/deny/links: `docs/bee-hero-careers-sources.json`; ảnh6width và ba screenshot chặn nhúng: `docs/qa/hero-careers-20261103/`. Thiết bị thật/Safari/Firefox/screen reader chưa kiểm.

## Preview

**Runtime SHA `910d4a24269acebb9d15d134505242de2bcf4fce`**, Preview **https://khkt-56ppfg120-khkt3.vercel.app/**, deployment **`dpl_8Kc2rgx6YijmC8zLac4ALnBPeDWY`**, READY/target Preview; **114/114 source file SHA-1 khớp** commit. Project hiện có `khkt3/khkt`, không đổi ID; kế thừa cấu hình Preview đầy đủ từ `dpl_5Y86nASuRPo3fAoRssHaPFLhhLCB`, không tải docs/tests/tools/secrets hoặc QA env. Receipt `docs/bee-hero-careers-preview.json`.

**UI Preview BLOCKED**: HTTP302 và Chrome156 mở đúng URL mới chuyển tới `https://vercel.com/login`. Không đọc được computed styles/animation ứng dụng trên Preview; không dùng local PASS/READY/sourcehash thay cho UI PASS. Giữ Authentication, không tạo bypass.

Hậu kiểm Vercel xác minh Production vẫn5b5cceb/9AnSnFSz, main775019c và project/env/auth/config fingerprint không đổi. Không push/merge main, deploy Production, migration/reset dữ liệu/quota hoặc thay API. Commit hậu kiểm chỉ docs, runtime vẫn910d4a2.
