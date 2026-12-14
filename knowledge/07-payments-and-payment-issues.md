---
document_id: hs-knowledge-payments
title: Hướng dẫn thanh toán, chứng từ và xử lý sự cố
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.5.0
locale: vi-VN
last_reviewed: 2026-12-14
---

# Hướng dẫn thanh toán, chứng từ và xử lý sự cố

HomeSpace ghi nhận việc **giao nhận tiền trực tiếp** giữa người thuê và chủ nhà, bằng **chuyển khoản** (có thông tin ngân hàng, số tài khoản, người nhận, số tiền, nội dung chuyển khoản, mã VietQR) hoặc **tiền mặt** (không cần QR). Bên trả và bên nhận phụ thuộc từng khoản: thường người thuê trả chủ nhà, nhưng hoàn cọc hoặc hoàn tiền thì chủ nhà là bên trả. **HomeSpace không phải ví điện tử, không nhận hay giữ tiền thuê/cọc**, không tự trích tiền ngân hàng và chưa hỗ trợ thanh toán từng phần cho hóa đơn. Hóa đơn tháng, hoàn cọc, gia hạn xem tài liệu "Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục".

## Tài liệu này nói gì và không nói gì?

Tài liệu giải thích quy trình **chung**. Nó không cho biết hóa đơn, số tiền, hạn hay trạng thái thanh toán của một hợp đồng cụ thể. Khi bạn đã đăng nhập, trợ lý AI đọc các thông tin đó từ hệ thống cho đúng tài khoản của bạn kèm thời điểm đọc. AI chỉ đọc và giải thích; AI không xác nhận chuyển khoản, không chuyển tiền và không đổi trạng thái thanh toán.

## Các loại khoản thanh toán trong một giao dịch thuê

- **Tiền cọc giữ chỗ:** nếu ngày vào ở còn trong tương lai, được thu riêng sau khi chủ nhà chấp nhận yêu cầu thuê. Chỉ được xem là đã nhận khi chủ nhà xác nhận. Cọc bằng 0 không cần chuyển khoản 0 đồng.
- **Tiền thuê tháng đầu:** mở theo tiến trình nhận nhà, sau bước xác nhận cọc; không cộng lại khoản cọc đã trả. Trường hợp bắt đầu thuê ngay có thể gộp cọc và tháng đầu trong một lần chuyển; khi đó màn hình giải thích số tiền chuyển gốc có cả cọc. Mỗi khoản giữ mã chuyển và chứng từ riêng.
- **Hóa đơn định kỳ:** theo từng kỳ thuê, gồm tiền thuê kỳ kế tiếp, chi phí đã phát sinh của kỳ vừa qua (điện, nước, dịch vụ), có thể có phí chậm thanh toán. Tiền thuê tháng đầu không thu lại trong hóa đơn định kỳ.
- **Khoản hoàn và quyết toán cuối hợp đồng:** hoàn cọc cho người thuê hoặc khoản người thuê còn phải trả, sau khi hai bên đồng ý đề xuất quyết toán.

## Các trạng thái thanh toán nghĩa là gì?

- **"Chưa thanh toán":** đang chờ người trả thanh toán bằng tiền mặt hoặc chuyển khoản.
- **"Đã báo thanh toán · chờ xác nhận":** người trả đã báo đã chuyển khoản (kèm chứng từ) hoặc đã đưa tiền mặt; đang chờ người nhận xác nhận. Chưa phải đã nhận tiền.
- **"Đã xác nhận":** người nhận xác nhận đã nhận tiền (hoặc hệ thống tự xác nhận khi đủ điều kiện và người nhận không phản hồi sau cảnh báo).
- **"Chứng từ chưa được chấp nhận":** người nhận từ chối chứng từ kèm lý do; người trả có thể gửi lại.
- **"Đã quá hạn":** quá hạn thanh toán mà chưa thanh toán.
- **"Đã hết hạn"** hoặc **"Đã hủy":** yêu cầu không còn hiệu lực.

Báo đã chuyển khoản hoặc đã trả tiền mặt **không phải** là đã nhận tiền. Cùng nguyên tắc cho hoàn cọc: "đã báo hoàn" khác với "người thuê đã xác nhận nhận được". Mỗi lần xác nhận áp dụng cho toàn bộ số tiền hiện hành; nếu số tiền đổi, cần tải lại và xem số mới.

## Làm sao để báo đã chuyển khoản và tải chứng từ?

1. Mở yêu cầu thanh toán: trong hợp đồng, tab **"Thanh toán & cọc"** (hóa đơn tháng ở mục "Hóa đơn thuê"); khoản cọc và tiền tháng đầu hiển thị trong hồ sơ yêu cầu thuê và tab "Thanh toán & cọc". Menu **"Thanh toán"** cũng liệt kê các yêu cầu chuyển khoản.
2. Chuyển khoản đúng **số tiền**, đúng **nội dung chuyển khoản** vào tài khoản người nhận hoặc quét mã VietQR. Có thể bấm sao chép thông tin.
3. Chọn chứng từ (ảnh, PDF hoặc MP4, tối đa 15 MB). Trên web chọn **"Chọn tệp trên thiết bị này"**, hoặc tab **"Tải chứng từ từ điện thoại"** để quét mã QR bằng điện thoại, chọn ảnh/chụp biên lai rồi bấm **"Tải chứng từ lên"** (phiên tải có đồng hồ đếm ngược 10 phút). Trên ứng dụng di động có "Chụp ảnh", "Chọn từ thư viện" hoặc "Chọn tệp (PDF)".
4. Bấm **"Tôi đã chuyển khoản"** (nếu bị từ chối trước đó: **"Gửi lại chứng từ"**). **Bắt buộc có chứng từ**, thiếu chứng từ hệ thống báo "Vui lòng tải lên ảnh hoặc tài liệu chứng từ chuyển khoản".
5. Chờ người nhận xác nhận. Người nhận được thông báo để xác nhận ("Cần xác nhận khoản chuyển tiền").

## Người nhận xác nhận hoặc từ chối thế nào, và nếu im lặng thì sao?

Người nhận mở khoản thanh toán, đối chiếu chứng từ với tài khoản ngân hàng của mình rồi bấm **"Xác nhận đã nhận tiền"** (với hoàn cọc người thuê bấm "Xác nhận"), hoặc **"Không chấp nhận chứng từ"** và nhập lý do (bắt buộc).

Nếu người nhận **không phản hồi** trong khoảng **24 giờ** kể từ lúc báo (không xác nhận cũng không từ chối), lần báo có **chứng từ hợp lệ** và khoản đó không có khiếu nại đang mở, hệ thống **tự xác nhận** đã nhận tiền sau khi nhắc trước. Với hoàn cọc hoặc hoàn tiền ban đầu từ chủ nhà cho người thuê, thời hạn im lặng là khoảng **72 giờ**. Các trường hợp **không tự xác nhận**: chứng từ đã bị từ chối; báo tiền mặt **không kèm bằng chứng** (chờ người nhận xác nhận thủ công, quá hạn chỉ nhắc); khoản đang khiếu nại; lần báo còn chờ tại thời điểm Admin phân xử. Khi tự xác nhận, cả hai bên được thông báo và người trả nhận biên nhận.

## Thanh toán bằng tiền mặt

- Bên trả chọn **"Tiền mặt"**, kiểm tra số tiền và giờ giao rồi bấm **"Báo đã trả tiền mặt"**. Có thể đính kèm ảnh, PDF hoặc MP4 (tối đa 15 MB) làm bằng chứng, hoặc bỏ qua. Màn hình báo "Đã báo trả tiền mặt. Đang chờ bên nhận xác nhận."
- Bên nhận mở khoản, bấm **"Xác nhận đã nhận đủ"** hoặc từ chối kèm lý do. Báo trả tiền mặt **không có bằng chứng** thì không bao giờ được tự xác nhận, chỉ bên nhận xác nhận thủ công.
- Tiền mặt không cần quét QR, nhưng hồ sơ vẫn cần tài khoản ngân hàng mặc định như bình thường. Đây là điều kiện chung của hệ thống, không phải vì bắt buộc chuyển khoản.
- Biên nhận PDF ghi đúng phương thức thực tế (tiền mặt hay chuyển khoản).
- Nếu bằng chứng có khuôn mặt hoặc giấy tờ tùy thân, nên che bớt; chỉ gửi tệp bạn được phép chia sẻ.

## Bên nhận đã nhận tiền nhưng bên trả chưa bấm báo

Bên nhận không cần chờ. Mở khoản và bấm **"Tôi đã nhận đủ tiền"** (hoặc **"Xác nhận đã nhận tiền"**), chọn đúng hình thức nhận (**"Bạn đã nhận bằng cách nào?"**: tiền mặt hay chuyển khoản). Khoản được xác nhận ngay, bên trả **không** cần gửi yêu cầu hay thanh toán lại. Mỗi khoản chỉ được ghi nhận một lần; nếu mở ở tab hoặc máy khác thì tải lại để thấy trạng thái mới nhất.

## Khoản đầu kỳ hết hạn nhưng đã giao tiền

Nếu bạn đã giao tiền nhưng yêu cầu đã hết hạn, và hồ sơ vẫn còn được chấp thuận, chủ nhà có thể xác nhận đã nhận đủ, **chọn đúng phương thức thực nhận** (tiền mặt hoặc chuyển khoản) và ghi lý do. Hệ thống yêu cầu chọn phương thức để biên nhận không ghi sai. Nếu không còn thao tác được, giữ lại chứng cứ và mở khiếu nại. **Không trả tiền lần hai.**

## Báo sai rồi gửi lại, nhiều thiết bị

- Nếu bên nhận từ chối lần báo, bên trả có thể báo lại. Lần báo mới là một lần báo **riêng**: chỉ chứng từ của lần hiện tại được hiển thị để quyết định; chứng từ lần bị từ chối vẫn lưu trong lịch sử nhưng **không được dùng lại** làm bằng chứng cho lần mới.
- Khi bên nhận xác nhận hoặc từ chối, hệ thống đối chiếu đúng lần báo họ đang xem. Nếu bên trả đã báo lại ở máy khác, màn hình báo "Khoản thanh toán đã thay đổi. Đóng và tải lại để kiểm tra trước khi tiếp tục." Hãy tải lại rồi xem lần báo mới.
- Nếu sau khi tải tệp mà màn hình báo tệp chưa được ghi nhận, hãy tải lại và kiểm tra chứng từ hiện có trước khi thao tác tiếp, không gửi trùng.

## Khi một khoản đang có khiếu nại

Khi mở khiếu nại nhóm **Thanh toán** và chọn đúng khoản:

- Khoản đó **bị tạm dừng**: không báo trả, không xác nhận hay từ chối, không tự xác nhận, không hủy, không tính thêm phí chậm và không cộng dồn sang kỳ sau. Màn hình ghi "Khoản này đang có khiếu nại. Tạm dừng thanh toán và xác nhận đến khi có kết quả."
- **Các khoản khác vẫn dùng bình thường**: hóa đơn tháng sau vẫn phát hành và thanh toán được; vẫn xem và tải hợp đồng, chat và gửi thêm bằng chứng.
- Sau khi khiếu nại đóng, các thao tác mở lại theo kết luận. **Không truy thu phí chậm** cho những ngày khoản bị tạm dừng.
- Khoản đang giữ chỗ có khiếu nại sẽ không bị hết hạn giữ chỗ hay bị hủy tự động cho đến khi có kết quả.

## Admin đã phân xử khoản có lần báo đang chờ

Bên nhận cần **tự kiểm tra và xác nhận hoặc từ chối** lần báo còn chờ; hệ thống không tự xác nhận trái kết luận. Cảnh báo tự xác nhận cũ không còn tác dụng. Nếu lần báo bị từ chối, bên trả được báo lại với thời hạn riêng. Biên nhận đã chốt không bị viết lại.

## Bên thắng khiếu nại chọn tiếp tục hay chấm dứt

Khi Admin chọn một bên thắng, **chỉ bên thắng** được chọn **tiếp tục** hoặc **chấm dứt** hợp đồng, trong **7 ngày** kể từ lúc có kết luận. Nếu không chọn, hết 7 ngày hợp đồng **tự tiếp tục theo thời hạn cũ**, tiền cọc giữ nguyên, hệ thống ghi lịch sử và thông báo; các khiếu nại sau đó vẫn được xử lý. Nếu bên thắng chọn chấm dứt: chủ nhà thắng thì phần cọc đang giữ chuyển thành đã giữ lại; người thuê thắng thì chủ nhà phải hoàn cọc. Bàn giao nhà và xác nhận nhận hoàn tiền là các bước riêng. Hệ thống không tự chấm dứt hợp đồng hay tự đổi tiền cọc.

## Hỏi nhanh về tiền mặt, hoàn cọc và khiếu nại

### Tôi đưa tiền rồi nhưng quên chụp ảnh thì sao?

Với tiền mặt, vẫn báo được nhưng không có bằng chứng thì chỉ bên nhận xác nhận thủ công, không tự xác nhận. Bạn nên nhắn bên nhận và bổ sung bằng chứng khác (tin nhắn, người làm chứng) nếu có. Với chuyển khoản, chứng từ là bắt buộc: dùng biên lai trong app ngân hàng.

### Chủ nhà đã nhận tiền mặt nhưng khách thuê chưa báo thanh toán thì làm gì?

Nếu đã nhận đủ tiền mặt từ khách thuê nhưng khách chưa bấm báo, chủ nhà mở đúng khoản, kiểm tra số tiền và bấm **Tôi đã nhận đủ tiền**, chọn **Tiền mặt**. Khách không cần báo lại hay trả thêm. Nếu khách đã báo, hãy xử lý lần báo đang chờ. Trong lúc khiếu nại, chờ kết quả rồi kiểm tra lại khoản tiền.

### Tôi là chủ nhà, đã trả cọc nhưng khách không xác nhận?

Mở khoản hoàn cọc và kiểm tra lần báo hiện tại. Đã giao tiền thì đừng trả lại lần hai. Người thuê có thể xác nhận ngay nếu đã nhận đủ. Nếu có bằng chứng hợp lệ và khách im lặng, hệ thống có thể tự xác nhận sau cảnh báo và khoảng 72 giờ. Không tự xác nhận khi thiếu bằng chứng tiền mặt, khoản đang khiếu nại, lần báo bị từ chối hoặc còn chờ khi Admin kết luận. Hãy nhắn khách, giữ chứng cứ và mở khiếu nại nếu không giải quyết được.

### Báo sai rồi gửi lại thì có dùng ảnh cũ không?

Không dùng lại ảnh lần bị từ chối. Chuyển khoản cần chứng từ của lần hiện tại. Tiền mặt có thể báo mà không đính kèm bằng chứng, khi đó bắt buộc người nhận xác nhận thủ công.

### Đang khiếu nại có bị cộng nợ sang tháng sau không?

Khoản đang tranh chấp tạm dừng tính phí chậm và không cộng dồn sang kỳ sau. Hóa đơn khác vẫn phát hành. Nếu đóng rồi mở lại khiếu nại, chỉ các ngày thực sự tranh chấp được loại khỏi thời gian tính phí. Sau kết luận Admin, bên nhận phải tự kiểm tra và xác nhận hoặc từ chối lần báo còn chờ.

### Tôi thắng khiếu nại mà không muốn chấm dứt?

Chọn tiếp tục, hoặc không làm gì: sau 7 ngày hợp đồng tự tiếp tục theo thời hạn cũ, cọc giữ nguyên.

### Hai bên muốn dùng hợp đồng giấy hoặc quản lý ngoài HomeSpace?

Hệ thống hỗ trợ chuyển sang quản lý ngoài HomeSpace khi **cả hai bên đồng ý**, áp dụng từ kỳ tiếp theo; im lặng không phải đồng ý. Các khoản đã phát hành giữ nguyên; tiền thuê kỳ đầu khi bật lại và chi phí trong khoảng dừng do hai bên tự thu xếp. Xem tài liệu 22.

### Ký cọc rồi sao chưa thấy file PDF trong email?

Khi hai bên ký đủ hợp đồng cọc, email thông báo của từng bên kèm PDF cọc đã ký. Khi ký đủ hợp đồng thuê, email kèm cả PDF thuê và PDF cọc, miễn cọc thì chỉ có PDF thuê. Kiểm tra địa chỉ email, tùy chọn nhận email hợp đồng và thư mục thư rác. Nếu thiếu tệp, xem bản ký trong **Ký số & tài liệu** hoặc liên hệ hỗ trợ kèm mã hợp đồng. Không ký lại chỉ vì chưa nhận được email.

## Chứng từ và biên nhận PDF

Mỗi khoản thuê đã xác nhận có biên nhận riêng ghi phương thức thực nhận là tiền mặt hoặc chuyển khoản. Nếu ghi sai, giữ biên nhận và liên hệ hỗ trợ, không trả thêm lần nữa. Xem ở menu **"Lịch sử thanh toán"**, tab **"Thuê nhà"**: **"Xem hóa đơn PDF"** hoặc **"Tải PDF"**. Khi thanh toán được xác nhận, HomeSpace gửi email kèm biên nhận PDF (vẫn gửi dù bạn đã tắt thông báo email). Gói hội viên có biên nhận riêng ở tab "Gói hội viên" cùng trang.

## Hóa đơn đã phát hành có bị tính lại không?

Không. Mỗi hóa đơn lưu mức giá, phí và điều khoản tại thời điểm phát hành. Phụ lục hoặc thay đổi chính sách về sau không làm hóa đơn đã phát hành bị tính lại. Khoản nợ chuyển sang hóa đơn kỳ sau chỉ được tính ở hóa đơn nhận, không cộng hai lần.

## Phí chậm thanh toán và gia hạn trả hóa đơn

Phạt theo ngày tối đa 5 ngày cho mỗi hóa đơn; phí tạm dừng khi đã báo thanh toán chờ xác nhận. Người thuê có thể xin thêm 1–30 ngày trả hóa đơn, chủ nhà quyết định trong 48 giờ; đây không phải gia hạn hợp đồng. Chi tiết, ví dụ và quy trình xử lý quá hạn xem tài liệu hóa đơn.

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
