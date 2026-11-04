# Đề xuất lưu khảo sát nghiên cứu — CHƯA ĐƯỢC DUYỆT

## Những gì có thể làm ngay

Khảo sát đang nằm trong `messages[0].survey` của `advisor_sessions` hoặc `advisor_temporary_sessions`. Cột `messages` đã chứa JSON dạng text. Bản UI mới lưu thêm response_id, completed_at, version, choices, opinions, rating, feedback và consent bằng chính cơ chế cập nhật metadata có khóa hàng/owner hiện có; không thêm bảng/cột, không DDL. Không thay thời hạn: phiên tạm vẫn hết hạn theo cơ chế cũ; hội thoại lưu lâu dài vẫn cần Member đồng ý lưu.

Đồng ý hiện tại có scope `conversation_only`: phục vụ tư vấn trong hội thoại. Sao/góp ý cuối không được gửi vào prompt phân tích hoặc câu hỏi AI. Không tự chuyển các phản hồi này sang kho nghiên cứu độc lập, không backfill phản hồi cũ và không xuất dữ liệu học sinh bằng endpoint công khai.

Để không yêu cầu lại 5 câu khi mở hội thoại mới, trình duyệt giữ một pointer response/session có thời hạn, theo đúng UID. Server luôn GET kiểm owner trước khi kế thừa; bản sao giữ response_id gốc, không tính thành phản hồi nghiên cứu mới. Pointer không là chứng cứ đăng nhập, không chứa câu trả lời. Nếu phiên gốc đã hết hạn, người dùng vẫn được chat không khảo sát.

## Phần cần duyệt trước khi thực hiện

Kho nghiên cứu bền vững cần tách thời hạn và quyền khỏi hội thoại tạm. Đề xuất bảng mới `bee_survey_responses` trên **database Neon của Preview hiện có** sau khi đối chiếu read-only đúng project/branch/role. Không tạo database/project mới, không thay DATABASE_URL, không áp dụng Production trong nhiệm vụ này.

| Trường đề xuất | Mục đích |
|---|---|
| response_id UUID PRIMARY KEY | Idempotency, một phản hồi duy nhất dù kế thừa qua nhiều hội thoại |
| completed_at TIMESTAMPTZ | Thời điểm server ghi hoàn thành |
| survey_version SMALLINT | Phiên bản câu hỏi/phương án |
| selections JSONB | Đủ 5 lựa chọn, index theo ngân hàng câu hỏi có phiên bản |
| open_answers JSONB | Đủ 5 ý kiến mở, có giới hạn độ dài |
| rating SMALLINT NULL | 1–5 hoặc không đánh giá |
| feedback TEXT | Góp ý cuối, giới hạn2000 ký tự |
| consent JSONB | Mục đích nghiên cứu, phiên bản nội dung đồng ý, thời điểm chấp nhận |
| owner_key TEXT | Mã giả danh HMAC ở server để hỗ trợ rút lại/xóa; không xuất UID/email |
| expires_at TIMESTAMPTZ | Thời hạn xóa; **đề xuất90ngày**, chưa được xác nhận |

Không foreign-key tới hội thoại tạm vì TTL khác nhau; không xóa/sửa chat khi thu hồi phản hồi nghiên cứu. Không tạo tính năng Hồ sơ hướng nghiệp. SQL đề xuất chỉ để review: `docs/bee-survey-research-proposal.sql`; chưa chạy.

## Quyền và sự đồng ý

- Cần người quản lý xác nhận mục đích, nội dung đồng ý phù hợp độ tuổi và quy trình chấp thuận của nhà trường/phụ huynh khi cần. Không coi việc chọn khảo sát tư vấn là đồng ý nghiên cứu.
- Chỉ ghi kho nghiên cứu khi có lựa chọn riêng, không tích sẵn, chấp nhận không tham gia mà vẫn dùng toàn bộ chat/khảo sát tư vấn.
- Chỉ Firebase token đã xác minh từ server và UID trong allowlist quản trị/nghiên cứu đã được người dùng cấp quyền mới được đọc thống kê/raw text/export. Không dùng vai trò QA, claim do client gửi hoặc ẩn nút để thay backend authorization.
- Chưa có danh sách quản lý được xác nhận. Không tự cấp quyền. Hiện **không mở endpoint xem toàn bộ phản hồi hoặc export**.
- Danh sách phải phân trang, lọc khoảng ngày/version/rating, mặc định chỉ thống kê. Raw ý kiến và export cần quyền riêng; audit chỉ ghi thao tác/số dòng, không ghi nội dung trả lời hay credentials.
- CSV UTF-8 cho Excel cần chống formula injection cho dữ liệu mở; không xuất UID, email, owner_key, token hoặc lịch sử chat. Mô-đun định dạng/kiểm quyền được chuẩn bị riêng, chưa nối vào dữ liệu toàn hệ thống.
- Chỉ khi truy vấn kho thật trả0dòng mới hiển thị “Chưa có phản hồi”. Khi chưa có schema/quyền, hiển thị trạng thái chưa bật/BLOCKED; không dùng kết quả demo để giả dữ liệu.

## Rủi ro và rollback

DDL additive trong transaction, lock_timeout3s, statement_timeout30s; nếu có lỗi trước commit thì ROLLBACK, không thay bảng cũ. Với role DB hiện có, API vẫn phải kiểm quyền server kể cả khi role owner có thể bỏ qua RLS. Không tự GRANT quyền rộng để build chạy.

Sau triển khai thử, kiểm bằng dữ liệu QA tổng hợp, owner boundary, consent, quota8 không đổi, zero duplicate response, quyền export và xóa có chủ đích. Nếu phải rollback code: tắt writer/API quản lý và trở về commit UI trước; giữ bảng/dữ liệu đã thu thập ở chế độ không dùng. Không DROP bảng có phản hồi, không reset Neon/quota hoặc xóa chat để rollback.

## Cần người dùng duyệt

1. Thêm đúng một bảng trên Neon Preview hiện có; Production chưa được phép thay đổi.
2. Mục đích/nội dung đồng ý nghiên cứu và thời hạn lưu (đề xuất90ngày).
3. Những người quản lý/UID cụ thể được cấp quyền xem thống kê, xem ý kiến và xuất dữ liệu.

Các phần này chưa hoàn thành và không được ghi PASS trước khi có phê duyệt, quyền DB và kiểm thử thực tế.
