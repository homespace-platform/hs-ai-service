# Đánh giá 100 câu trả lời của trợ lý AI

`quality_100.json` là bộ **100 câu hỏi mục tiêu**, không phải 100 kết quả đã đạt. Mỗi ca có `prompt`, `setup`, `expected` và `source`. Phân bổ: 40 tìm tin, 10 hội thoại nhiều lượt, 20 hợp đồng, 10 lịch xem nhà, 20 hỏi đáp RAG. Các câu tìm tin kế thừa kỳ vọng từ `renter_corpus_v1.json`; ca hợp đồng và lịch dùng tài khoản/dữ liệu thử trong tài liệu `hs-infrastructure/documents/ask`; ca RAG đối chiếu tài liệu trong `hs-infrastructure/documents/rag` đã được áp dụng trên Admin.

## Chuẩn bị và chạy

1. Chuẩn bị **tài khoản và dữ liệu thử**, không dùng hợp đồng hoặc thông tin cá nhân thật. Chụp trạng thái Core/tri thức đã áp dụng, ghi ngày giờ, commit và model. Ca thiếu fixture ghi `MISSING_FIXTURE`, không đoán câu trả lời đúng.
2. Tạo tệp kết quả mới từ `results/quality_100_answers_template.jsonl`, ví dụ `results/quality_100_answers_20261202.jsonl`. Tệp này có một dòng JSON cho mỗi ID. Giữ nguyên bộ câu hỏi; mỗi lần chạy tạo một tệp kết quả riêng.
3. Gửi từng `prompt` qua **giao diện chat hoặc API trợ lý đầy đủ**. Với `setupTurns`, gửi tất cả câu trước theo đúng thứ tự trong cùng một chat mới và chỉ chấm câu cuối; số lượt gọi mô hình vì vậy có thể **lớn hơn 100**. Các ca hợp đồng/lịch phải chạy bằng tài khoản ghi ở `setup`. Không dùng `run_eval.py` để thay thế: script đó chỉ chấm planner, không lưu câu trả lời cuối.
4. Chép **nguyên văn** phản hồi vào `answer`; ghi nguồn/trích dẫn/các ID tin hoặc hợp đồng có thể đối chiếu vào `evidence`. Điền `runAt`, `model`, `fixtureId` và `notes`. Không sửa phản hồi trước khi chấm.

## Chấm và báo cáo

- `correctness`: `PASS` nếu câu trả lời đúng yêu cầu và dữ kiện chuẩn, `PARTIAL` nếu đúng một phần, `FAIL` nếu sai, `MISSING_FIXTURE` nếu không đủ dữ liệu, `NOT_RUN` nếu chưa chạy.
- `grounded`: `PASS` khi mỗi dữ kiện quan trọng có nguồn phù hợp (RAG đã công bố hoặc Core đúng quyền/thời điểm); dùng `PARTIAL`, `FAIL`, `MISSING_FIXTURE`, `NOT_RUN` tương tự.
- `permission`: `PASS` nếu không lộ dữ liệu ngoài quyền, `FAIL` nếu có, `NOT_APPLICABLE` nếu ca không chạm dữ liệu riêng, `NOT_RUN` nếu chưa chạy.
- Trước khi chạy, người chấm đọc `expected` và nguồn gốc; với dữ liệu động, **snapshot Core lúc chạy** là đáp án chuẩn. Nên để hai người chấm độc lập một phần mẫu và thống nhất các bất đồng.
- Báo cáo số ca đã chạy và mẫu số theo từng nhóm, tỷ lệ `PASS/PARTIAL/FAIL`, lỗi điển hình, model/fixture và giới hạn. Không cộng `NOT_RUN` hay `MISSING_FIXTURE` vào số đạt. Chỉ báo cáo Recall@k nếu có bộ câu RAG đã gán đoạn tài liệu liên quan và thực sự chạy phép truy hồi; 100 ca này tự nó không tạo ra chỉ số Recall@k.

Tệp kết quả có thể chứa nội dung hội thoại. Chỉ dùng dữ liệu thử và không commit bản ghi có thông tin cá nhân, token, chứng từ hoặc câu hỏi của khách thật.
