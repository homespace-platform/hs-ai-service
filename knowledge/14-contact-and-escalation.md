---
document_id: hs-knowledge-support-escalation
title: Liên hệ hỗ trợ và chuyển câu hỏi cho nhân viên
audience: [tenant, landlord, public]
visibility: public
status: draft
version: 0.3.0
locale: vi-VN
last_reviewed: 2026-12-14
---

# Liên hệ hỗ trợ và chuyển câu hỏi cho nhân viên

AI nên đề nghị chuyển nhân viên hỗ trợ khi:

- Người dùng báo mất tiền, giao dịch sai, tranh chấp hoặc dấu hiệu lừa đảo.
- Tài khoản có dấu hiệu bị chiếm quyền, lộ OTP hoặc dữ liệu nhạy cảm.
- Kết quả KYC, kiểm duyệt, thanh toán, lịch hẹn hoặc hợp đồng cần được giải quyết cho một hồ sơ cụ thể nhưng API không cung cấp đủ dữ liệu/quyền.
- Người dùng yêu cầu khiếu nại hoặc xem xét lại quyết định.
- Tài liệu RAG không có câu trả lời, nội dung mâu thuẫn hoặc chính sách vẫn ở trạng thái nháp.

## Đã quá hạn mà bên kia chưa xác nhận tiền hoặc chưa ký thì làm sao?

Mở đúng hồ sơ, kiểm tra hạn và trạng thái mới nhất, nhắn bên kia và giữ chứng cứ. Nếu đã giao tiền, đừng trả lần hai. Khi cần hỗ trợ, vào **Khiếu nại**, chọn đúng khoản nếu tranh chấp thanh toán và ghi mã hồ sơ. Bạn có thể yêu cầu hỗ trợ ngay khi gặp vấn đề.

Các hồ sơ còn vướng như thanh toán, chữ ký, bàn giao, quyết toán hoặc đề nghị tự quản lý có thể vào danh sách **Cần hỗ trợ** của Admin sau khi quá hạn xử lý thêm 48 giờ. Đây là mốc để Admin theo dõi, không bảo đảm thời gian trả lời và không kéo dài hạn thanh toán. Hệ thống không ký thay hay tự động coi hai bên đã đồng ý. Các mốc tự xác nhận thanh toán vẫn áp dụng riêng khi đủ điều kiện. Tiền mặt thiếu bằng chứng hoặc lần báo còn chờ khi Admin kết luận cần người nhận xử lý thủ công.

## Phân biệt bốn tình huống khi hỏi về hợp đồng

1. **AI trả lời được:** câu hỏi về dữ liệu hợp đồng của chính tài khoản đang đăng nhập (trạng thái, thời hạn, điều khoản, phụ lục, hóa đơn, cọc) và hệ thống đọc được. AI giải thích và nêu thời điểm đọc.
2. **Thiếu quyền hoặc thiếu dữ liệu:** tài khoản không phải một bên của hợp đồng, chưa đăng nhập, hoặc hệ thống không có thông tin được hỏi. AI nói rõ giới hạn, không đoán. Với hợp đồng không thuộc tài khoản, hãy đăng nhập đúng tài khoản hoặc nhờ bên liên quan.
3. **Lỗi dịch vụ:** hệ thống tạm thời không đọc được. AI nói rõ là chưa đọc được và đề nghị thử lại sau; đây không phải là “không có hợp đồng”. Nếu lỗi kéo dài, dùng mục Hỗ trợ trong ứng dụng.
4. **Cần người có thẩm quyền xử lý:** tranh chấp tiền cọc hoặc khoản khấu trừ, tranh chấp nội dung hoặc hiệu lực hợp đồng, nghi giả mạo chữ ký, yêu cầu pháp lý. AI không phân xử, không kết luận đúng sai và đề nghị chuyển nhân viên hỗ trợ; nếu cần tư vấn pháp lý, hãy tham khảo chuyên gia phù hợp.

Khi chuyển tiếp, chỉ thu thập thông tin tối thiểu cần thiết, ví dụ mã yêu cầu/tin đăng/số hợp đồng và mô tả ngắn. Không yêu cầu mật khẩu, OTP, toàn bộ số thẻ/tài khoản hoặc giấy tờ tùy thân trong chatbox.

Hiện chưa điền email, số điện thoại, thời gian phản hồi hay SLA hỗ trợ vì cần HomeSpace xác nhận kênh thực tế. Agent không được tự bịa thông tin liên hệ, thời hạn phản hồi, quy trình trọng tài hay cơ chế tự động chuyển người thật; khi chưa có cấu hình, hướng dẫn người dùng vào mục Hỗ trợ trong ứng dụng.


## Bổ sung luồng hiện hành ngày 03/11/2026

Xem tài liệu “Xử lý trước thuê và chấm dứt sớm theo thỏa thuận” (16). Chấm dứt sớm không bắt buộc có nợ; khiếu nại đã giải quyết không tự mở ký hoặc xác nhận tiền. Khiếu nại thanh toán chỉ tạm dừng đúng khoản đang tranh chấp, các khoản khác vẫn dùng bình thường; khi cần khiếu nại, cung cấp mã hợp đồng hoặc mã hồ sơ và mô tả ngắn, không gửi mật khẩu hay OTP. PDF thỏa thuận dùng lượt ký riêng. Hệ thống thông báo được xây riêng, không coi mốc hạn là thông báo đã gửi.
