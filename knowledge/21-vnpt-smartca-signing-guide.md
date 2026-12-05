---
document_id: hs-knowledge-vnpt-smartca-signing-guide
title: Hướng dẫn ký số bằng VNPT SmartCA trên HomeSpace
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.1.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Hướng dẫn ký số bằng VNPT SmartCA trên HomeSpace

Tài liệu này dành cho người chưa từng nghe tới VNPT SmartCA. Nội dung mô tả cách HomeSpace đang hoạt động; đây không phải tư vấn pháp lý. Trạng thái ký của một hợp đồng cụ thể phải đọc từ hệ thống khi người dùng đã đăng nhập, không suy ra từ tài liệu này.

## VNPT SmartCA là gì?

VNPT SmartCA là dịch vụ **chữ ký số từ xa** do VNPT cung cấp. Thay vì cắm USB token, người dùng có một chứng thư số gắn với danh tính (căn cước công dân, CCCD) lưu trên hệ thống của nhà cung cấp, và **xác nhận mỗi lần ký bằng ứng dụng VNPT SmartCA trên điện thoại**. HomeSpace gửi yêu cầu ký đến VNPT; bạn mở ứng dụng SmartCA, kiểm tra và xác nhận; kết quả được gắn vào file PDF hợp đồng.

HomeSpace là bên sử dụng dịch vụ này để ký hợp đồng thuê, hợp đồng cọc, phụ lục, văn bản gia hạn và một số văn bản thỏa thuận. HomeSpace không phát hành chứng thư số cho bạn.

## Chữ ký số SmartCA có giá trị pháp lý không?

Chữ ký số do nhà cung cấp dịch vụ chứng thực chữ ký số cấp là loại chữ ký điện tử mà pháp luật Việt Nam có quy định riêng. Tuy nhiên HomeSpace không cam kết kết quả pháp lý của từng tranh chấp cụ thể. Khi cần xác định giá trị pháp lý cho một vụ việc, hãy hỏi chuyên gia pháp lý hoặc cơ quan có thẩm quyền. HomeSpace chỉ bảo đảm quy trình: PDF được ký đúng bản, mỗi chữ ký được kiểm tra trước khi hợp đồng được ghi nhận là đã ký.

## Làm sao để có tài khoản và chứng thư VNPT SmartCA?

- Chứng thư SmartCA do **VNPT** cấp, không phải HomeSpace. Bạn đăng ký qua kênh của VNPT (ứng dụng VNPT SmartCA hoặc điểm giao dịch VNPT) và hoàn tất xác thực danh tính bằng CCCD của chính bạn.
- HomeSpace không công bố phí, gói cước hay thời hạn của chứng thư. Hỏi trực tiếp VNPT để biết chi phí và điều kiện hiện hành.
- Các bước đăng ký thường gặp do VNPT công bố (có thể thay đổi, luôn kiểm tra tại smartca.vnpt.vn hoặc tổng đài VNPT 18001260):
  1. Cài ứng dụng **VNPT SmartCA** từ App Store hoặc Google Play.
  2. Chọn đăng ký mới, chụp CCCD còn hạn và khuôn mặt để VNPT xác thực danh tính (eKYC).
  3. Chọn gói, thanh toán nếu có phí, rồi ký hợp đồng dịch vụ điện tử ngay trong ứng dụng.
  4. Chờ VNPT duyệt hồ sơ; thông tin kích hoạt (tên tài khoản, mã kích hoạt) gửi qua SMS hoặc email, nên dùng số điện thoại và email bạn thường xem.
  5. Đăng nhập ứng dụng, nhập mã kích hoạt và đặt mật khẩu/mã PIN để kích hoạt chứng thư.
- Người đã có tài khoản định danh điện tử mức 2 trên **VNeID** cũng có thể bắt đầu đăng ký chứng thư VNPT SmartCA từ mục chứng thư số trong VNeID; điều kiện và ưu đãi do VNPT và cơ quan quản lý VNeID quy định.
- Sau khi đăng ký, cần **kích hoạt chứng thư** trong ứng dụng VNPT SmartCA. Nếu HomeSpace không tìm thấy chứng thư hợp lệ, hệ thống nhắc bạn mở ứng dụng VNPT SmartCA để kích hoạt chứng thư.

## Điều kiện để HomeSpace cho phép bạn ký

Cả chủ nhà và người thuê đều cần:

1. **Đã xác minh danh tính (KYC) trên HomeSpace** ở trạng thái đã xác minh và hồ sơ có số CCCD. Thiếu một trong hai, hệ thống báo "Tài khoản chưa hoàn tất xác minh CCCD — vui lòng hoàn thành định danh trước khi ký số". Xem hướng dẫn xác minh tài khoản ở tài liệu tài khoản và bảo mật.
2. **Có chứng thư SmartCA hợp lệ gắn với đúng số CCCD đó.** HomeSpace tra chứng thư theo CCCD trong hồ sơ của bạn và chỉ chấp nhận chứng thư có thông tin chủ thể khớp với CCCD. Chứng thư đăng ký bằng CCCD khác, hết hạn hoặc chưa kích hoạt sẽ không được chọn.
3. Là **một bên của hợp đồng** (chủ nhà hoặc người thuê của hợp đồng đó).
4. Hợp đồng đang ở bước đến lượt bạn ký và **PDF của bản hiện tại đã sẵn sàng**.

Sau khi ký, HomeSpace kiểm tra lại: chữ ký trong PDF phải hợp lệ và thông tin chủ thể trong chứng thư phải khớp CCCD của người ký. Không khớp thì chữ ký không được ghi nhận.

## Thứ tự ký: chủ nhà ký trước, người thuê ký sau

- **Chủ nhà ký trước** trên PDF hợp đồng. Chủ nhà gửi yêu cầu ký; hợp đồng chuyển sang "Chờ chủ nhà ký" trong lúc chờ xác nhận.
- Khi chữ ký chủ nhà đã được kiểm tra xong, hợp đồng chuyển sang "Chờ người thuê ký". **Người thuê chỉ ký được sau khi chủ nhà ký xong**, và ký trên đúng file PDF đã có chữ ký chủ nhà.
- Khi người thuê ký xong và hệ thống kiểm tra đủ hai chữ ký, hợp đồng chuyển sang "Đang hiệu lực" (hợp đồng cọc hiển thị "Đã ký đủ").
- Người thuê vào mục ký quá sớm sẽ thấy thông báo chờ bên còn lại; không có nút ký để bấm.

## Hợp đồng cọc và hợp đồng thuê khác nhau thế nào khi ký?

- **Hợp đồng cọc** (hợp đồng đặt cọc giữ chỗ): được lập sau khi chủ nhà xác nhận đã nhận tiền cọc. Có thể ký trước ngày vào ở. Khi chủ nhà ký xong, người thuê có cửa sổ ký mặc định 48 giờ; hết hạn thì chủ nhà cần mở lại hạn ký (nút "Mở lại hạn ký cọc cho khách" hiện cho chủ nhà khi hạn đã hết). Ký đủ hợp đồng cọc **chưa** phải là thuê nhà.
- **Hợp đồng thuê**: bản nháp có thể được chuẩn bị sau khi xác nhận cọc, nhưng ký chính thức chỉ mở khi đã đến ngày bắt đầu thuê và đã xác nhận đủ tiền tháng đầu. Nếu chưa đủ điều kiện, hệ thống báo "Chưa đến ngày bắt đầu thuê, chưa xác nhận đủ tiền hoặc đã hết hạn ký. Vui lòng xem tiến trình nhận nhà." Chỉ khi người thuê ký xong và hệ thống kiểm tra đủ hai chữ ký thì hợp đồng thuê có hiệu lực.
- Phụ lục, văn bản gia hạn và thỏa thuận chấm dứt sớm có **lượt ký riêng**; chữ ký của hợp đồng gốc không thay cho các văn bản này. Cũng chủ nhà ký trước, người thuê ký sau.

## Làm sao để ký hợp đồng bằng VNPT SmartCA? (web và ứng dụng di động)

Cách làm giống nhau trên web và ứng dụng HomeSpace trên điện thoại. Cần có điện thoại cài ứng dụng VNPT SmartCA để xác nhận.

1. Đăng nhập HomeSpace. Mở **Hợp đồng cho thuê** (chủ nhà) hoặc **Hợp đồng đi thuê** (người thuê) rồi mở hợp đồng cần ký. Với hợp đồng cọc, bạn cũng có thể ký ngay trong hồ sơ yêu cầu thuê.
2. Vào mục **"Ký số & tài liệu"** của hợp đồng.
3. **Chủ nhà**: nếu hợp đồng đang là bản nháp, kết xuất PDF trước bằng nút "Kết xuất file" (nếu thất bại, bấm "Thử kết xuất lại"). Hợp đồng cọc được hệ thống chuẩn bị sẵn; nếu thiếu PDF, bấm "Kiểm tra / tạo lại tài liệu cọc".
4. Xem PDF ("Xem PDF hợp đồng cọc" hoặc xem bản đang soạn / ký) và đọc kỹ tên các bên, địa chỉ thuê, giá, tiền cọc, thời hạn và các khoản phí.
5. Bấm **"Chọn chứng thư SmartCA"**. Hệ thống tải chứng thư gắn với CCCD của bạn. Nếu có nhiều chứng thư, chọn đúng chứng thư trong danh sách "Chọn chứng thư".
6. Tích ô **"Tôi đã đọc bản PDF và đồng ý ký số hợp đồng này."**
7. Bấm **"Gửi yêu cầu ký tới SmartCA"**. Màn hình báo: "Đã gửi yêu cầu. Mở ứng dụng VNPT SmartCA trên điện thoại để xác nhận."
8. **Mở ứng dụng VNPT SmartCA trên điện thoại, kiểm tra giao dịch (đối chiếu "Mã tài liệu" hiển thị trên HomeSpace) và xác nhận ký trong vòng 5 phút.**
9. Quay lại HomeSpace. Trang tự kiểm tra khoảng 5 giây một lần; có thể bấm "Kiểm tra ngay". Khi xong sẽ hiện "Chữ ký số đã được xác minh và lưu vào PDF hợp đồng."
10. Bạn có thể đóng trang trong lúc chờ: máy chủ HomeSpace vẫn tiếp tục theo dõi kết quả.

Xác nhận trong ứng dụng SmartCA **chưa** làm hợp đồng có hiệu lực. Hợp đồng chỉ chuyển trạng thái sau khi HomeSpace đã gắn chữ ký vào PDF và kiểm tra thành công.

## Các trạng thái yêu cầu ký và cách xử lý

- **Đang chờ bạn xác nhận trên ứng dụng VNPT SmartCA** (đã gửi yêu cầu, chờ xác nhận): mở ứng dụng SmartCA và xác nhận trong 5 phút. Mỗi người chỉ có một yêu cầu ký đang xử lý cho một hợp đồng; gửi lại lúc này sẽ trả về yêu cầu đang chờ.
- **Đã nhận kết quả ký; đang xác minh và lưu PDF**: VNPT đã ký, HomeSpace đang gắn chữ ký vào PDF và kiểm tra. Chờ vài giây đến vài phút, không cần ký lại.
- **Đã ký** (hoàn tất): chữ ký đã được kiểm tra và PDF đã ký được lưu. Chủ nhà ký xong thì lượt tiếp theo thuộc người thuê.
- **Bị từ chối** (bạn hoặc nhà cung cấp từ chối/hủy trong ứng dụng): chưa có chữ ký. Với chủ nhà, hợp đồng quay lại bản nháp; với người thuê, chữ ký chủ nhà vẫn giữ nguyên. Bấm tải lại trạng thái rồi gửi yêu cầu mới nếu muốn ký.
- **Hết hạn** (không xác nhận trong 5 phút): chưa có chữ ký. Gửi yêu cầu ký mới.
- **Thất bại**: có lỗi từ nhà cung cấp hoặc khi gắn chữ ký. Đọc lý do hiển thị. Nếu thông báo yêu cầu đối soát ("Cần đối soát yêu cầu ký cũ với VNPT trước khi gửi lại"), **không gửi yêu cầu ký mới**; liên hệ hỗ trợ HomeSpace để đối soát vì có thể VNPT đã ký.
- **Đã hủy**: yêu cầu bị thay bằng yêu cầu mới (ví dụ khi thử lại). Không cần làm gì thêm.

Lỗi mạng khi kiểm tra trạng thái **không có nghĩa** bạn đã từ chối ký; HomeSpace hiển thị "Chưa đồng bộ được trạng thái ký số. Hãy kiểm tra lại".

## Vì sao tôi không bấm được nút ký / không thấy nút ký?

- Chưa đến lượt bạn: người thuê phải chờ chủ nhà ký xong ("Hợp đồng đang chờ bên còn lại hoàn tất bước ký số").
- Chưa có PDF của bản hiện tại: hiển thị "Cần kết xuất PDF của bản sửa đổi hiện tại trước khi ký."
- Hợp đồng thuê chưa đủ điều kiện: chưa đến ngày bắt đầu thuê, chưa xác nhận đủ tiền, hoặc hết hạn ký; xem tiến trình nhận nhà phía trên.
- Hợp đồng cọc: khoản cọc cần đối soát, hồ sơ không còn cho phép ký, hoặc hồ sơ không yêu cầu đặt cọc (khi đó không có bước ký hợp đồng cọc).
- Nút bị khóa khi chưa chọn chứng thư hoặc chưa tích ô đồng ý.
- Hợp đồng đã hết thời hạn thuê, đã đóng, đã chấm dứt hoặc đã hủy: không còn bước chờ ký số.
- Tính năng SmartCA chưa bật trên hệ thống: màn hình báo kết nối VNPT chưa bật, hãy liên hệ hỗ trợ.

## Câu hỏi thường gặp về lỗi khi ký

### "Không tìm thấy chứng thư số SmartCA hợp lệ gắn với CCCD của bạn"

Chưa có chứng thư, chưa kích hoạt, đã hết hạn hoặc chứng thư gắn với CCCD khác với CCCD trong hồ sơ HomeSpace. Mở ứng dụng VNPT SmartCA để đăng ký hoặc kích hoạt chứng thư, đồng thời kiểm tra CCCD trong hồ sơ HomeSpace khớp với CCCD dùng khi đăng ký SmartCA.

### "Tài khoản chưa hoàn tất xác minh CCCD"

Hoàn thành xác minh danh tính (KYC) trong phần tài khoản trước khi ký.

### "Cổng VNPT SmartCA hiện không khả dụng"

Lỗi tạm thời từ phía nhà cung cấp. Chờ một lúc rồi thử lại. Nếu yêu cầu cũ có thể đã được gửi, kiểm tra trạng thái yêu cầu trước khi gửi lại.

### "Cổng VNPT SmartCA từ chối quyền truy cập — chứng thư không hợp lệ hoặc đã hết hạn"

Chứng thư của bạn có vấn đề. Kiểm tra trạng thái chứng thư trong ứng dụng VNPT SmartCA hoặc liên hệ VNPT.

### "Đã có yêu cầu ký số đang chờ xác nhận"

Bạn đã gửi yêu cầu. Mở ứng dụng VNPT SmartCA để hoàn tất hoặc chờ yêu cầu hết hạn sau 5 phút.

### "Văn bản đã thay đổi trong khi chuẩn bị ký" hoặc "Hợp đồng đã đổi phiên bản trong khi ký"

Nội dung hợp đồng bị đổi giữa chừng. Tải lại, đọc bản mới và ký lại; chữ ký cho bản cũ không được áp dụng cho bản mới.

### "PDF không vượt qua xác minh chữ ký số"

Chữ ký trả về không hợp lệ hoặc không khớp CCCD của người ký. Thường gặp khi đổi điện thoại mà chưa kích hoạt chứng thư số trên thiết bị mới. Yêu cầu chuyển sang thất bại và bạn được ký lại: kích hoạt chứng thư số trên thiết bị đang dùng trước, rồi gửi yêu cầu ký mới. Nếu vẫn lỗi, liên hệ hỗ trợ HomeSpace.

### Tôi đã xác nhận trong app SmartCA nhưng HomeSpace chưa hiện "đã ký"

Chờ HomeSpace gắn chữ ký vào PDF (thường vài giây đến vài phút) và bấm "Kiểm tra ngay". Nếu quá lâu, tải lại trang; nếu trạng thái là thất bại cần đối soát, liên hệ hỗ trợ.

## Vì sao PDF đã ký không thể sửa?

Mỗi chữ ký số được tính trên nội dung của file PDF tại thời điểm ký. Nếu ai đó sửa dù một ký tự, chữ ký không còn khớp và việc kiểm tra thất bại. Vì vậy PDF đã ký là bản cố định: không có chức năng sửa file đã ký. Muốn đổi điều khoản của hợp đồng đã ký, hai bên dùng **phụ lục** (văn bản mới, có lượt ký riêng) hoặc văn bản gia hạn. Bản PDF cũ vẫn được giữ để tra cứu. HomeSpace lưu file đã ký riêng tư và dùng mã băm của file để phát hiện khi file lưu không còn khớp bản đã ký; khi đó file bị chặn xem/tải để đối soát.

## Bằng chứng blockchain là gì (nói đơn giản)?

Sau khi hai bên ký đủ hợp đồng thuê hoặc hợp đồng cọc, HomeSpace có thể ghi **mã băm** (một dãy ký tự đại diện duy nhất cho nội dung file PDF, giống dấu vân tay) lên blockchain. HomeSpace **không đưa nội dung hợp đồng hay dữ liệu cá nhân lên blockchain**, chỉ đưa dấu vân tay. Sau này, ai có file PDF có thể tính lại dấu vân tay và đối chiếu: trùng nghĩa là file không bị sửa kể từ lúc ghi nhận.

- Trong hợp đồng, mục "Bằng chứng blockchain" hiển thị trạng thái như "Đang chờ ghi nhận blockchain", "Đang chờ xác nhận blockchain", "Đã ghi nhận trên blockchain" hoặc "Ghi nhận blockchain chưa thành công", kèm mã băm SHA-256 và liên kết xem giao dịch.
- Tính năng này phụ thuộc cấu hình hệ thống; hợp đồng cũ có thể chưa có bằng chứng ("Chưa có bằng chứng blockchain").
- Chưa có bằng chứng blockchain **không ảnh hưởng** việc PDF đã ký vẫn xem và tải được; bạn không cần ký hay thanh toán lại. Nếu hiện "Ghi nhận blockchain chưa thành công", hệ thống cần kiểm tra; bấm "Kiểm tra lại" hoặc liên hệ hỗ trợ.
- Lỗi kết nối khi kiểm tra không có nghĩa file bị sửa.
