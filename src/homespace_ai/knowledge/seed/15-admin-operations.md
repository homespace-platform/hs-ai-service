---
document_id: hs-knowledge-admin-operations
title: Hướng dẫn vận hành Admin Portal (từng trang và thao tác)
audience: [admin]
visibility: admin
status: draft
version: 0.2.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Hướng dẫn vận hành Admin Portal

> TÀI LIỆU NỘI BỘ, CHỈ DÀNH CHO ADMIN ĐƯỢC PHÂN QUYỀN. Không trích dẫn trong hội thoại người thuê hoặc chủ nhà.

## Admin Portal có những trang nào và cần quyền gì?

Admin Portal là ứng dụng riêng. Thanh bên chỉ hiện những mục mà quyền của bạn cho phép; vào đường dẫn không đủ quyền sẽ bị chặn.

| Mục thanh bên | Đường dẫn | Quyền cần có |
|---|---|---|
| "Tổng quan" | /dashboard | một trong các quyền xem (tin, người dùng, KYC, khiếu nại, sự cố, thanh toán, hợp đồng, thống kê, sức khỏe hệ thống) |
| "Người dùng hệ thống" | /users | USER_VIEW |
| "Xác minh danh tính" | /users/kyc | KYC_VIEW (nhập thủ công cần KYC_MANAGE) |
| "Vai trò" | /users/roles | ROLE_VIEW (sửa cần ROLE_UPDATE) |
| "Quyền hạn" | /users/permissions | PERMISSION_VIEW |
| "Quản lý tin đăng" | /properties | LISTING_VIEW (duyệt/khóa cần LISTING_MODERATE) |
| "Từ điển mã trường", "Mẫu hợp đồng" | /contracts/fields, /contracts/templates | CONTRACT_TEMPLATE_VIEW (tạo/sửa MANAGE, phát hành PUBLISH) |
| "Hợp đồng hệ thống" | /contracts/all | CONTRACT_VIEW |
| "Xử lý khiếu nại" | /operations/complaints | COMPLAINT_VIEW (xử lý cần COMPLAINT_RESOLVE) |
| "Quản lý tin tức" | /operations/news | ADMIN |
| "Kho tri thức AI" | /operations/knowledge | ADMIN |
| "Thông báo hệ thống" | /operations/notifications | NOTIFICATION_BROADCAST |
| "Cảnh báo vận hành" | /operations/system-alerts | INCIDENT_VIEW |
| "Blockchain Explorer" | /blockchain | BLOCKCHAIN_VIEW |
| "Thống kê số liệu" | /analytics/statistics | STATISTICS_VIEW |
| "Dự báo & AI" | /analytics/ai-forecast | trang trống, chưa có tính năng |
| "Cài đặt" | mở hộp thoại cài đặt | đăng nhập |

Ngoài ra có "Thông báo" (hàng chờ duyệt tin, cần LISTING_VIEW) và "Thông báo cá nhân" (/notifications/feed). Chuông trên thanh trên hiển thị số tin chờ duyệt.

## Admin duyệt tin đăng như thế nào?

1. Mở "Quản lý tin đăng". Dùng các tab trạng thái: "Tất cả", "Chờ duyệt", "Đang hiển thị", "Đang giữ chỗ", "Đã cho thuê", "Tin nháp", "Đã ẩn", "Hết hạn", "Bị từ chối", "Cho thuê ngoài", "Vi phạm". Ô tìm kiếm theo tiêu đề hoặc mã tin, lọc "Từ ngày"/"Đến ngày", sắp xếp theo "Mới gửi duyệt nhất" v.v.
2. Ở dòng tin, bấm "Xem" để mở chi tiết đầy đủ (ảnh, video, thông tin theo loại hình, "Thông tin quản trị", lịch sử trạng thái). Kiểm tra giá, địa chỉ, ảnh, chính sách.
3. Tin "Chờ duyệt": bấm "Duyệt" rồi trong hộp thoại "Phê duyệt tin đăng" bấm "Duyệt tin đăng". Hoặc bấm "Từ chối", nhập lý do (bắt buộc), bấm "Xác nhận từ chối".
4. Tin có bản sửa nội dung chờ duyệt: thao tác "Duyệt"/"Từ chối" áp dụng cho đúng bản sửa đó. Nếu thấy cảnh báo "Không thể tải nội dung gửi duyệt", chỉ nên từ chối hoặc tải lại. Nút "Duyệt" bị mờ nếu tin đang có hồ sơ giữ chỗ/thuê và không phải bản sửa.
5. Tin "Đang hiển thị": "Thuê ngoài" (đánh dấu cho thuê ngoài), "Ẩn" hoặc "Khóa" (khóa vi phạm). Ẩn và khóa bắt buộc nhập lý do tối đa 2000 ký tự.
6. Tin "Vi phạm": "Mở khóa" (về "Chờ duyệt") hoặc "Hiển thị lại" (hiển thị ngay, làm mới thời hạn 30 ngày). Mờ nếu tin có hồ sơ giữ chỗ/thuê.
7. Trang chi tiết có thêm "Chuyển chờ duyệt" cho tin bị từ chối, đã ẩn, hết hạn hoặc cho thuê ngoài.

Quy tắc: không chuyển "Đã cho thuê" bằng tay (do luồng hợp đồng quyết định); tin đang giữ chỗ hoặc có hợp đồng chưa bàn giao được bảo vệ khỏi thao tác ẩn/đăng lại, trừ khóa vi phạm.
## Admin xử lý người dùng và phân quyền như thế nào?

- "Người dùng hệ thống": danh sách có tìm kiếm, lọc "Tất cả trạng thái"/"Đang hoạt động"/"Đã khóa", lọc vai trò.
- "Tạo người dùng": nhập Tên, Họ, tên đăng nhập, số điện thoại, email; tích "Kích hoạt tài khoản ngay" và "Gửi email thông báo mời tham gia"; bấm "Xác nhận tạo".
- Khóa/mở khóa: nút "Khóa tài khoản" hoặc "Mở khóa tài khoản" (không tự khóa tài khoản đang đăng nhập).
- Biểu tượng xem chi tiết mở hồ sơ; "Chỉnh sửa" đổi tên, email, vai trò; "Gửi lại lời mời" gửi lại email kích hoạt (link mới có hiệu lực 12 giờ; phải mở khóa tài khoản trước).
- "Vai trò": mở vai trò, bấm chỉnh sửa, sửa mô tả và bật/tắt quyền rồi "Lưu thay đổi". Vai trò ADMIN bị khóa quyền. Vai trò USER chỉ nhận quyền nhóm "Quyền tính năng người dùng" (đăng tin, đặt lịch, quản lý lịch, tạo/quản lý yêu cầu thuê, quản lý/ký hợp đồng, tạo khiếu nại, mua gói hội viên, yêu thích, gửi KYC); nút "Bật tất cả"/"Tắt tất cả" áp dụng cho nhóm này. Tắt một quyền khiến mọi người dùng thấy "Tính năng này đang bị tạm khóa cho tài khoản của bạn".
- "Quyền hạn": xem danh sách quyền do hệ thống tạo; chỉ sửa được mô tả.

## Admin xác minh KYC và nhập KYC thủ công như thế nào?

1. Mở "Xác minh danh tính" để theo dõi: thẻ "Đã xác minh", "Đang chờ", "Cần xem xét", "Phiên hết hạn". Lọc theo "Trạng thái", "Nhà cung cấp" ("VNPT eKYC" hoặc "Quản trị viên"), "Thời hạn" (đã quá hạn / chờ quá 24 giờ). Bảng chỉ hiện mã tài khoản và trạng thái; admin không xem được CCCD, họ tên hay ảnh giấy tờ của người dùng.
2. Bấm "Xem KYC" ở một dòng (hoặc mở hồ sơ người dùng trong "Người dùng hệ thống") để thấy trạng thái "Đã xác minh" hoặc "Chưa xác minh".
3. Nút "Xác thực KYC thủ công" (cần KYC_MANAGE): nhập CCCD 12 số, họ tên trên CCCD, ngày sinh, giới tính, ngày cấp, ngày hết hạn, nơi cấp, nơi thường trú rồi bấm "Xác thực". Hệ thống ghi nhà cung cấp "Quản trị viên", độ khớp khuôn mặt 100%, mọi kết quả kiểm tra Đạt. Dùng khi cần kiểm thử hoặc xử lý ngoại lệ có căn cứ.
4. Nếu người dùng đã xác minh, nút thành "Xác thực lại KYC (ghi đè)" và ghi đè toàn bộ dữ liệu cũ. CCCD đã dùng cho tài khoản khác sẽ bị từ chối.
5. Có trang /kyc để chính admin tự làm eKYC cho tài khoản của mình.

## Admin quản lý mẫu hợp đồng như thế nào?

1. Mở "Mẫu hợp đồng". Chọn loại văn bản ở ô "Loại văn bản": hợp đồng thuê hoặc hợp đồng đặt cọc. Mỗi loại văn bản và mỗi loại nhà (nhà nguyên căn, căn hộ, phòng trọ) có đúng một mẫu hệ thống.
2. Khi khởi động, hệ thống tự nạp 6 mẫu Word hệ thống (3 hợp đồng thuê và 3 hợp đồng đặt cọc, mỗi loại nhà một) nếu ô đó chưa có mẫu nào; mẫu đã có (kể cả đã lưu trữ) không bị ghi đè. Nếu thiếu, dùng "Tạo mẫu cho loại còn thiếu" và tải lên file Word.
3. Để thay nội dung mẫu: bấm "Chi tiết & Phiên bản" ở mẫu, bấm "Thêm phiên bản Word mới", chọn file .docx, bấm "Tải lên & Phân tích". Hệ thống liệt kê mã trường phát hiện, cảnh báo mã lạ hoặc thiếu trường bắt buộc.
4. Bấm "Xem thử (Test Preview)" để xem PDF với dữ liệu giả lập.
5. Khi không còn cảnh báo, bấm "Xuất bản (Publish)" (cần CONTRACT_TEMPLATE_PUBLISH). Phiên bản mới chỉ áp dụng cho hợp đồng tạo mới; PDF đã ký không bị sửa.
6. "Từ điển mã trường" liệt kê mã chèn trong Word ({{...}}), kiểu dữ liệu, ví dụ, trường bắt buộc; bấm sao chép mã. "Hướng dẫn admin" trong mục hợp đồng có hướng dẫn thiết lập lần đầu và xử lý lỗi.
7. Chủ nhà không tự chọn hay tải mẫu riêng trên giao diện; hợp đồng dùng mẫu hệ thống đã phát hành theo loại nhà. Thiếu mẫu đã phát hành cho loại nhà thì hồ sơ thuê dừng ở trạng thái "Chưa có mẫu hợp đồng phù hợp" cho tới khi admin phát hành.
8. "Hợp đồng hệ thống" liệt kê hợp đồng và hồ sơ cọc, lọc theo trạng thái, mở chi tiết và tài liệu; chỉ để xem.

## Admin xử lý khiếu nại như thế nào?

1. Mở "Xử lý khiếu nại". Lọc "Trạng thái" ("Hai bên trao đổi", "HomeSpace xử lý", "Đã đóng / thống nhất"), "Nhóm", "Chỉ quá hạn".
2. Bấm "Xem khiếu nại" để mở chi tiết, lịch sử và chứng cứ ("Xem chứng cứ 1"…).
3. Nhập căn cứ 10 đến 500 ký tự rồi chọn: "Tiếp nhận khiếu nại", "Yêu cầu bổ sung" (chọn "Người thuê" hoặc "Chủ nhà"), "Gửi trao đổi", "Gửi kết luận lần 1" hoặc "Kết luận lần 2 và đóng hồ sơ".
4. Admin kết luận tối đa 2 lần; lần 2 đóng hồ sơ. Khiếu nại không sửa hợp đồng, không quyết toán, không ghi nhận tiền. Admin là một bên của hợp đồng thì chỉ được xem.

## Admin quản lý tin tức như thế nào?

Mở "Quản lý tin tức": tìm, lọc theo "Bản nháp"/"Đã xuất bản" và danh mục (Thị trường, Pháp lý, Cẩm nang, Đầu tư, Xu hướng). Bấm "Thêm tin mới", nhập tiêu đề, slug, mô tả ngắn, danh mục, ảnh đại diện, nội dung, tags, rồi bấm "Lưu nháp" hoặc "Xuất bản" (xuất bản bắt buộc có ảnh đại diện và nội dung).

## Admin tải tài liệu lên Kho tri thức AI như thế nào?

1. Mở "Kho tri thức AI". Nếu có cảnh báo "Tiến trình nhúng AI (Worker) hiện đang tắt", khởi động worker bằng lệnh hiển thị trên trang rồi bấm "Làm mới trạng thái".
2. Tải hàng loạt: kéo thả hoặc chọn các file .md (tối đa 50 file mỗi lần, 1 MB mỗi file, UTF-8, README.md bị bỏ qua, mỗi file phải có YAML metadata) rồi bấm "Upload và áp dụng". Cùng tên file thì tăng version, kể cả nội dung không đổi; bản mới tự áp dụng sau khi worker xử lý xong, bản cũ vẫn phục vụ nếu xử lý lỗi.
3. Tab lọc: "Tất cả", "Đang dùng cho AI", "Cần duyệt", "Đang xử lý", "Lỗi xử lý", "Lưu trữ". Chọn tài liệu để xem phiên bản AI đang dùng.
4. Sửa trực tiếp: bấm "Chỉnh sửa nội dung", sửa rồi bấm "Lưu và embedding lại". Giữ nguyên YAML, nhất là `visibility`.
5. Nếu tài liệu ở trạng thái bản nháp: bấm "Duyệt nội dung này", sau đó "Xuất bản cho AI sử dụng"; lỗi thì "Thử lại xuất bản". "Sửa thông tin" đổi tiêu đề, danh mục, phạm vi (Công khai hoặc Nội bộ Quản trị).
6. "Tạo lại vector (Reindex)" tính lại vector; nút lưu trữ ẩn tài liệu khỏi AI.
7. "Thử nghiệm hỏi đáp AI": đặt câu hỏi thử với vai trò Khách công khai hoặc Quản trị viên để kiểm tra câu trả lời và trích dẫn. Tài liệu `visibility: admin` chỉ được truy xuất cho vai trò quản trị.
8. Sửa file trên đĩa không tự cập nhật AI; phải upload hoặc lưu qua trang này.

## Admin gửi thông báo toàn hệ thống như thế nào?

Mở "Thông báo hệ thống" (cần NOTIFICATION_BROADCAST). Chọn "Loại thông báo": "Thông thường", "Quan trọng" hoặc "Khẩn cấp". Nhập "Tiêu đề" và "Nội dung", bấm "Gửi đến tất cả người dùng". Email chỉ gửi kèm cho người dùng đã bật Email cho mục Hệ thống. Thao tác gửi tới toàn bộ tài khoản, hãy kiểm tra kỹ nội dung.

## Admin xem thanh toán, hội viên, sức khỏe hệ thống và cảnh báo ở đâu?

- "Tổng quan" gom các nhóm số liệu: tin chờ duyệt, khiếu nại, sự cố, "Thanh toán & chứng từ" (đơn hội viên quá hạn, thanh toán dư chờ hoàn, chứng từ chờ lưu), "Xác minh danh tính", "Doanh thu hội viên", "Hợp đồng & thuê nhà", "Dịch vụ" (trạng thái đăng ký dịch vụ), "Hàng đợi sự kiện", "Công việc quá hạn", "Chất lượng dữ liệu" (ví dụ loại tin chưa có mẫu hợp đồng). Đây là số liệu theo dõi, không có nút xử lý tiền.
- "Cảnh báo vận hành": danh sách sự cố, trạng thái "Cần kiểm tra" hoặc "Đã phục hồi".
- "Thống kê số liệu": báo cáo theo ngày hoặc tháng (người dùng mới, tin gửi duyệt, hợp đồng đã ký, giá trị giao dịch, doanh thu hội viên) với bộ lọc "Từ ngày"/"Đến ngày".
- "Blockchain Explorer": theo dõi bằng chứng hợp đồng và thanh toán hội viên bằng ETH; tìm theo phần đầu mã.
- Đồng bộ tiện ích xung quanh tin đăng (quét địa điểm) có trang riêng trong mã nguồn nhưng không có mục trên thanh bên.
- Hệ thống không có màn hình admin để xác nhận hay hoàn tiền thuê của người dùng; tiền thuê và cọc chuyển trực tiếp giữa người thuê và chủ nhà.

## Cài đặt và hồ sơ admin

Mục "Cài đặt" mở hộp thoại với các phần "Thông tin cá nhân", "Tài khoản và bảo mật", "Tài khoản ngân hàng", "Giao diện", "Thông báo". Đường dẫn /settings hoặc /settings/<phần> mở lại hộp thoại này.

## Nguyên tắc xử lý

- Kiểm tra trạng thái hiện tại trước khi thao tác; ghi rõ căn cứ và lý do khi duyệt, từ chối, ẩn hoặc khóa.
- Chỉ thao tác trong phạm vi quyền; không chia sẻ dữ liệu người dùng ra ngoài mục đích vận hành.
- Tranh chấp thanh toán, nghi ngờ gian lận, yêu cầu dữ liệu cá nhân: chuyển đúng đầu mối theo quy trình đã ban hành.
- Câu trả lời của AI không phải quyết định kiểm duyệt; admin tự kiểm tra dữ kiện trên hệ thống.
