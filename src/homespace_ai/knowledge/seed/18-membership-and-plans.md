---
document_id: hs-knowledge-membership
title: Gói hội viên, lượt đăng tin và thanh toán gói
audience: [landlord]
visibility: public
status: draft
version: 0.1.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Gói hội viên, lượt đăng tin và thanh toán gói

## Gói hội viên của HomeSpace là gì?

Gói hội viên (còn gọi "Gói hội viên & Lượt đăng tin") dành cho chủ nhà. Gói quy định bạn được gửi duyệt bao nhiêu tin đăng cho thuê. Người thuê không cần mua gói. Lưu nháp và chỉnh sửa tin luôn miễn phí; chỉ khi gửi duyệt tin mới hoặc đăng lại / gửi duyệt lại tin mới cần 1 lượt đăng khả dụng.

## Các gói có giá và giới hạn thế nào?

Theo hệ thống hiện tại (giá bằng VNĐ, đã gồm thuế theo quy định):

| Gói | Lượt đăng tin | Thời hạn | Giá |
|---|---|---|---|
| Free (Gói Miễn Phí) | 3 lượt, hồi lại mỗi 30 ngày | Trọn đời | 0 đ |
| Starter (Gói Khởi Đầu) | 10 lượt | 30 ngày | 49.000 đ |
| Pro (Gói Chuyên Nghiệp), nhãn "Phổ biến nhất" | 30 lượt | 30 ngày | 129.000 đ |
| Business (Gói Doanh Nghiệp), nhãn "Quy mô lớn" | 100 lượt | 30 ngày | 349.000 đ |

Mua thêm lượt lẻ: 8.000 đ mỗi lượt, mua từ 1 đến 10 lượt mỗi đơn, mỗi lượt dùng được trong 90 ngày kể từ lúc mua, quá hạn sẽ mất. Trang hiển thị giá lấy từ máy chủ; nếu khác bảng này thì lấy theo trang.

## Gói Free hoạt động ra sao?

Mọi tài khoản có gói Free: 3 lượt miễn phí mỗi chu kỳ 30 ngày, tính từ ngày tạo tài khoản, hồi lại tự động và không cộng dồn lượt chưa dùng. Trang gói hiển thị "Hồi lượt vào ..." cho thời điểm hồi.

## Khi nào lượt đăng bị trừ?

- Tạo tin, lưu nháp, chỉnh sửa: không trừ.
- Gửi duyệt tin mới hoặc đăng lại: giữ chỗ 1 lượt (trang hiển thị "lượt đang giữ chỗ cho tin chờ duyệt"). Lượt chỉ bị tiêu khi tin được duyệt; nếu tin không được duyệt, lượt được trả lại.
- Lượt gói được dùng trước, hết mới dùng lượt mua thêm (ưu tiên lượt sắp hết hạn trước). Gói trả phí hết lượt không tự quay về lượt Free.
- Hết lượt khả dụng: hộp thoại "Không đủ lượt đăng tin khả dụng" hiện ra. Bản nháp vẫn được giữ; bạn có thể bấm "Chỉ lưu tin nháp (Miễn phí)", "Lưu nháp & Mua thêm lượt", "Lưu nháp & Mua gói đăng tin", "Mua thêm lượt" hoặc "Mua / Nâng cấp gói hội viên".

## Gói hết hạn thì tin đã đăng có bị ẩn không?

Không. Tin đang hiển thị vẫn công khai đến hết thời hạn hiển thị riêng của tin đó, kể cả khi gói hội viên đã hết hạn. Hệ thống gửi thông báo "Gói thành viên sắp hết hạn" (trước hạn khoảng 3 ngày) và "Gói thành viên đã hết hạn". Muốn tiếp tục đăng tin mới, mua gói hoặc mua thêm lượt, hoặc dùng lượt Free khi chu kỳ hồi lại.

## Làm sao để mua hoặc nâng cấp gói trên web?

1. Đăng nhập. Mở menu tài khoản chọn "Gói hội viên & Lượt đăng", hoặc trên thanh điều hướng Dashboard của chủ nhà chọn "Gói hội viên & Lượt đăng" (đường dẫn /dashboard/membership). Bảng giá công khai cũng xem được ở trang /membership không cần đăng nhập.
2. Xem thẻ trạng thái (tên gói, "Lượt gói còn", "Hạn gói", "Lượt mua thêm") rồi chọn thẻ gói muốn mua. Nút có thể là "Mua gói Starter", "Nâng cấp lên Pro", "Nâng cấp chỉ ... ₫" (ưu đãi 24 giờ) hoặc "Mua lại ...". Chưa đăng nhập thì nút là "Đăng nhập để mua ...".
3. Hộp thoại "Xác nhận đơn hàng hội viên" hiện báo giá do máy chủ tính: gói hiện tại, gói mới, số tiền thanh toán, số lượt sau thanh toán, thời hạn. Đọc kỹ cảnh báo "Cảnh báo thay thế gói — Không cộng dồn lượt cũ" nếu có.
4. Chọn "Phương thức thanh toán": SePay hoặc MetaMask (Sepolia ETH) (xem phần dưới).
5. Bấm "Thanh toán ... qua SePay" (hoặc "qua MetaMask"). Với SePay, trình duyệt chuyển sang cổng thanh toán SePay để trả bằng chuyển khoản QR hoặc theo các cách cổng đó cung cấp.
6. Sau khi trả, bạn được đưa về trang kết quả. Trang tự kiểm tra với máy chủ; khi xong sẽ hiện "Kích hoạt gói hội viên thành công!". Chỉ máy chủ xác nhận mới tính là đã thanh toán, không dựa vào địa chỉ trang.

Nếu nút bị khóa hoặc báo "Cần cập nhật: ...", bạn chưa đủ "hồ sơ đầy đủ" (gồm KYC và tài khoản ngân hàng); xem tài liệu 02 và 17. Việc mua gói chỉ do tài khoản có quyền mua gói thực hiện.

## Làm sao để mua gói trên ứng dụng di động?

1. Mở menu tài khoản, chọn "Gói hội viên & Lượt đăng".
2. Chọn gói, kiểm tra hộp thoại "Xác nhận đơn hàng hội viên", chọn SePay, bấm "Thanh toán ... qua SePay". Ứng dụng mở cổng SePay để thanh toán rồi kiểm tra kết quả.
3. Thanh toán bằng Sepolia ETH trên ứng dụng hiện đang tắt ("Tạm tắt trên ứng dụng, vui lòng thanh toán trên web").
4. Bấm "Làm mới" để cập nhật thông tin gói.

## Nâng cấp trong 24 giờ đầu và đổi gói

- Trong 24 giờ kể từ lần mua gói trả phí đầu tiên, nâng cấp lên gói cao hơn chỉ trả phần chênh lệch giá; lượt được tính lại từ đầu theo định mức gói mới, tin đang chờ duyệt vẫn giữ lượt.
- Sau 24 giờ, mua gói mới tính nguyên giá và kết thúc lượt gói cũ chưa dùng. Các gói thay thế nhau, không cộng dồn.
- Không hạ xuống gói thấp hơn khi gói hiện tại còn hạn ("Đang sử dụng gói cao hơn").
- Mua lại cùng gói chỉ được khi đã dùng hết lượt gói ("Mua lại được khi đã dùng hết lượt gói").
- Lượt mua thêm được giữ nguyên khi đổi gói.

## Làm sao để mua thêm lượt đăng tin?

1. Ở trang gói hội viên, bấm "Mua thêm lượt" (ở thẻ trạng thái, hoặc từ hộp thoại hết lượt).
2. Trong hộp thoại "Mua thêm lượt đăng tin", chọn "Số lượt" (1 đến 10), xem "Tổng thanh toán".
3. Chọn phương thức và bấm "Thanh toán ... qua SePay". Nếu thấy dòng "Gói Starter (...) rẻ hơn số lượt bạn đang chọn", cân nhắc mua gói Starter thay vì mua lẻ.

## Thanh toán bằng SePay (QR) và bằng Sepolia ETH khác nhau thế nào?

- SePay: cổng thanh toán và chuyển khoản QR, chạy thật trên web và ứng dụng. Gói tự kích hoạt sau khi máy chủ nhận xác nhận giao dịch từ SePay.
- Sepolia ETH (MetaMask): chỉ trên web, dạng thử nghiệm (nhãn "Thử nghiệm"). Sepolia ETH là tiền thử nghiệm, không có giá trị thị trường. Các bước: hệ thống chuyển bạn đến trang "Thanh toán hội viên bằng Sepolia ETH", bấm "Kết nối MetaMask và lấy báo giá", kiểm tra ví trả, ví nhận, số ETH (cộng phí gas) và hạn báo giá, rồi bấm "Xác nhận giao dịch trong MetaMask". Hệ thống cần ít nhất 3 block xác nhận; không chuyển ETH lần nữa trong lúc chờ, dùng "Kiểm tra lại".
- Đơn chưa thanh toán chỉ có hiệu lực 15 phút.

## Tôi lỡ bấm thanh toán hai lần hoặc trả trùng thì sao?

- Mỗi tài khoản chỉ có một đơn chờ thanh toán còn hiệu lực: bấm nhiều lần hoặc mở nhiều tab với cùng gói và cùng cổng sẽ trả về cùng một đơn. Đang có đơn chờ, trang hiện "Bạn đang có đơn chờ thanh toán – tiếp tục thanh toán đơn này" với nút kiểm tra đơn (hộp thoại web "Kiểm tra trạng thái đơn đang chờ", di động "Tiếp tục thanh toán đơn"). Chọn món khác thì đơn cũ bị hủy trước.
- Nếu bạn vừa thanh toán đúng món đó trong vòng 10 phút, hệ thống hỏi lại: "Bạn vừa thanh toán gói này lúc HH:mm. Nếu vẫn muốn mua thêm, hãy xác nhận lại." với nút "Hủy" và "Vẫn mua thêm".
- Mỗi mã giao dịch chỉ được áp dụng một lần. Nếu một giao dịch thứ hai trả cho đơn đã thanh toán, khoản đó được ghi nhận là "trả thừa", bạn nhận thông báo "Đã nhận khoản trả thừa" và một biên nhận loại "Trả thừa – sẽ được hoàn lại". Hãy liên hệ hỗ trợ (tài liệu 14) nếu cần hỏi tiến độ hoàn tiền; hệ thống không tự hứa thời gian.
- Trả tiền muộn sau khi đơn bị hủy hoặc hết hạn vẫn được áp dụng cho tài khoản nếu đủ điều kiện, nên không cần trả lại lần nữa.
- Hủy đơn chờ: ở trang kết quả bấm "Hủy đơn hàng" rồi "Xác nhận hủy đơn HomeSpace". Thao tác này chỉ hủy đơn trên HomeSpace, không hoàn lại tiền đã bị trừ ở cổng thanh toán.

## Đơn của tôi không thành công / thanh toán xong nhưng gói chưa kích hoạt?

1. Mở lại trang kết quả (hoặc "Gói hội viên & Lượt đăng") và bấm "Kiểm tra lại trạng thái" hoặc "Làm mới"; trang tự kiểm tra nhiều lần.
2. Kết quả có thể là "Đơn hàng đang được xử lý", "Giao dịch không thành công", hoặc "Đơn hàng hội viên đã được hủy". Nếu không thành công, bấm "Chọn lại gói & Thanh toán lại".
3. Nếu bị trừ tiền mà gói chưa lên sau vài phút, giữ ảnh chụp giao dịch và mã đơn hàng, liên hệ hỗ trợ.

## Biên nhận gói hội viên xem và tải ở đâu?

Mỗi giao dịch gói hoặc lượt mua thêm đã thanh toán có một biên nhận riêng, tạo ngay khi thanh toán thành công.

1. Web: mở menu "Lịch sử thanh toán" trong Dashboard (/dashboard/invoices), chọn tab "Gói hội viên". Hoặc ở trang kết quả thanh toán bấm "Xem biên nhận".
2. Mỗi dòng ghi tên gói, số biên nhận, cổng thanh toán, ngày, số tiền, trạng thái ("Đã thanh toán"), cùng nút "Xem" và "Tải PDF".
3. Bấm "Xem" để mở "Chứng từ thanh toán" dạng PDF, có thể in. Nếu PDF chưa sẵn ("Đang tạo PDF") thì chờ ít phút; nếu "PDF chưa tạo được" bấm "Thử tạo lại PDF".
4. Ứng dụng di động: màn hình "Lịch sử thanh toán" có phần biên nhận gói hội viên (tiêu đề "Biên nhận gói hội viên").
5. Hệ thống cũng gửi email kèm biên nhận PDF khi gói được kích hoạt hoặc khi nhận khoản trả thừa (email này luôn gửi, không phụ thuộc cài đặt thông báo).

## Hạn dùng và gia hạn

- Gói trả phí có hạn 30 ngày từ lúc kích hoạt. Không có tự động gia hạn: muốn tiếp tục, mua lại. Mua lại cùng gói khi còn lượt thì bị chặn; mua khi đã dùng hết lượt hoặc sau khi hết hạn.
- Xem "Hạn gói" ở thẻ trạng thái. Lượt mua thêm có "Hạn gần nhất" riêng, dùng trong 90 ngày.
- Tài khoản quản trị có lượt không giới hạn; chủ nhà thường không thuộc nhóm này.
