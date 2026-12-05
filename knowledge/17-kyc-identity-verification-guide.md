---
document_id: hs-knowledge-kyc-guide
title: Hướng dẫn xác minh danh tính (eKYC VNPT)
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.1.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Hướng dẫn xác minh danh tính (eKYC VNPT)

## eKYC và KYC là gì, nói đơn giản?

KYC (Know Your Customer) là bước xác minh bạn là người thật, đúng với giấy tờ. eKYC là cách làm hoàn toàn trên điện thoại hoặc máy tính: bạn chụp hai mặt căn cước công dân (CCCD) và quay/chụp khuôn mặt bằng camera. HomeSpace dùng dịch vụ eKYC của VNPT để kiểm tra giấy tờ có thật không và khuôn mặt có khớp với ảnh trên CCCD không. Bạn không cần mang giấy tờ đến đâu cả. Mục "Nhà cung cấp xác minh" trên web hiện chỉ có "VNPT eKYC" dùng được; "FPT AI eKYC" và "Viettel AI eKYC" ghi "Sắp ra mắt".

## Vì sao HomeSpace bắt xác minh danh tính?

Để cả người thuê và chủ nhà biết đối phương là người thật, và để thông tin hai bên in trong hợp đồng thuê và hợp đồng đặt cọc (họ tên, số CCCD, ngày sinh, giới tính) lấy từ kết quả xác minh, không tự khai. Quy tắc này như đã triển khai, áp dụng cho mọi tài khoản bất kể vai trò người thuê hay chủ nhà. Sau khi xác minh xong, ảnh hồ sơ của bạn có dấu tích xanh "Đã xác minh danh tính".

## Những việc nào cần đã xác minh KYC?

Hệ thống kiểm tra KYC ở các thao tác sau (cả nút trên giao diện lẫn máy chủ):

- Bấm "Yêu cầu thuê nhà" ở trang chi tiết tin để gửi yêu cầu thuê.
- Bấm "Đặt lịch xem" để đặt lịch xem nhà.
- Đăng tin cho thuê: nút "Đăng tin" trên thanh trên cùng, nút đăng tin ở trang chủ, và mở/lưu form tạo tin (kể cả lưu nháp).
- Chủ nhà tạo bản nháp hợp đồng thuê và gửi hợp đồng cho người thuê.
- Các bước tạo, xem trước, gửi hợp đồng thuê và hợp đồng đặt cọc: cần cả hai bên (chủ nhà và người thuê) đều đã xác minh. Nếu bên kia chưa xác minh hoặc KYC của họ đã hết hiệu lực, bạn sẽ thấy "Bên còn lại trong hợp đồng chưa hoàn tất xác minh danh tính (KYC) hoặc KYC đã hết hạn." (hệ thống không cho biết cụ thể ai thiếu để bảo vệ riêng tư).
- Ngoài KYC, các thao tác chính còn cần "hồ sơ đầy đủ" (thông tin cá nhân, địa chỉ, tài khoản ngân hàng; xem tài liệu 02), trong đó KYC là một mục. Vì vậy mua gói hội viên, duyệt yêu cầu thuê, duyệt lịch xem, ký hợp đồng cũng không dùng được khi KYC chưa xong.

Khi chưa xác minh mà bấm các nút trên, web hiện thông báo: "Vui lòng xác minh danh tính (KYC) trước khi thực hiện thao tác này." kèm nút "Xác minh ngay"; ứng dụng di động hiện hộp thoại "Thông báo" cùng nội dung đó với nút "Xác minh ngay" và "Đóng". Nút "Thương lượng" trên web cũng kiểm tra KYC nhưng tính năng này hiện chỉ báo "đang được kết nối".

## Cần chuẩn bị gì trước khi xác minh?

- Căn cước công dân (CCCD) còn hạn, bản gốc, không bị cắt góc, không phải ảnh chụp lại màn hình hay ảnh photocopy. Hệ thống chỉ nhận loại "Căn cước"/"Căn cước công dân" có số 12 chữ số (không nhận CMND 9 số, hộ chiếu, bằng lái).
- Thiết bị có camera, đã cho phép trình duyệt/ứng dụng dùng camera; nơi đủ sáng.
- Mỗi số CCCD chỉ xác minh được cho một tài khoản HomeSpace.
- Ảnh tải lên có dung lượng nhỏ (mặc định tối đa khoảng 1 MB mỗi ảnh, định dạng JPG hoặc PNG).
- Hoàn tất trong một phiên: phiên xác minh có thời hạn (mặc định 15 phút); quá hạn phải bắt đầu lại.

## Làm sao để xác minh KYC trên web?

1. Đăng nhập HomeSpace. Mở Cài đặt (menu tài khoản, "Cài đặt") rồi chọn "Tài khoản và bảo mật" (đường dẫn /settings/account-security). Hoặc bấm "Xác minh KYC ngay" trên dải cảnh báo ở trang "Thông tin cá nhân", hoặc bấm "Xác minh ngay" trong thông báo khi một thao tác bị chặn.
2. Ở thẻ "Xác minh danh tính (KYC)", bấm "Xác minh ngay" (nếu đang dở dang thì nút là "Tiếp tục xác minh"; nếu lần trước thất bại hoặc hết hạn thì là "Xác minh lại").
3. Trang xác minh (/kyc) hiện phần "Trước khi xác minh": HomeSpace gửi ảnh hai mặt CCCD và ảnh khuôn mặt đến VNPT eKYC để kiểm tra. Đọc xong bấm "Đồng ý và bắt đầu xác minh" (hoặc "Đồng ý và tiếp tục" nếu có phiên dở). Muốn để sau, bấm "Thoát".
4. Màn hình "Xác minh VNPT eKYC" mở toàn trang, trình duyệt xin quyền camera: bấm cho phép.
5. Làm theo hướng dẫn trên màn hình bằng tiếng Việt: chụp mặt trước CCCD, chụp mặt sau, rồi chụp khuôn mặt (hệ thống kiểm tra người thật, có thể yêu cầu xoay mặt hoặc di chuyển). Có thể chọn tải ảnh từ máy lên thay vì chụp.
6. Chờ "Đang kiểm tra kết quả từ VNPT…". Kết quả hiện trên thẻ trạng thái. Nếu thành công, trang tự quay lại sau vài giây hoặc bấm "Quay lại".
7. Muốn dừng giữa chừng: bấm "Hủy phiên" (trong màn hình chụp) hoặc "Hủy" (ở Cài đặt). Bạn có thể bắt đầu lại bất cứ lúc nào.

Bấm "Làm mới" ở thẻ KYC để cập nhật trạng thái mới nhất.

## Làm sao để xác minh KYC trên ứng dụng di động?

Ứng dụng không tự chụp mà mở trang xác minh của HomeSpace trong trình duyệt tích hợp, rồi quay lại ứng dụng với kết quả.

1. Mở menu tài khoản, chọn "Cài đặt" rồi "Tài khoản và bảo mật" (màn hình tiêu đề "Bảo mật & định danh").
2. Ở thẻ "Xác minh danh tính", xem dòng "Trạng thái:". Bấm "Bắt đầu xác minh" (nếu đã thử trước đó, nút là "Thử lại xác minh").
3. Trình duyệt mở trang xác minh; làm tiếp các bước từ 3 đến 6 như phần web (cho phép camera khi hệ thống hỏi).
4. Xong, ứng dụng tự quay lại và hiện hộp thoại kết quả. Bấm "Kiểm tra trạng thái" nếu muốn xem lại.
5. Cũng có thể bắt đầu từ hộp thoại "Xác minh ngay" khi một thao tác bị chặn (đặt lịch xem, gửi yêu cầu thuê, đăng tin).

Lưu ý trên điện thoại: nên đăng nhập trình duyệt bằng đúng tài khoản đang dùng trong ứng dụng. Nếu khác tài khoản, ứng dụng báo "Chưa nhận được kết quả cho tài khoản này". Ứng dụng di động không có nút hủy phiên; muốn hủy hãy dùng web. Trên iPhone, hoạt động của camera trong trình duyệt tích hợp chưa được kiểm chứng; nếu không mở được camera, thử trên web.

## Các trạng thái KYC nghĩa là gì?

| Trạng thái hiển thị | Ý nghĩa | Bạn làm gì |
|---|---|---|
| Chưa xác minh | Chưa từng làm, hoặc chưa hoàn tất | Bấm "Xác minh ngay" / "Bắt đầu xác minh" |
| Đang xác minh | Có phiên đang mở, chưa xong | Bấm "Tiếp tục xác minh" hoặc "Hủy" để làm lại |
| Đã xác minh / "Danh tính đã được xác minh" | Thành công; hiện thời điểm xác minh | Dùng đủ chức năng; xem "Thông tin xác thực KYC" |
| Xác minh không thành công | Bị từ chối, kèm lý do | Xem lý do bên dưới, bấm "Xác minh lại" |
| Phiên xác minh đã hết hạn / đã hủy | Quá thời hạn phiên hoặc bạn đã hủy | Bấm "Xác minh lại" |
| Đang chờ xét duyệt | Hồ sơ cần xem xét thêm (trạng thái này hiếm gặp, chủ yếu cho hồ sơ cũ) | Chờ thông báo; có thể hủy để làm lại hoặc liên hệ hỗ trợ |

Khi đã xác minh, phần "Thông tin xác thực KYC" ở Cài đặt (web) hiện thông tin đọc từ CCCD (số CCCD, họ tên, ngày sinh, nơi thường trú, giới tính, ngày cấp, ngày hết hạn, nơi cấp, độ khớp khuôn mặt) và bảng "Kết quả kiểm tra" với "Đạt/Không đạt". Các trường này không sửa được trong hồ sơ cá nhân. Bạn cũng nhận thông báo trong ứng dụng khi kết quả có (thành công, chưa được chấp nhận, hoặc cần làm lại); thông báo không kèm lý do chi tiết, hãy mở Cài đặt, "Tài khoản và bảo mật" để xem.

## Vì sao xác minh KYC của tôi thất bại và tôi nên làm gì?

Lý do hiển thị cho người dùng chỉ ở dạng chung để bảo mật:

1. "Giấy tờ hoặc khuôn mặt chưa đáp ứng yêu cầu xác minh. Vui lòng thử lại." Nguyên nhân thường gặp: ảnh mờ, chói sáng, bị che góc hoặc ngón tay, CCCD hết hạn hoặc không phải CCCD 12 số, mặt trước và mặt sau không khớp nhau, giấy tờ chụp lại từ màn hình hoặc photocopy, khuôn mặt bị che (khẩu trang, kính tối), mắt nhắm, mặt không khớp ảnh CCCD. Cách xử lý: thử lại ở nơi đủ sáng với CCCD gốc, đặt phẳng, đủ 4 góc, bỏ khẩu trang.
2. "Số định danh đã được xác minh trên tài khoản khác." Số CCCD này đã gắn với tài khoản HomeSpace khác. Hãy đăng nhập đúng tài khoản đã xác minh, hoặc liên hệ hỗ trợ nếu bạn nghĩ có nhầm lẫn.
3. "Không mở được camera. Hãy cấp quyền camera, đóng ứng dụng đang sử dụng camera rồi bắt đầu lại." (Thông báo web gần đúng như vậy.) Cho phép camera trong cài đặt trình duyệt/điện thoại và đóng ứng dụng khác đang dùng camera.
4. "Ảnh vượt quá … MB" hoặc "Ảnh tải lên không hợp lệ hoặc quá lớn": dùng ảnh nhỏ hơn hoặc để hệ thống tự chụp. "Phiên xác minh đã hết hạn": bắt đầu lại. "Dịch vụ VNPT chưa xử lý được yêu cầu": thử lại sau ít phút.
5. "Đã đạt giới hạn lượt xác minh. Vui lòng thử lại sau." Có thể có giới hạn số lần mỗi ngày hoặc số bước mỗi phiên; chờ rồi thử lại.
6. "VNPT eKYC chưa được cấu hình trên hệ thống. Vui lòng liên hệ hỗ trợ." Lỗi hệ thống, cần hỗ trợ.
7. "Tài khoản này không có quyền xác minh danh tính (KYC) hoặc không khớp với phiên xác minh." Đăng nhập đúng tài khoản; nếu vẫn lỗi liên hệ hỗ trợ.
8. "Tài khoản đăng nhập đã thay đổi so với phiên xác minh": mở lại liên kết bằng đúng tài khoản.
9. "Liên kết không hợp lệ" ở trang xác minh mở từ ứng dụng: quay lại ứng dụng và bấm bắt đầu xác minh lại.

Nếu thử nhiều lần vẫn không được, xem phần xác minh thủ công bên dưới.

## Khi eKYC không thành công nhiều lần thì sao?

Nhân viên HomeSpace có thể xác minh thủ công cho tài khoản: nhân viên kiểm tra giấy tờ của bạn qua kênh hỗ trợ chính thức rồi nhập thông tin xác thực vào hệ thống. Sau đó tài khoản có trạng thái "Đã xác minh" (nhà cung cấp hiển thị là xác minh bởi quản trị) và bạn nhận thông báo; các chức năng cần KYC dùng được như bình thường. Hãy liên hệ hỗ trợ qua email cskh@homespace.id.vn (tài liệu 14) và mô tả lỗi, thời điểm, thiết bị. Chỉ gửi ảnh giấy tờ qua kênh hỗ trợ chính thức do nhân viên hướng dẫn, không gửi vào khung chat AI. Việc nhân viên có chấp nhận thủ công hay không do HomeSpace quyết định.

## Dữ liệu CCCD và khuôn mặt của tôi được bảo vệ ra sao?

- Ảnh hai mặt CCCD và ảnh khuôn mặt chỉ được gửi tới VNPT eKYC khi bạn chủ động bấm bắt đầu xác minh (và đồng ý ở bước "Trước khi xác minh").
- Thông tin đọc từ CCCD (số CCCD, họ tên, ngày sinh, địa chỉ, ngày cấp, nơi cấp...) được lưu mã hóa trong hệ thống. Số CCCD còn được dùng để bảo đảm mỗi CCCD chỉ gắn với một tài khoản.
- HomeSpace dùng kết quả để cập nhật hồ sơ xác minh, in thông tin các bên trong hợp đồng và xét quyền dùng chức năng yêu cầu xác minh. Chi tiết xem "Chính sách quyền riêng tư" (mục "Xác minh danh tính qua VNPT eKYC").
- Email và thông báo về KYC không bao giờ kèm số CCCD hay lý do chi tiết.
- Bạn có thể thoát và làm sau; không bắt buộc hoàn tất ngay.

## KYC hết hạn là sao?

Một phiên xác minh dở dang sẽ hết hạn sau thời gian giới hạn (mặc định 15 phút), khi đó trạng thái chuyển thành "Phiên xác minh đã hết hạn / đã hủy" và bạn nhận thông báo "Cần thực hiện lại xác minh danh tính". Với hợp đồng, hệ thống kiểm tra lại KYC của cả hai bên (và dữ liệu họ tên, CCCD, ngày sinh, giới tính đã lưu) ở mỗi bước tạo, gửi, xem trước; nếu một bên không còn đạt, bước đó bị chặn và bên đó cần xác minh lại.
