# Bee AI — Neon là phần chờ lớn nhất của lượt LIVE, 06/11/2026

## Bằng chứng trực tiếp

Tìm thấy một trace chat thật trên **f8b47b196ca8a9e5fa7923defa73b04ec2d94d30**, deployment **dpl_E1mNsouyJDazFjW7eg2qw9KwSMBk**, URL `khkt-fojjp2b09-khkt3.vercel.app`. Đây không phải GET readiness và không phải số đo local/MockTransport.

Lượt lúc20:49:24,151 giờ Việt Nam, request ID `5e4c9688-a23c-4a30-9ae0-8a369f1d0b63`, Vercel ID `74c2t-1793972964151-95e18a0d566b`, HTTP200. Người dùng báo18,5s nhưng chưa cung cấp ID/TTFB từ Chrome; **chưa ghép chắc chắn con số18,5s với ID này**, không gán chênh lệch cho mạng/render.

| Phần đo trên backend | Thời gian |
|---|---:|
| Neon, hợp các khoảng connect/SQL/startup/commit |11,381s (63,65%)|
| Tạo trả lời DeepSeek |4,330s|
| Kiểm định ngữ nghĩa nút DeepSeek |1,946s|
| Chuẩn bị context và phần còn lại |0,223s|
| Tổng backend |17,880s|

Chỉ1connection,38SQLexecute,8transaction. SQLmedian218,202ms; startup8lượt1,746s, commit8lượt1,746s, SQL6,572s, connect1,319s. Startup chứa SQL enqueue, nên dùng union, không cộng trùng các field. `auth_verify`1,974s và `persist_answer`2,406s chứa SQL, không cộng thêm.

**Đúng2 lần thử provider: answer1 + navigation_review1; retry0; không metadata bị từ chối; không nén memory; không DDGS.** HTTPheaders provider lần trả lời có sau~0,629s từ đầu wrapper, body hoàn tất sau~4,330s. Reviewheaders~0,329s, hoàn tất~1,946s. Đây là HTTPheader/body, không phải token đầu tiên. Không loại semantic review: request này cho thấy nó chạy đúng và không phát sinh retry.

Do đó phần chờ lớn nhất ở **request đã đo này là Neon**, không thể quy thời gian lớn cho retry. Chưa có mẫu đủ để kết luận tỷ lệ lỗi metadata đã giảm trên mọi request. Không gửi thêm chat hoặc reset quota từ phía agent.

Bằng chứng: [trace gốc chỉ timing/counter](qa/bee-neon-region-20261106/live-f8b47b1-trace.json), [phân tích hợp khoảng](qa/bee-neon-region-20261106/live-f8b47b1-analysis.json), [summary](qa/bee-neon-region-20261106/summary.json). Không chứa nội dung chat/SQL/credentials.

## Đính chính vùng triển khai

Nhận định trước đây dùng trường `region=hkg1` của Runtime Logs để suy function chạyHongKong là **không đúng**. [Vercel Runtime Logs](https://vercel.com/docs/logs/runtime) định nghĩa trường đó là vùngedge xử lý request; [VERCEL_REGION](https://vercel.com/docs/environment-variables/system-environment-variables#vercel_region) mới là vùng app chạy. Dòng log thực vẫn ghihkg1, nhưng không có nghĩa function ở đó.

Đã xác minh metadata deploymentE1m có `regions=["iad1"]`, Neon ở `aws-ap-southeast-1`/Singapore, source `vercel.json` yêu cầu `sin1`. Vùng function thực chưa được capture ởf8b47b1. RTTSQL~218ms phù hợp với nghi vấn khác vùng nhưng **không tự nó chứng minh địa lý** hoặc thời gian execution trong PostgreSQL.

## Sửa nhỏ, chỉ Preview

- Thêm `scripts/check_preview_regions.py`: đọc regions từ cấu hình nguồn; buộc truyền rõ `regions` vào create-deployment payload; từ chối Production hoặc metadata regions không khớp. Không PATCH project/settings/Production, không đổi region mặc định. CLI chính thức hỗ trợ [vùng theo deployment](https://vercel.com/docs/cli/deploy#regions).
- Ghi thêm `VERCEL_REGION` từ môi trường runtime vào trace/header QA; chỉ chấp nhận mã vùng hợp lệ. **Không tự gán biến VERCEL_REGION khi deploy** để tránh tạo bằng chứng giả.
- GET readiness mặc định giữ nguyên: không AI/DB/Guest/quota. Tùy chọn rõ ràng `?db_probe=true` chỉ khi Preview +trace +DBprobe opt-in, DSN khớp endpoint/role Preview đã được preflight xác minh. Production hoặc role/endpoint khác bị từ chối trước connect.
- Probe có connection riêng, `BEGIN READ ONLY` trước SQL đầu, timeout2s/lock1s, chỉ3 `SELECT 1,current_setting(transaction_read_only)`, không bảng ứng dụng; đóng connection và giới hạn1probe/process. Không tạo Guest/cookie, không gửi DeepSeek/DDGS, không đụng quota/schema/dữ liệu. Trả RTT và vùng function không nhạy cảm.
- Cần dùng probe để xác minh vùng thực và RTT trên Preview mới trước khi cân nhắc thêm chat. Không hứa mức giảm17,88s trước khi đo; chưa có benchmark SQL ởsin1 hoặc lần chat sau sửa vùng.

## Kiểm thử và giới hạn

4test mới PASS: guard vùng/Production/đầu vào sai; guard endpoint/role không hợp lệ; probe tắt không kết nối; PostgreSQL local read-only thật,3SELECT,0provider/cookie,đúngtrace/header.10test hồi quy PASS (3trace/readiness +7metadata/provider-count). Đây là kiểm chức năng cục bộ, không phải tốc độ Vercel/Neon. Kiểm89/90 từ mốc prompt/schema vẫn được kế thừa; FAILvideo đầu bếp cũ đã tái hiện trên3b0fd6a, không sửa dữ liệu video.

UI, prompt/schema/model, validator/semantic review, đăng nhập,quota,200video/truyện, database/schema và Production giữ nguyên ở mốc sửa vùng này. Chỉ tạo Preview, không push/merge main. Trạng thái Preview và probeLIVE ghi receipt riêng sau deploy.


## Preview đã tạo và giới hạn hậu kiểm

URL https://khkt-gowfgtgvj-khkt3.vercel.app, deployment `dpl_9X7ozxGxXxnRJ71fseWJtTv3Z38q`, source `523a3b907a619ecdd5f14e08d19ae31f34d33d04`. READY, configuredregions=`sin1`,122/122sourcefileSHA1khớp, gitDirty0, targetPreview. APIxácminhhostname ánhxạ đúngID/source/regions. Globalproject/env/auth/region và ProductionDs3Acu6T không đổi. Không tự gánVERCEL_REGION.

GETSQLprobe `https://khkt-gowfgtgvj-khkt3.vercel.app/api/ai/preview-info?db_probe=true` từ công cụ vẫn302/VercelAuthentication; chưa nhận headerfunction, CLIreader đọc được nhưng chưa có event mới. Vì vậy **chưa xác minh function_region thực/RTT mới hoặc chat sau đổi vùng**, không dùng metadataREADY/sin1 làm bằng chứng tăng tốc.

Đã đề nghị người dùng chỉ mở đúngGETSQLprobe bằng phiênVercelcóquyền, gửiJSONdatabase_probe hoặc báo đãmở; không yêu cầu thêmchat/Guest/quota. GốcJSONread_only vẫn là cờwebsite cũ; transaction chỉđọc của probe nằm ở database_probe.transaction. Receipt docs/bee-ai-neon-region-preview.json.
