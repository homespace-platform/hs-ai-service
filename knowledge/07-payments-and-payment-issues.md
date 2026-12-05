---
document_id: hs-knowledge-payments
title: Hướng dẫn thanh toán, chứng từ và xử lý sự cố
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.4.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Hướng dẫn thanh toán, chứng từ và xử lý sự cố

HomeSpace hỗ trợ luồng **chuyển khoản trực tiếp** giữa người thuê và chủ nhà theo thông tin hiển thị trên từng yêu cầu thanh toán (ngân hàng, số tài khoản, người nhận, số tiền, nội dung chuyển khoản, mã VietQR). **HomeSpace không phải ví điện tử, không nhận hay giữ tiền thuê/cọc**, không tự trích tiền ngân hàng và chưa hỗ trợ thanh toán từng phần cho hóa đơn. Hóa đơn tháng, hoàn cọc, gia hạn xem tài liệu "Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục".

## Tài liệu này nói gì và không nói gì?

Tài liệu giải thích quy trình **chung**. Nó không cho biết hóa đơn, số tiền, hạn hay trạng thái thanh toán của một hợp đồng cụ thể. Khi bạn đã đăng nhập, trợ lý AI đọc các thông tin đó từ hệ thống cho đúng tài khoản của bạn kèm thời điểm đọc. AI chỉ đọc và giải thích; AI không xác nhận chuyển khoản, không chuyển tiền và không đổi trạng thái thanh toán.

## Các loại khoản thanh toán trong một giao dịch thuê

- **Tiền cọc giữ chỗ:** nếu ngày vào ở còn trong tương lai, được thu riêng sau khi chủ nhà chấp nhận yêu cầu thuê. Chỉ được xem là đã nhận khi chủ nhà xác nhận. Cọc bằng 0 không cần chuyển khoản 0 đồng.
- **Tiền thuê tháng đầu:** mở theo tiến trình nhận nhà, sau bước xác nhận cọc; không cộng lại khoản cọc đã trả. Trường hợp bắt đầu thuê ngay có thể gộp cọc và tháng đầu trong một lần chuyển; khi đó màn hình giải thích số tiền chuyển gốc có cả cọc. Mỗi khoản giữ mã chuyển và chứng từ riêng.
- **Hóa đơn định kỳ:** theo từng kỳ thuê, gồm tiền thuê kỳ kế tiếp, chi phí đã phát sinh của kỳ vừa qua (điện, nước, dịch vụ), có thể có phí chậm thanh toán. Tiền thuê tháng đầu không thu lại trong hóa đơn định kỳ.
- **Khoản hoàn và quyết toán cuối hợp đồng:** hoàn cọc cho người thuê hoặc khoản người thuê còn phải trả, sau khi hai bên đồng ý đề xuất quyết toán.

## Các trạng thái thanh toán nghĩa là gì?

- **"Chưa thanh toán":** đang chờ người trả chuyển khoản.
- **"Đã báo chuyển · chờ xác nhận":** người trả đã gửi chứng từ; đang chờ người nhận xác nhận.
- **"Đã xác nhận":** người nhận xác nhận đã nhận tiền (hoặc hệ thống tự xác nhận khi người nhận không phản hồi quá hạn).
- **"Chứng từ chưa được chấp nhận":** người nhận từ chối chứng từ kèm lý do; người trả có thể gửi lại.
- **"Đã quá hạn":** quá hạn thanh toán mà chưa thanh toán.
- **"Đã hết hạn"** hoặc **"Đã hủy":** yêu cầu không còn hiệu lực.

Báo đã chuyển khoản **không phải** là đã nhận tiền. Cùng nguyên tắc cho hoàn cọc: "đã báo chuyển hoàn" khác với "người thuê đã xác nhận nhận được".

## Làm sao để báo đã chuyển khoản và tải chứng từ?

1. Mở yêu cầu thanh toán: trong hợp đồng, tab **"Thanh toán & cọc"** (hóa đơn tháng ở mục "Hóa đơn thuê"); khoản cọc và tiền tháng đầu hiển thị trong hồ sơ yêu cầu thuê và tab "Thanh toán & cọc". Menu **"Thanh toán"** cũng liệt kê các yêu cầu chuyển khoản.
2. Chuyển khoản đúng **số tiền**, đúng **nội dung chuyển khoản** vào tài khoản người nhận hoặc quét mã VietQR. Có thể bấm sao chép thông tin.
3. Chọn chứng từ (ảnh hoặc PDF, tối đa 15 MB). Trên web chọn **"Chọn tệp trên thiết bị này"**, hoặc tab **"Tải chứng từ từ điện thoại"** để quét mã QR bằng điện thoại, chọn ảnh/chụp biên lai rồi bấm **"Tải chứng từ lên"** (phiên tải có đồng hồ đếm ngược 10 phút). Trên ứng dụng di động có "Chụp ảnh", "Chọn từ thư viện" hoặc "Chọn tệp (PDF)".
4. Bấm **"Tôi đã chuyển khoản"** (nếu bị từ chối trước đó: **"Gửi lại chứng từ"**). **Bắt buộc có chứng từ**, thiếu chứng từ hệ thống báo "Vui lòng tải lên ảnh hoặc tài liệu chứng từ chuyển khoản".
5. Chờ người nhận xác nhận. Người nhận được thông báo để xác nhận ("Cần xác nhận khoản chuyển tiền").

## Người nhận xác nhận hoặc từ chối thế nào, và nếu im lặng thì sao?

Người nhận mở khoản thanh toán, đối chiếu chứng từ với tài khoản ngân hàng của mình rồi bấm **"Xác nhận đã nhận tiền"** (với hoàn cọc người thuê bấm "Xác nhận"), hoặc **"Không chấp nhận chứng từ"** và nhập lý do (bắt buộc).

Nếu người nhận **không phản hồi** trong khoảng **24 giờ** kể từ lúc báo chuyển (không xác nhận cũng không từ chối) và hồ sơ không có khiếu nại đang mở, hệ thống **tự xác nhận** đã nhận tiền sau khi nhắc trước. Với khoản hoàn từ chủ nhà cho người thuê (hoàn cọc), thời hạn im lặng là khoảng **72 giờ**. Chứng từ đã bị từ chối thì không tự xác nhận. Khi tự xác nhận, cả hai bên được thông báo và người trả nhận biên nhận.

## Chứng từ và biên nhận PDF

Mỗi khoản đã xác nhận có một phiếu riêng, giữ nguyên dữ liệu để đối chiếu. Xem ở menu **"Lịch sử thanh toán"**, tab **"Thuê nhà"**: **"Xem hóa đơn PDF"** hoặc **"Tải PDF"**. Khi thanh toán được xác nhận, HomeSpace gửi email kèm biên nhận PDF (vẫn gửi dù bạn đã tắt thông báo email). Gói hội viên có biên nhận riêng ở tab "Gói hội viên" cùng trang.

## Hóa đơn đã phát hành có bị tính lại không?

Không. Mỗi hóa đơn lưu mức giá, phí và điều khoản tại thời điểm phát hành. Phụ lục hoặc thay đổi chính sách về sau không làm hóa đơn đã phát hành bị tính lại. Khoản nợ chuyển sang hóa đơn kỳ sau chỉ được tính ở hóa đơn nhận, không cộng hai lần.

## Phí chậm thanh toán và gia hạn trả hóa đơn

Phạt theo ngày tối đa 5 ngày cho mỗi hóa đơn; phí tạm dừng khi đã báo chuyển khoản chờ xác nhận. Người thuê có thể xin thêm 1–30 ngày trả hóa đơn, chủ nhà quyết định trong 48 giờ; đây không phải gia hạn hợp đồng. Chi tiết, ví dụ và quy trình xử lý quá hạn xem tài liệu hóa đơn.

## Tiền đặt cọc và hoàn cọc

Tiền cọc do người thuê chuyển cho chủ nhà; HomeSpace ghi nhận trạng thái giữ cọc. Khi kết thúc, số hoàn phụ thuộc điều khoản hợp đồng và đề xuất quyết toán mà người thuê đã đồng ý; im lặng không được coi là đồng ý. AI không bảo đảm hoàn cọc, không xác nhận hoàn cọc đã được chuyển và không đổi khoản khấu trừ. Các bước hoàn cọc xem tài liệu hóa đơn và hoàn cọc.

Nếu hồ sơ bị hủy trước khi hoàn tất ký, tiền thực nhận được hoàn theo đề nghị hủy; riêng trường hợp hợp đồng cọc đã ký đủ nhưng hợp đồng thuê chưa ký đủ thì cọc có thể bị chủ nhà giữ còn tiền thuê tháng đầu được hoàn. Xem tài liệu xử lý trước thuê và chấm dứt sớm.

## Nếu thanh toán có vấn đề thì làm gì?

- **Đã chuyển tiền nhưng trạng thái chưa đổi:** giữ chứng từ, kiểm tra xem đã bấm "Tôi đã chuyển khoản" kèm chứng từ chưa, và chờ người nhận xác nhận trong thời hạn nêu trên.
- **Chuyển sai số tiền, sai nội dung hoặc ngân hàng từ chối:** liên hệ ngân hàng và kênh hỗ trợ HomeSpace; không tự gửi thêm tiền "để xác minh". Với hóa đơn tháng, nếu số tiền đã đổi do phí chậm trả, làm mới hóa đơn và chuyển đúng số mới.
- **Chứng từ bị từ chối:** đọc lý do hiển thị, gửi lại chứng từ hợp lệ bằng "Gửi lại chứng từ" hoặc liên hệ người nhận/hỗ trợ.
- **Người nhận chưa có tài khoản ngân hàng mặc định:** hệ thống báo thiếu tài khoản nhận; người nhận cần cài đặt tài khoản ngân hàng mặc định trong phần cài đặt thanh toán (với hoàn cọc, người thuê cần có tài khoản nhận hoàn).
- **Không tải được chứng từ từ điện thoại ("Phiên tải chứng từ đã hết hạn"):** tạo phiên mới (mã QR mới) rồi tải lại.
- **Không đồng ý với số tiền hoặc không giải quyết được với đối phương:** dùng mục **"Khiếu nại & hỗ trợ"**; xem tài liệu liên hệ và chuyển tiếp.
- Không đăng công khai ảnh chứng từ có số tài khoản, số dư hoặc dữ liệu cá nhân.

> Phí, hạn xử lý, quy trình hoàn/hủy và đầu mối giải quyết tranh chấp được mô tả theo hệ thống hiện tại; cần product owner và finance xác nhận trước khi dùng làm cam kết chính thức.
