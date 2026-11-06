# Bee AI — metadata điều hướng và retry, 06/11/2026

**Hậu kiểm LIVE06/11:** đã tìm thấy một chat trênf8b47b1, không phải GETprobe:17,880s;2providerattempt(answer1/review1),retry0;Neon11,381s lớn nhất. Không suy tỷ lệ retry toàn hệ thống từ một mẫu. Xem [mốc Neon/vùng](bee-ai-neon-region-checkpoint.md) và đính chính trường logregion làedge.

## Kết luận hiện tại

Đã sửa mâu thuẫn hợp đồng đầu ra và bổ sung đo từng loại lời gọi. **Chưa có bằng chứng LIVE rằng tỷ lệ retry hoặc thời gian chờ Preview đã giảm.** Không gửi thêm chat, không gọi DeepSeek thật, không tiêu hoặc reset quota trong mốc này.

Worktree `D:/ui-resources/bee-ai-trace-20261105`, nhánh `fix/bee-ai-request-trace-20261105`, nền `e7d0258`. Các thay đổi local/worktree khác được giữ nguyên.

## Phân tích request thật đã có

Hai bản phải được phân biệt:

| Bản | Commit | Deployment | Bằng chứng |
|---|---|---|---|
| Preview cũ `khkt-hurgldxi0…` |233c614|dpl_GcBXML9AJJsgaNRBmbUxhsbu52FB|Có POST chat và warning thật|
| Preview trace trước `khkt-db65pohid…` |3b0fd6a|dpl_FKm6DhagGP89RpoUCBiE9nCWQmr1|Chưa có POST chat ở lần đối chiếu đã lưu|

Request cũ mới nhất đã lưu: `h9xg6-1793895538926-40fd1a23ca20`, 05/11 lúc23:18:58,926 giờ Việt Nam. Hai warning cùng mốc23:19:13,285 là **một lỗi được ghi ở hai tầng**, không phải hai retry:

1. `navigation_metadata_invalid supplied=1 accepted=0`: model cung cấp một action nhưng không action nào qua kiểm định cấu trúc/căn cứ/đích.
2. `advisor_output_invalid reason=navigation_metadata_invalid attempt=1`: bộ tạo trả lời bắt lỗi ở **lần tạo đầu tiên**. Vòng `range(2)` sẽ gọi tạo trả lời lần thứ hai; tối đa một retry.

Nhánh lỗi này được kích hoạt khi có tool call hợp lệ, `answer` có nội dung, action được cung cấp nhưng bị loại hết và tham chiếu không mơ hồ. Các nguyên nhân có thể gồm intent không phù hợp, basis không dài2–240 ký tự/không nằm trong câu hiện tại, action sai cấu trúc/thêm trường, ID không có, `career_exploration` thiếu ID hoặc đích không có nội dung. Ngoài ra intent navigate/explore_options nhưng không có action cũng kích hoạt lỗi metadata. Không có payload thô của request cũ, nên **chưa biết trường cụ thể nào sai**; không đọc hoặc lưu nội dung hội thoại để đoán.

Đường đi thành công với warning cấu trúc ở lần đầu có **đúng2 lời gọi tạo câu trả lời**, có thể thêm0–1 semantic review ở lần hai và0–1 nén bộ nhớ: tổng theo mã là2–4 lần thử HTTP provider. Không thể chốt tổng thực tế của request cũ từ log hiện có. Với lỗi semantic ở lần đầu, một lượt khác có thể cần2 lần tạo +2 review +1 memory, tối đa5; không trộn hai đường đi.

Semantic review chỉ chạy khi có nút canonical; nén khi lượt thứ6 hoặc lịch sử đủ dài. `attach_analysis` của graph chỉ gắn kết quả đã lưu, không gọi phân tích khảo sát mới. Client DeepSeek không có vòng HTTP retry ẩn. Các lời gọi này chờ nối tiếp trước trả JSON, nên retry tăng thời gian chờ; **không có duration riêng để gán bao nhiêu giây/bao nhiêu phần trăm** cho request cũ. Không gán chênh lệch17,25→21,46s hay khoảng CDN→warning14,359s cho riêng AI.

## Nguyên nhân trong hợp đồng và bản sửa

- API đã buộc `tool_choice=present_laban_actions`, nhưng prompt chính nói có thể dùng hàm và “trả trực tiếp… không JSON”; lời nhắc retry cũng “không xuất JSON”. Đã làm rõ: luôn dùng cùng hàm, viết Markdown đầy đủ trong `answer` của arguments JSON; học sinh chỉ thấy hội thoại, không thấy metadata. Không cắt nội dung, thay provider/model/token budget hoặc các chỉ dẫn tư vấn/an toàn/cá nhân hóa.
- Với reply không có nút, prompt/schema thống nhất `intent=reply`, `basis=""`, `actions=[]`, `profile_updates=[]`. Với nút, nói rõ quote2–240 ký tự của câu hiện tại, chỉ kind/career_id, không URL/label; exploration cần ID.
- Schema trước chỉ mô tả career_id là chuỗi/null. Nay enum chứa **đúng200 ID hiện có và null cho thư viện**, không thay dữ liệu nghề. Đây là ràng buộc gửi model, **không bảo đảm tuân thủ ở chế độ non-strict**; backend vẫn là chốt quyết định. Không bật Beta/đổi endpoint để bật strict ([DeepSeek Tool Calls](https://api-docs.deepseek.com/guides/tool_calls/)). Enum có thể tăng input token; chưa đo chi phí/tốc độ provider thật sau thay đổi.
- Giữ nguyên vòng retry tối đa2 lần tạo, kiểm finish_reason, quote hiện tại, canonical ID/URL, ràng buộc nghề đang khám phá, kiểm định semantic, nguồn, lưu atomic, fencing và quota. Không bỏ validator hoặc semantic review để lấy số đo nhanh.

Mâu thuẫn prompt/schema là vấn đề trực tiếp tái hiện trong source; **chưa chứng minh nó là nguyên nhân cụ thể của field sai ở request cũ**.

## Trace và kiểm tra sẵn sàng không dùng quota

- Thêm `llm_attempts` (kể cả lỗi HTTP/timeout), đếm theo answer/navigation_review/memory/other và `answer_retries`. `llm_calls` cũ vẫn đếm phản hồi HTTP thành công, không đổi nghĩa. Trace ghi loại từ chối metadata bằng mã cố định, không ghi proposal/quote/ID nghề hoặc chat.
- Span riêng từng loại provider và TCP/TLS/response headers/body khi bật trace QA; bỏ qua hoàn toàn `info` của httpcore để không ghi headers/token/payload. Headers provider không phải token đầu; website vẫn nhận full JSON. Parent/child phải tính hợp khoảng, không cộng trùng.
- Mở rộng GET hiện có `/api/ai/preview-info` trên Preview để kiểm `X-Bee-Request-ID`, `X-Bee-Trace-State`, `Server-Timing` và log `operation=probe`. JSON chức năng cũ giữ nguyên. GET không tạo Guest/cookie, không DB/provider/quota; kiểm bằng test độc lập. Header trạng thái trace không xuất hiện ở Production. Trace mặc định tắt; chỉ deployment Preview mới bật.
- Đã chuẩn bị CLI reader chỉ lấy timing/counter được cho phép, bỏ mọi runtime message khác. **Sẵn sàng lấy log ở control-plane không thay thế xác minh headers/log của function đã deploy.**

Sau khi Preview mới READY, cần GET chẩn đoán được xác thực bằng phiên Vercel có quyền. Chỉ sau khi ghép đúng request ID/header/log probe mới đề nghị **một** lượt chat thật cần thiết. Không tạo Guest để né quota. Nếu VercelAuthentication chặn công cụ thì ghi BLOCKED, không bypass hoặc lặp lệnh mở Chrome đã bị policy chặn.

## Kiểm thử

90 test duy nhất: **89 PASS,1 FAIL có sẵn trên mã nền**. Gồm7 contract/provider-count/wire-privacy,14 grounding,11 actions,5 latency-safety,11 trace/transaction,16 Guest quota,13 journey,12/13 runtime. Ba test readiness/trace được chạy lại sau bổ sung kiểm Production, không cộng trùng. PostgreSQL fixture local tách biệt, provider MockTransport/AsyncMock; không phải đo hiệu suất LIVE. py_compile và diffcheck PASS.

Đã kiểm: reply một lần không tự review; invalid ID/basis/intent/null exploration/URL vẫn bị từ chối rồi retry; metadata sửa đúng mới được nhận; semantic deny vẫn cần2 lần tạo+2 review; memory tách riêng; HTTP429 vẫn được đếm; không log secrets từ httpcore; cùng ID xuyên suốt; GET readiness không chạm DB/provider/cookie; quyền owner/quota/duplicate/fencing/retry/idle reconnect/journey giữ nguyên.

FAIL cũ: `test_runtime_without_public_folder_or_dotenv` còn assert đầu bếp có0video. Đã chạy lại gói runtime tách biệt với **7 runtime file lấy đúng3b0fd6a** và gặp cùng assertion. Không sửa dữ liệu video hoặc nới test để che lỗi. Các kiểm thử runtime khác PASS.

Bằng chứng [summary.json](qa/bee-navigation-contract-20261106/summary.json). Chưa kiểm: provider thật sau prompt/schema mới, tỷ lệ retry LIVE, tốc độ/TTFB/render trên Preview mới, Firebase Member LIVE. Không thay HTML/CSS/JS/UI, database/schema/quota,200video/truyện hoặc Production. Không push main.


## Preview mới — đúng source bản sửa

- URL: https://khkt-fojjp2b09-khkt3.vercel.app
- Source SHA: `f8b47b196ca8a9e5fa7923defa73b04ec2d94d30`
- Deployment: `dpl_E1mNsouyJDazFjW7eg2qw9KwSMBk`
- READY,121/121sourcefileSHA1khớp; targetPreview; kế thừa cấu hình PreviewFKm và DBPreview được cấp phép, không sửa globalproject/env/auth/region hoặc ProductionDs3Acu6T.
- APIđã xác minh hostname ánh xạ đúngdeployment/source. GET `https://khkt-fojjp2b09-khkt3.vercel.app/api/ai/preview-info` từ công cụ trả302 do VercelAuthentication; chưa nhận header của function, CLItracereader đọc được nhưng0event. **ReadinessLIVE cònBLOCKED**, không gọi chat để thử mò.
- Đã đề nghị người dùng chỉ mở GET chẩn đoán qua Vercel phiên có quyền, không đăng nhậpBee/gửichat/tạoGuest. Sau khi đối chiếuprobeheader/log mới cân nhắc đúng1lượt chat cần thiết. Chưa tuyên bố giảm tốc độ/tỷ lệretry hoặc dùng kết quả233c614/3b0fd6a cho deployment mới này. Receipt docs/bee-navigation-contract-preview.json.
