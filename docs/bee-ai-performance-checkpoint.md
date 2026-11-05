# Bee AI — chẩn đoán và sửa hiệu suất, 05/11/2026

Worktree `D:\ui-resources\bee-ai-performance-20261105`, nhánh `fix/bee-ai-performance-20261105`, nền `c8f2dde69447e5ca6ba1085e48d8af0ebe153d37`. D:/khkt vẫn ở fix/vercel-ai-postgres/99ace5f và các thay đổi local được giữ nguyên. Không chỉnh giao diện, không main/push/Production, migration hoặc reset dữ liệu/quota.

## Kết quả và trạng thái

| Vấn đề | Nguyên nhân đã xác minh | Cách sửa | Trước | Sau | Trạng thái |
|---|---|---|---:|---:|---|
| Mở hội thoại có sẵn | GET cấu hình xong mới GET hội thoại | Hai request song song sau xác thực UID; mỗi request vẫn kiểm owner |1,251.2ms|643.6ms|PASS mô phỏng,3lượt390px +360/1280/1440|
| Khởi tạo/mở phiên Guest mới | Chờ cấu hình rồi mới POST phiên | Gối request, dùng cùng single-flight, chỉ bind UI sau cấu hình; giữ pointer nếu cấu hình lỗi |1,266.9ms|773.6ms|PASS mô phỏng,3lượt|
| Mở phiên Member từ hồ sơ nghề | Cùng chuỗi chờ cấu hình/POST | Như Guest, giữ prompt/bản nháp và đúng UID |1,159.0ms|633.1ms|PASS Firebase mô phỏng,3lượt|
| Chat chậm trước/sau model |8kết nối mới/request; đọc DB đồng bộ trong async route |1kết nối/request, transaction riêng, offload DB, reconnect khi idle connection bị ngắt |1,127.8ms|183.8ms|PASS PG thử có delay80ms,3lượt|
| Chặn event loop | Đọc owner/current/quota đồng bộ trên vòng xử lý | Chuyển các thao tác đó sang worker thread |665.3ms|34.8ms|PASS heartbeat có slow-read100ms|
| DeepSeek/Internet LIVE | Model/kiểm nút có thể cần4lời gọi; DDGS có kết quả không đủ liên quan/đã kiểm chứng | Giữ model/prompt/review/grounding; thêm timing để phân tách |Production lời chào25.23s,LLM2.18s|Chưa có Vercel/Neon LIVE sau sửa|BLOCKED so sánh LIVE; local model thật đã kiểm|
| Tìm kiếm Internet | Lượt local app hết budget12s; probe DDGS riêng2.71+3.97s/2lần nhưng0nguồn đạt kiểm chứng | Không sửa provider/tiêu chuẩn nguồn dựa trên một mẫu chưa đạt |6.69s probe riêng /12.01s trong app|Không có benchmark cải thiện Search|BLOCKED nguồn kiểm chứng; timeout/fallback đã kiểm|

Các phép so sánh PASS là **có kiểm soát**: PostgreSQL loopback thật, Firebase/model mô phỏng, delay kết nối80ms hoặc config/detail/create500ms. Môi trường và dữ liệu thử tương đương,3lượt; không gọi đây là tăng tốc Production. Không so trực tiếp Production25.23s với local DeepSeek2.54s để nhận tăng tốc LIVE.

## Đường đi request đã đối chiếu

Frontend `public/assets/chat.js` → Firebase SDK/config qua `firebase-client.js`, hoặc cookie Guest server qua `ai-access.js` → `/api/ai/config`, danh sách/chi tiết `/api/ai/sessions` → POST `/api/ai/chat` → middleware timing/no-store → require_user (`firebase_auth.verify_user` hoặc `protection.server_guest`) → owner trước rate/quota → lock/session mới nhất → `check_ai_rate`/reservation PG → LangGraph load_profile/history/catalog → DDGS/public link checks/grounding → ngữ cảnh/prompt → DeepSeek + kiểm metadata/nút/nguồn → nén định kỳ → atomic messages+quota → JSON → Markdown/DOM frontend. Không thay API/UID/owner/TTL/quota.

Mỗi context DB vẫn là transaction riêng, commit/rollback xong trước chờ model; không giữ khóa/transaction qua I/O DeepSeek. Không thêm global pool hoặc cache danh tính. Kết nối chỉ sống trong request và đóng ở finally; nếu đóng trong lúc chờ provider, recovery/lưu atomic mở lại kết nối lành mạnh. Ngắt kết nối, timeout/refund, retry đúng requestID, duplicate0LLM/0charge thêm đều đã kiểm.

Tạo phiên mới dùng nguyên POST và source survey của owner, không tự gửi AI; config lỗi sau POST vẫn giữ pointer đã xác minh và reload GET lại đúng session,0POST mới. Không đưa dữ liệu phụ vào đường chặn composer; không thêm loading hoặc thành phần giao diện.

## LIVE và cold/warm

Production hiện đọc được là `dpl_Ds3Acu6Tjy4z6BLfNRuVyfHnJZxh`, SHA963e49f. Một Guest QA riêng đã ghi được shell3.01s, mở Guest3.57s, config4.15s, tạo session5.45s, lời chào25.23s:8kết nối/10.60s connect/8.36s SQL/2.18s model. Đây là API thật/Neon thật qua site hiện có, không sửa dữ liệu người khác. Probe chưa lưu đủ kết luận cuối cho ca thứ2 và Internet, nên không báo cả bộ baseline LIVE PASS hoặc suy quota cuối chưa xác nhận.

Sau sửa đã gọi qua route thật với **DeepSeek thật** từ credentials local sẵn có và DDGS thật; DB là PG thử riêng, auth Guest cookie thật, không phải Neon/Firebase Member LIVE. Greeting2.54s, nghề11.19s; câu Internet18.36s gồm12.01s Search nhưng0nguồn xác minh. Cả3 HTTP200, quota8→5, duplicate không trừ thêm và không gọi model; HTTP200 không chứng minh Search đạt. Không đưa phản hồi mẫu hay key vào website.

Đo provider trực tiếp độc lập với prompt chào rất nhỏ: deepseek-flash, HTTP200, headers503ms, nội dung đầu1342.5ms, hoàn tất1543.7ms; TCP/TLS trace có trong JSON. Không lấy TTFT này làm TTFT cho prompt thật của website khoảng10k–25k tokens. Lần request đầu quan sát không chứng minh cold start Vercel. Fixture có lượt đầu và hai lượt warm trong cùng process; cold/warm cloud và Firebase Member mới còn BLOCKED.

Frontend sau nhận JSON: DOM≈43.8ms, hai cơ hội requestAnimationFrame≈56.3ms với câu dài tổng hợp. Đây là phép đo trình duyệt, không phải đo pixel trên điện thoại thật; không có bằng chứng renderer là điểm nghẽn giây chục.

## Streaming và các tối ưu không áp dụng

Đã kiểm tra: DeepSeek hỗ trợ SSE ([API chính thức](https://api-docs.deepseek.com/api/create-chat-completion/)), nhưng route hiện yêu cầu tool JSON hoàn chỉnh, kiểm ngữ cảnh nút (có semantic retry), ràng buộc link/nguồn, nén và atomic commit trước JSON. Đẩy token thô sẽ lộ tool JSON hoặc nội dung chưa kiểm định; không đánh đồng SSE provider với streaming hoàn chỉnh của website. Lần này **chưa triển khai streaming end-to-end**, không thêm thanh tiến trình giả để gọi là streaming. Model/prompt/giới hạn nội dung/semantic review giữ nguyên, có test so payload bằng baseline nguyên vẹn.

HTTP provider hiện dùng client theo lời gọi, timeout/retry có giới hạn; trace diagnostic TCP/TLS nhỏ hơn bottleneck DB đã đo, nên không tự thêm pool HTTP toàn cục hoặc đổi timeout. Search đã không chạy cho lời chào/câu thường; vẫn giữ12s và kiểm nguồn/riêng tư. Không hạ grounding hay bỏ semantic review để làm số đo đẹp. Nén mỗi6lượt/ngưỡng lịch sử vẫn có thể thêm latency nhưng giữ chất lượng/bộ nhớ hiện có.

## Preview: phát hiện cấu hình quan trọng

Project thực `khkt3/khkt`, IDprj_ZYNrx6mJp1SUWEX7vGO8c98G7489, cùng project cũquocan4. Preview963e49f/dpl_5ijJmov6GjAnpib9b6wX37zQP5EG READY **không đủ cấu hình full AI**: env names của deployment không có DATABASE_URL/SEARCH_PROVIDER; project Preview chung cũng thiếu DATABASE_URL, DB chỉ gắn một số nhánh legacy. Các biến sensitive không được công cụ xuất thành credentials. Production liệt kê đủ4tên cần kiểm. Cả hai deployment metadata ghi regioniad1, dù vercel.json nguồn ghi sin1; chưa có credentials/regionNeon để quy kết ảnh hưởng vùng hoặc đổi cấu hình.

Đính chính các biên bản trước: READY/sourcehash không chứng minh Preview đủ dịch vụ. URL cũ https://khkt-kc1ao4a1c-khkt3.vercel.app còn Vercel Authentication. **Không tạo Preview mới thiếu DB, không sao chép DATABASE_URL Production sang Preview, không tạo DB/env mới hay bỏ bảo vệ.** Cần binding DATABASE_URL/SEARCH_PROVIDER đúng Preview hiện có và quyền xem trước khi đo hậu kiểm Vercel/Neon. Chưa có URL Preview của bản vá này; bản vá chỉ ở Git local.

## Kiểm thử, build và file sửa

-94Python tests +231subtests PASS: quota/fencing/concurrency/owner/Origin, retry/timeout/truncated output/idle disconnect, payload nguyên vẹn, catalog200 và survey;13Node PASS.
-Chrome157 mô phỏng360/390/1280/1440 PASS: Guest/Member mới/cũ, tải lịch sử, prompt, khảo sát/nháp/reload/phân tích tổng hợp, không auto-send/tạo trùng;0exception. Native touch activation headless còn BLOCKED như baseline; thiết bị, bàn phím/mic thật và Google login mới NOT TESTED.
-Python py_compile6file +node --check PASS. FastAPI/HTML thuần không có bundle frontend riêng. Vercel build/deploy mới NOT RUN vì blocker cấu hình trên; dry package chỉ xác nhận gói source khi chốt commit, không gọi đó là deploy/build Vercel.
-Source: `app.py`, `advisor/routes.py`, `advisor/postgres_store.py`, `advisor/performance.py`, `advisor/graph.py`, `advisor/navigation_review.py`, `public/assets/chat.js`. Tests mới: `test_ai_latency.py`, `benchmark_ai_latency.py`, `browser_ai_latency.py`, `browser_ai_first_open.py`. Docs/QA/bộ nhớ cập nhật riêng.
-HTML/CSS, Hero3D, Truyện nghề,200nghề/video/truyện, Firebase, provider client/prompt, quota module và Search source giữ nguyên bằng Git diff. Không chạy lại200video.

Rủi ro còn lại: số đo LIVE sau sửa bị chặn; direct Neon/Firebase Member chưa kiểm; provider/kiểm nút/tóm tắt và Search vẫn có thời gian riêng; branch Preview chưa đủ cấu hình. Không tuyên bố đã sửa hết latency dịch vụ bên ngoài hoặc đã lên web chính. [Bằng chứng tổng hợp](qa/bee-ai-performance-20261105/summary.json), các JSON/log cùng thư mục không chứa secrets/nội dung chat thật.
