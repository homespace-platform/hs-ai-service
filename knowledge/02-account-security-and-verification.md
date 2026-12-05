---
document_id: hs-knowledge-account-security
title: Tài khoản, đăng nhập, bảo mật và hồ sơ đầy đủ
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.2.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Tài khoản, đăng nhập, bảo mật và hồ sơ đầy đủ

Tài liệu này giải thích cách đăng nhập, quy tắc mật khẩu, "hồ sơ đầy đủ" (bốn việc cần làm trước khi dùng các chức năng chính) và cách xử lý sự cố tài khoản. Hướng dẫn chi tiết từng việc nằm ở các tài liệu riêng: xác minh danh tính (eKYC) ở tài liệu 17, gói hội viên ở tài liệu 18, cài đặt hồ sơ/ngân hàng/thông báo ở tài liệu 19.

## Làm sao để đăng ký và đăng nhập HomeSpace?

HomeSpace dùng một trang đăng nhập chung cho web và ứng dụng di động.

1. Trên web, bấm nút "Đăng nhập" hoặc "Đăng ký" ở thanh trên cùng (trên điện thoại, nút nằm trong menu). Trên ứng dụng di động, mở màn hình đăng nhập của ứng dụng.
2. Trang đăng nhập hiển thị tiêu đề "Đăng nhập tài khoản". Nhập "Tên đăng nhập, email hoặc số điện thoại" và "Mật khẩu", rồi bấm "Đăng nhập". Có thể tích "Ghi nhớ đăng nhập".
3. Nếu chưa có tài khoản, bấm "Đăng ký" (câu "Chưa có tài khoản?") và điền thông tin. Hệ thống yêu cầu xác minh email: bạn sẽ nhận một email có liên kết xác minh, hãy mở liên kết đó.
4. Dưới nút đăng nhập có thể có dòng "Hoặc đăng nhập bằng" với nút đăng nhập qua Google hoặc Facebook (hệ thống được cấu hình cho hai nhà cung cấp này; nút có hiện hay không tùy cấu hình đang chạy).

Các cách đăng nhập hiện có: tên đăng nhập + mật khẩu, email + mật khẩu, số điện thoại + mật khẩu, và Google/Facebook. HomeSpace hiện không có đăng nhập bằng mã OTP gửi về điện thoại. Mật khẩu tối thiểu do trang đăng nhập yêu cầu khi đăng ký; quy tắc khi đổi mật khẩu trong Cài đặt xem phần dưới.

## Tôi quên mật khẩu thì làm sao?

1. Ở trang đăng nhập, bấm "Quên mật khẩu?".
2. Nhập email (hoặc tên đăng nhập) của tài khoản và làm theo email hướng dẫn đặt lại mật khẩu gửi về hộp thư.
3. Nếu không thấy email, kiểm tra thư rác và chắc chắn bạn nhập đúng email đã đăng ký. Không đưa liên kết hoặc mã trong email cho bất kỳ ai, kể cả người tự xưng là nhân viên HomeSpace.

## Phiên đăng nhập hết hạn thì sao?

Theo cấu hình hiện tại, phiên đăng nhập kết thúc khi không hoạt động khoảng 30 phút, hoặc tối đa khoảng 10 giờ liên tục. Khi hết phiên, trang báo "Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại." Chỉ cần đăng nhập lại, dữ liệu của bạn không mất.

## Quy tắc mật khẩu khi đổi trong Cài đặt là gì?

Vào Cài đặt, mục "Tài khoản và bảo mật" (web: /settings/account-security), phần "Thay đổi mật khẩu". Mật khẩu mới phải:

- có ít nhất 8 ký tự;
- có ít nhất một chữ hoa;
- có ít nhất một chữ số;
- có ít nhất một ký tự đặc biệt trong nhóm @ # $ % ^ & + = !;
- trùng với ô "Xác nhận mật khẩu mới".

Bạn phải nhập đúng "Mật khẩu hiện tại". Sau khi đổi thành công, hệ thống tự đăng xuất bạn khỏi thiết bị để đăng nhập lại bằng mật khẩu mới. Các bước bấm cụ thể xem tài liệu 19.

## "Hồ sơ đầy đủ" là gì và vì sao tôi bị chặn khi bấm một nút?

Để dùng các chức năng chính, tài khoản cần đủ bốn mục sau (áp dụng cho cả người thuê và chủ nhà):

| Mục | Cần có gì | Làm ở đâu |
|---|---|---|
| Thông tin cá nhân | Tên, họ và số điện thoại | Cài đặt, "Thông tin cá nhân" |
| Địa chỉ | Địa chỉ đầy đủ (tỉnh/thành, phường/xã, số nhà hoặc đường, đã chọn được vị trí) | Cài đặt, "Thông tin cá nhân", phần "Địa chỉ hiện tại" |
| Tài khoản ngân hàng | Ít nhất một tài khoản ngân hàng đang hoạt động | Cài đặt, "Tài khoản ngân hàng" |
| Xác minh danh tính (KYC) | Đã xác minh CCCD và khuôn mặt thành công | Cài đặt, "Tài khoản và bảo mật" (xem tài liệu 17) |

Chưa đủ bốn mục thì:

- Web hiện một dải thông báo màu vàng ở đầu trang: "Hoàn thiện hồ sơ để sử dụng dịch vụ HomeSpace:" kèm danh sách mục còn thiếu và liên kết "Cập nhật thông tin" dẫn tới mục thiếu đầu tiên. Ứng dụng di động có dải tương tự với nút "Cập nhật thông tin" hoặc "Xác minh danh tính".
- Nút chức năng bị khóa và khi rê chuột (hoặc bấm) hiện "Cần cập nhật:" cùng tên các mục còn thiếu.
- Máy chủ cũng từ chối thao tác với thông báo "Vui lòng cập nhật đầy đủ hồ sơ:" và danh sách mục thiếu.

Các thao tác cần hồ sơ đầy đủ: đăng tin và quản lý tin, chi nhánh/phòng của chủ nhà; gửi yêu cầu thuê, chấp nhận hoặc từ chối yêu cầu thuê; đặt, dời, duyệt, từ chối, hoàn tất lịch xem nhà; tạo, sửa, xem trước, gửi và ký hợp đồng thuê; khởi tạo chữ ký số; mở khiếu nại; mua gói hội viên hoặc mua thêm lượt đăng tin. Việc yêu thích tin (lưu tin) và bắt đầu xác minh KYC thì không bị chặn bởi hồ sơ chưa đầy đủ.

Ngoài ra, một số thao tác còn có kiểm tra KYC riêng, xem tài liệu 17.

## Vì sao tôi thấy "Tính năng này đang bị tạm khóa cho tài khoản của bạn"?

Đây là thông báo khi tài khoản chưa được cấp quyền dùng chức năng đó (ví dụ quyền bị quản trị viên thu hồi). Thông báo này khác với thông báo "Cần cập nhật: ..." của hồ sơ chưa đầy đủ. Nếu bạn nghĩ bị khóa nhầm, liên hệ hỗ trợ (tài liệu 14).

## Tôi có nhận email khi tài khoản thay đổi không?

Một số thay đổi quan trọng (như tài khoản bị khóa hoặc đổi quyền) được ghi nhận nội bộ; hiện chưa có email riêng cho việc đổi mật khẩu hay thay đổi ngân hàng. Hãy tự kiểm tra Cài đặt khi nghi ngờ. Email xác minh tài khoản và email đặt lại mật khẩu do trang đăng nhập gửi.

## Khi gặp sự cố hoặc nghi ngờ tài khoản bị truy cập trái phép

1. Đổi mật khẩu ngay trong Cài đặt, "Tài khoản và bảo mật" (nếu còn đăng nhập được), hoặc dùng "Quên mật khẩu?".
2. Kiểm tra mục "Tài khoản ngân hàng" xem có tài khoản lạ không.
3. Liên hệ hỗ trợ qua email cskh@homespace.id.vn hoặc trang "Trung tâm hỗ trợ" (xem tài liệu 14, 19).
4. Không gửi mật khẩu, mã xác thực, ảnh CCCD hoặc số tài khoản ngân hàng đầy đủ vào khung chat AI hay cho người lạ.

## Khi tài khoản bị vô hiệu hóa

Trang đăng nhập báo "Tài khoản đã bị vô hiệu hóa." Bạn không tự mở lại được; hãy liên hệ hỗ trợ và nêu tên đăng nhập hoặc email.

> Nội dung mô tả hệ thống như đã triển khai; kết quả hoặc trạng thái của một tài khoản cụ thể là dữ liệu cá nhân, trợ lý chỉ có thể tra qua chức năng tra cứu được phân quyền hoặc hướng dẫn người dùng tự xem trong Cài đặt.
