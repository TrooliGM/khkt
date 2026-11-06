# Bee AI — truy vết request thực, 05/11/2026

**Đính chính06/11:** `region=hkg1` trong Runtime Logs là vùngedge, không chứng minh vùngfunction. Nhận định địa lý ở các mốc cũ dưới đây phải đọc cùng [hậu kiểm Neon/region](bee-ai-neon-region-checkpoint.md). Một chatLIVEf8b47b1 đã được capture:17,880s, Neon11,381s, retry0.

## Trạng thái và nguồn

**Chưa xác nhận đã xử lý xong lỗi chậm trên Preview.** Người dùng đo Chrome trên Preview cũ: HTTP200, khoảng17,25s, response2KB; đang thiếu Timing/Server-Timing/request ID để ghép đúng request với backend. Không dùng số đo local làm bằng chứng tốc độ Preview.

Worktree riêng `D:/ui-resources/bee-ai-trace-20261105`, nhánh `fix/bee-ai-request-trace-20261105`, nền233c614ee5578d9c546d0ae85b7cbbdb8fe281dc. Giữ nguyên D:/khkt và worktree hiệu suất cũ, kể cả tài liệu chưa commit. Preview đang chẩn đoán: https://khkt-hurgldxi0-khkt3.vercel.app, dpl_GcBXML9AJJsgaNRBmbUxhsbu52FB. Project thực `khkt3/khkt`, IDprj_ZYNrx6mJp1SUWEX7vGO8c98G7489, cùng project cũquocan4. Production đối chiếu: dpl_Ds3Acu6Tjy4z6BLfNRuVyfHnJZxh/963e49f69a2c5918729a79ad9a43ec02c440e07b; không triển khai Production hoặc push main.

## Giải thích số đo Production25,23s trước đây

Theo Server-Timing đã lưu: FastAPI24.956,9ms; DBconnect10.599,8ms/8kết nối, SQL8.359,6ms, LLM2.177,8ms. Tổng ba phần21.137,2ms, còn3.819,7ms trong app chưa phân bổ; ngoài app271,8ms. Auth2.137,4ms chồng với DB, không cộng thêm. DDGS không chạy cho lời chào. Không thể gán ngược toàn bộ phần dư cho transaction/cold start khi request cũ không có span đó.

Nguồn lịch sử: docs/qa/bee-ai-performance-20261105/live-ai-before.json. Đây không phải đo mới trên Preview233c614.

## Truy vết mới bằng dịch vụ thật

FastAPI/ASGI từ máy local, Neon **Preview đã được cấp phép** br-morning-tooth-aznv081q/task41_preview_app, DeepSeekdeepseek-flash và DDGS thật. Không mock các dịch vụ này; không phải môi trường Vercel/browser. Dùng perf_counter, một request UUID cho API và các span, từngSQL/BEGIN/COMMIT/HTTPprovider/TLS/DDGS/kiểm link. Không lưu chat, URL nguồn, SQL, token/cookie hoặc credentials. Ghép hợp các khoảng thời gian để tránh cộng trùng auth/DB, parent/child và kiểm link song song.

| Loại câu hỏi | Trước bản vá nhỏ | Sau bản vá nhỏ | Quan sát |
|---|---:|---:|---|
| Chào Bee. |7,699s|6,318s|1model,0DDGS cả hai lượt|
| Nghề lập trình viên |10,771s|14,300s|2→3modelcalls; sau có1lượt sửa đầu ra +semantic review|
| Tuyển sinh cần Internet |16,051s|14,553s|1DDGS/1model,3nguồn xác minh cả hai lượt|

Riêng lời chào: DBunion5,394→4,293s, modelwrapper2,151→1,887s, phần chưa giải thích95→78ms. Đây là hai mẫu thực, **không phải cam kết mức cải thiện ổn định hoặc so sánh ngang môi trường với Production25,23s**. Providerwrapper gồm chuẩn bị client/parse; llm_completion tương ứng2,089→1,825s, nằm trong wrapper, không cộng hai số.

Lượt kiểm tra cuối khi bật trace: chào11,896s, riêngDBconnect4,460s; Internet17,264s, DDGSunavailable sau9s,0nguồn. HTTP200 không phải PASS tìm kiếm; ghi **FAIL khả dụng tìm nguồn ở lượt cuối**, không hạ chuẩn xác minh hoặc bịa nguồn để che lỗi. JSON cuối có đầy đủ số đo. Cùng một Guest kiểm thử0→8lượt, không reset/thay Guest và dừng gửi khi hết8lượt.

## Điểm nghẽn đã chứng minh và bản sửa

- Mỗi transaction đang chờ BEGIN rồi SET LOCAL nối tiếp. Gom startup trong pipeline và flush **trước yield**; caller vẫn synchronous, transaction độc lập, rollback/savepoint, timeout, RLock, quyền sở hữu và quota giữ nguyên. Dùng public Transaction context vì Connection.transaction của psycopg3.3 giữ pipeline lồng tới commit. Không đưa AI vào transaction hoặc defer SQL của caller.
- A/B chỉSELECT1, cùng connection NeonPreview đang warm,5vòng đảo thứ tự: trung vị8transaction2.589,658→1.966,334ms, giảm623,324ms (~24,1%). Không có lời gọi chat/provider hoặc ghi quota/schema ở phép A/B. Tách bằng chứng này khỏi biến thiên thời gian DeepSeek.
- Thêm đo BEGIN/COMMIT/ROLLBACK và startup. Trace QA opt-in `BEE_AI_TRACE_TIMING=true`: chỉ Preview mới bật bằng deployment-scoped env, mặc định tắt. Trả `X-Bee-Request-ID` bằng UUID payload đã validate; các span được gắn cùng ID, gồm auth trước handler. Log chỉ tên công đoạn cố định, trạng thái, mốc monotonic và số đếm, tối đa160span. Lỗi log không làm thất bại câu trả lời đã lưu. Không đổi frontend/UI, model/prompt, nguồn search hoặc nội dung trả lời.

## Vùng và kết nối: điều đã biết/không biết

Authenticated Neon metadata: aws-ap-southeast-1. Vercel deployment metadata ghiiad1, sourcevercel.jsonsin1; **runtime Function Logs thực ghi hkg1/python3.14** cho PreviewGcB. Vì vậy không kết luận function chạyVirginia chỉ từ metadata, không tự sửa region hoặc cấu hình Production. Chưa định lượng ảnh hưởng của vị trí function bằng request được ghép ID.

Standalone từ local: DNS0,64–0,71ms; TCP81–86ms; PostgreSQLSSLRequest62–69ms; TLS93–176ms; ba fullconnect529–542ms; SELECT1~70–74ms. Đây là các kết nối chẩn đoán riêng, không phải phân rã chính xác kết nối4,46s trong request. Endpointactive, suspend_timeout_seconds=0 tại thời điểm đọc; **không có bằng chứng để gán4,46s cho compute wake-up**. TLSxác minh thật, URL pooledPreview, không đọc dữ liệu người dùng. Không có pool chung mới hay retry bí mật được thêm.

## Frontend, cold start và những việc còn lại

- Nguồn hiện vẫn awaitcreateSession rồiPOSTchat; config/tải-tạo session đã gối sau auth ở233c614. Chờ fullJSON, không streaming; render chỉ sau model/validation/save. Chưa có bằng chứng mới về request trùng/loading hoặc thời gian render trên Preview. Không dùng2KB để quy kết truyền tải/renderer chậm.
- Localimport~1,05s không phải cold startVercel. Chưa có platformcold/import metrics; chưa đo cold/warm cloud. Actual FirebaseMember/login còn **NOT TESTED**; Guest auth được đo thật, không gọi đó là Firebaseverify.
- Chrome hiển thị từng bị automatic approval review từ chối; không chạy lại Start-Process-WindowStyleNormal, không bypass VercelAuthentication. Cần người dùng cung cấp Timing/Server-Timing/X-Bee-Request-ID của đúng request, rồi đối chiếu log Preview mới. Chỉ gửi header/thời gian, không Authorization/Cookie/payload/HAR.
- TTFBASGI gần toàn bộ request vì JSON hoàn chỉnh; HTTPproviderheaders có trace nhưng không có token đầu tiên của website. Firstpaint/render thực tế **BLOCKED**.

## Kiểm thử và bảo toàn

36Python tests PASS (10chat/performance/trace,5latency,16Guestquota/concurrency/owner/fencing,5PostgreSQLrelease/timeout), trên PostgreSQL local tách biệt. Migration chỉ là fixturelocal của test, không chạy trên Neon. py_compile và gitdiffcheck PASS. Test trace kiểm cùngID, không chat/sessionID/URL/cookie, bounded160, tắt mặc định và chịu lỗi sink. Provider/payload/quota/owner/retry/idle reconnect vẫn qua test; Member synthetic không phải FirebaseLIVE.

Diff runtime chỉ app.py, advisor/performance.py, advisor/postgres_store.py, advisor/routes.py. Không đổi HTML/CSS/JS/UI/Hero/Firebase/DeepSeekclient/prompts/DDGS/data200/schema/APIrequest-responsebody. Không kiểm lại200video. Bằng chứng [summary.json](qa/bee-ai-request-trace-20261105/summary.json) và JSON span kèm theo; các khoảng song song phải dùng union, không cộng tất cảduration.

Preview bản vá/trace sẽ được ghi bằng receipt sau khi deployment xác minh; READY/sourcehash không phải PASS tốc độ hoặc chức năng trên Preview.


## Preview mới đã xác minh

Source **3b0fd6aea536f25e8cb361c762ffc61cd7056cc9**, deployment **dpl_FKm6DhagGP89RpoUCBiE9nCWQmr1**, URL https://khkt-db65pohid-khkt3.vercel.app. READY,121/121sourcefileSHA1khớp commit, gitDirty0, targetPreview. Kế thừa fullPreviewGcB, explicitDATABASE_URLtrỏ đúng DBPreviewđã cấp phép; chỉ deployment này bật trace QA. Globalproject/env/auth/region và ProductionDs3Acu6T không đổi. HTTP302 bảo vệVercelAuthentication giữ nguyên. **Chưa đo được tốc độ/UI trên Preview mới**; đã đề nghị người dùng gửi1lời chào bằng Guest kiểm thử còn quota và cung cấp Timing/X-Bee-Request-ID. Không tạoGuest néquota, khôngbypass. Receipt docs/bee-ai-request-trace-preview.json.


## Đối chiếu log thật sau báo cáo Chrome17,25/21,46s

Người dùng báo hai requestHTTP200 trên Chrome,17,25s và21,46s. Đã đọc control-plane và logs thật, không gửi thêm chat/test hoặc tiêu/reset quota. Lúc đối chiếu, truy vấn requests6giờ trên deploymenttraceFKm không có POSTchat; runtime1giờ cũng không có trace. HaiPOST200 gần nhất đều requestHostname=khkt-hurgldxi0-khkt3.vercel.app, deploymentGcB/source233c614:

-23:06:01,032 giờ Việt Nam (UTC16:06:01,032), request6mw8c-1793894761032-7639d7e960b8.
-23:18:58,926 giờ Việt Nam (UTC16:18:58,926), requesth9xg6-1793895538926-40fd1a23ca20.

Request mới nhất có warningnavigation_metadata_invalid(supplied1/accepted0) vàadvisor_output_invalid(attempt1), cùng mốc23:19:13,285. Đối chiếugraph.py/navigation.py xác nhận nhánh lỗi này gọi lại AI để sửa câu trả lời. Warning cách CDNrequesttimestamp14,359s **không phải thời gian riêng DeepSeek**, cũng không phải tổngrequest. Log không chứa per-stageServerTiming ở commit233c614, nên **chưa xác định công đoạn lớn nhất** hoặc chắc chắn ghép21,46s của Chrome với request này. Không bỏ validation/retry hoặc chỉnh thêm code từ suy đoán.

APIđã xác minh URLdb65pohid ánh xạ đúngFKm/source3b0fd6a/READY/buildSkippedfalse; URLhurgldxi0 ánh xạGcB/source233c614; ProductionDs3Acu6T/source963e49f không đổi. Kiểm tra hẹp api(path), guestSession và return-path: fetchsame-origin/cache:no-store, returnpath kiểm origin; chưa thấy hardcodeđẩy sanghostcũ ở các đoạn liên quan. Chưa có bằng chứng cache/redirect là nguyên nhân, không nói người dùng đã mở nhầm chắc chắn khi thiếu RequestURL từ Chrome.

Đã đề nghị lấy RequestURL/TTFB/ServerTiming/X-Bee-Request-ID hoặc X-Vercel-ID của **request21,46s đã có**, chưa yêu cầu gửi thêm/đổiGuest. Link chat bản trace: https://khkt-db65pohid-khkt3.vercel.app/ai-career-advisor. Bằng chứng chỉmetadata/logcodes/counters tại docs/qa/bee-ai-request-trace-20261105/live-correlation-followup.json. Khôngsửa runtime/UI/DB/Production, khôngchạytestmôphỏng rồiclaimPASS.
