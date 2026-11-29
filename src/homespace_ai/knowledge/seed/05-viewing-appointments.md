---
document_id: hs-knowledge-appointments
title: Đặt, đổi, hủy và theo dõi lịch xem nhà
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.3.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Đặt, đổi, hủy và theo dõi lịch xem nhà

Người thuê chọn ngày và khung giờ mà chủ nhà đang nhận khách, gửi yêu cầu; chủ nhà chấp nhận hoặc từ chối. Trạng thái và thời gian cụ thể của lịch là dữ liệu realtime, luôn xem lại tại trang lịch hẹn. Phần dưới viết theo thao tác trên web; ứng dụng di động có cùng các bước và cùng nhãn nút.

## Làm sao để đặt lịch xem nhà?

1. Mở trang chi tiết tin (xem tài liệu 04) và tìm khu "Bạn quan tâm đến căn này?".
2. Bấm "Đặt lịch xem". Nếu bạn đã có lịch với tin này, nút đổi thành "Lịch xem của bạn" (xem phần đổi/hủy bên dưới).
3. Nếu chưa đăng nhập, hệ thống yêu cầu đăng nhập. Nếu hồ sơ thiếu thông tin hoặc chưa xác minh danh tính, hệ thống báo "Cần cập nhật: ..." hoặc "Vui lòng xác minh danh tính (KYC) trước khi thực hiện thao tác này." với nút "Xác minh ngay" (xem tài liệu 17 và 02).
4. Hộp thoại "Đặt lịch xem nhà" ("Hẹn gặp trực tiếp chủ nhà tại địa điểm cho thuê") mở ra, gồm 3 bước:
   - "1. Chọn ngày xem nhà": lịch chỉ cho chọn những ngày trong tuần chủ nhà tiếp khách (dòng "Chủ nhà tiếp khách vào: ..."); ngày đã qua bị làm mờ.
   - "2. Chọn khung giờ (1 tiếng / lượt)": các khung theo buổi "Buổi sáng (08:00 – 12:00)", "Buổi chiều (13:00 – 17:00)", "Buổi tối (17:00 – 21:00)", chỉ hiện buổi mà chủ nhà nhận. Mỗi ô ghi giờ và chú thích: "Còn trống", "N lượt đặt xem" (số người đã gửi yêu cầu, không phải khung đã đầy), "Không khả dụng", "Bạn đang chờ duyệt" hoặc "Lịch của bạn". Ô "Không khả dụng", "Bạn đang chờ duyệt", "Lịch của bạn" không bấm được.
   - "3. Thông tin người đi xem": "Họ và tên" và "Số điện thoại" (bắt buộc, tự điền từ hồ sơ), "Số người cùng tham quan" (từ 1 đến 10, tính cả bạn), và "Ghi chú gửi chủ nhà" (không bắt buộc, tối đa 500 ký tự).
5. Bấm "Xác nhận đặt lịch xem nhà". Thông báo "Gửi yêu cầu đặt lịch thành công! Vui lòng chờ chủ nhà xác nhận." nghĩa là yêu cầu đã gửi, lịch ở trạng thái "Chờ xác nhận" chứ chưa được xác nhận.

### Quy tắc khi đặt lịch

- Chỉ đặt được cho tin đang hiển thị công khai (đang nhận khách). Tin không còn nhận xem nhà thì nút bị khóa.
- Mỗi người chỉ có một lịch đang hoạt động (Chờ xác nhận hoặc Đã xác nhận) cho mỗi tin. Muốn đổi giờ thì dùng "đổi lịch", không đặt thêm.
- Khung giờ hôm nay phải bắt đầu cách hiện tại ít nhất 1 giờ (giờ Việt Nam). Không đặt được ngày đã qua.
- Ngày và khung giờ phải nằm trong lịch tiếp khách chủ nhà đã công bố ở mục "Lịch hẹn xem nhà" của tin.
- Chủ nhà không đặt lịch xem tin của chính mình.
- Nhiều người có thể gửi yêu cầu cho cùng một khung giờ; chủ nhà quyết định từng yêu cầu và việc chấp nhận một lịch không tự từ chối các lịch khác.

## Vì sao tôi không đặt được lịch xem nhà?

- "Vui lòng chọn khung giờ xem nhà": chưa bấm chọn một ô giờ.
- "Vui lòng nhập họ và tên của bạn" / "Vui lòng nhập số điện thoại liên hệ": thiếu thông tin bắt buộc.
- Báo đã có lịch với tin này: bạn đang có lịch Chờ xác nhận/Đã xác nhận; mở "Lịch xem của bạn" để đổi hoặc hủy.
- "Chủ nhà không tiếp khách vào ngày này" hoặc "Không có khung giờ nào khả dụng cho ngày này": chọn ngày/giờ khác.
- Giờ đã quá gần (dưới 1 giờ nữa) hoặc đã qua: chọn khung muộn hơn.
- Bị chặn vì hồ sơ chưa đủ hoặc chưa KYC: hoàn tất theo thông báo rồi đặt lại.
- Tin đã chuyển sang trạng thái không nhận khách (ví dụ đang giữ chỗ hoặc đã cho thuê): không đặt được.

## Làm sao để xem tất cả lịch tôi đã đặt?

Vào "Bảng điều khiển" (menu trên cùng) và chọn vai trò người thuê, rồi mở "Lịch đi xem" (đường dẫn /dashboard/viewing-schedules/my-bookings, tiêu đề trang "Lịch tôi đi xem (Khách thuê)"). Cũng có thể bấm "Xem tất cả lịch hẹn của bạn" trong hộp thoại đặt lịch. Trên ứng dụng di động: tab "Quản lý", chọn vai trò "Người thuê", rồi mở "Lịch đi xem".

Trang có các tab: "Lịch xem" (dạng lịch cho các lịch đã xác nhận), "Chờ xác nhận", "Đã hoàn thành", "Đã hủy", "Đã từ chối", bộ lọc theo ngày và nút "Làm mới". Bấm vào một lịch để xem chi tiết.

## Trạng thái của lịch xem nhà

| Trạng thái | Ý nghĩa |
|---|---|
| Chờ xác nhận | Người thuê đã gửi yêu cầu, chủ nhà chưa quyết định. |
| Đã xác nhận ("Chủ nhà đã xác nhận") | Chủ nhà đã chấp nhận; đây là lịch hiện tại của buổi xem. |
| Bị từ chối | Chủ nhà từ chối yêu cầu, có lý do. |
| Đã hủy | Người thuê, chủ nhà hoặc hệ thống đã hủy ("Khách hàng hủy", "Chủ nhà hủy", "Hệ thống tự động hủy"). |
| Đã hoàn thành | Giờ hẹn đã qua và hệ thống ghi nhận hoàn thành; không chứng minh bạn đã thực sự đến xem. |
| Hết hạn | Lịch vẫn "Chờ xác nhận" khi giờ hẹn đã qua mà chủ nhà chưa trả lời. |

Hệ thống tự động đóng lịch theo giờ: lịch "Chờ xác nhận" quá giờ kết thúc buổi hẹn thành "Hết hạn"; lịch "Đã xác nhận" quá giờ kết thúc thành "Đã hoàn thành". Việc cập nhật có thể chậm vài phút.

## Làm sao để xin đổi ngày/giờ lịch xem nhà?

1. Mở lại tin, bấm "Lịch xem của bạn" (hoặc mở lịch từ trang "Lịch đi xem"). Hộp thoại hiện "Lịch hẹn hiện tại của bạn" với trạng thái "Chủ nhà đã xác nhận" hoặc "Chờ chủ nhà xác nhận", ngày xem, khung giờ và "Lời dặn từ chủ nhà" nếu có.
2. Bấm "Yêu cầu đổi ngày / giờ khác". Hộp thoại chuyển sang "Yêu cầu đổi lịch xem nhà" ("Đang chọn lại thời gian mới để gửi chủ nhà xét duyệt"); chọn ngày và khung giờ mới như khi đặt lịch.
3. Điền "Lý do xin đổi lịch hẹn" và bấm "Gửi yêu cầu đổi lịch hẹn". Bấm "Hủy đổi" nếu không muốn đổi nữa.
4. Khi chờ, hộp thoại hiện "Đang chờ chủ nhà duyệt yêu cầu đổi lịch" cùng ngày giờ đề xuất. Lịch hiện tại giữ nguyên cho tới khi chủ nhà chấp nhận. Mỗi lần chỉ có một đề nghị đổi giờ đang chờ; chỉ người thuê mới gửi được đề nghị đổi giờ.
5. Chủ nhà chấp nhận thì lịch chuyển sang thời gian mới và ở trạng thái Đã xác nhận (bạn nhận thông báo "Yêu cầu đổi lịch được chấp nhận"). Chủ nhà từ chối thì thời gian cũ được giữ nguyên (thông báo "Yêu cầu đổi lịch bị từ chối"). Hệ thống không lưu lịch sử các lần đổi trước.

Ngày/giờ đề xuất mới phải thỏa các quy tắc như khi đặt lịch (nằm trong lịch tiếp khách, hôm nay thì cách giờ hiện tại ít nhất 1 giờ).

## Làm sao để hủy lịch xem nhà?

1. Mở "Lịch xem của bạn" trên tin, hoặc mở lịch ở trang "Lịch đi xem".
2. Bấm "Hủy lịch hẹn". Hệ thống hỏi "Bạn có chắc chắn muốn hủy lịch hẹn này?".
3. Có thể nhập lý do ở ô "Nhập lý do hủy (tùy chọn)...". Bấm "Xác nhận hủy lịch" (hoặc "Quay lại" để thôi).
4. Thông báo "Đã hủy lịch xem nhà thành công" xuất hiện và chủ nhà nhận thông báo.

Chỉ hủy được lịch đang "Chờ xác nhận" hoặc "Đã xác nhận". Lịch đã hoàn thành, hết hạn, bị từ chối hoặc đã hủy không hủy lại được. Hiện chưa có quy định thời hạn hủy tối thiểu hay phạt vắng mặt được áp dụng trong hệ thống.

Hệ thống cũng tự hủy các lịch sắp tới nếu tin bị gỡ, hết hạn hoặc chuyển sang trạng thái không còn hiển thị công khai (riêng trạng thái "đang giữ chỗ" cho một khách thuê khác thì chưa hủy lịch); khi đó bạn nhận thông báo "Lịch hẹn đã bị hủy" và cần chọn tin khác nếu muốn xem.

## Những thông báo tôi nhận về lịch xem nhà

| Khi nào | Thông báo người thuê nhận |
|---|---|
| Chủ nhà chấp nhận | "Lịch hẹn đã được xác nhận" |
| Chủ nhà từ chối | "Yêu cầu đặt lịch bị từ chối" |
| Chủ nhà chấp nhận đổi giờ | "Yêu cầu đổi lịch được chấp nhận" |
| Chủ nhà từ chối đổi giờ | "Yêu cầu đổi lịch bị từ chối" (giữ giờ cũ) |
| Chủ nhà hoặc hệ thống hủy | "Lịch hẹn đã bị hủy" |
| Quá hạn mà chủ nhà chưa trả lời | "Yêu cầu đặt lịch đã hết hạn" |
| Lịch đã qua giờ | "Lịch xem nhà đã hoàn tất" |
| Trong vòng 24 giờ trước giờ hẹn (chỉ lịch Đã xác nhận) | "Sắp đến lịch xem nhà" |

Thông báo xem ở biểu tượng chuông hoặc trang "Thông báo"; bấm vào sẽ mở đúng lịch. Chủ nhà nhận "Yêu cầu đặt lịch mới" khi có người đặt và "Yêu cầu đổi lịch xem nhà" khi có người xin đổi giờ.

## Vai trò chủ nhà trong lịch xem nhà

Chủ nhà vào "Bảng điều khiển" (vai trò chủ nhà), mục "Lịch xem nhà", để chấp nhận, từ chối (kèm lý do), duyệt hoặc từ chối đổi giờ, hủy lịch hay đánh dấu hoàn thành. Một tài khoản có thể vừa là chủ nhà của tin này vừa là người thuê khi xem tin khác; mỗi lịch hiển thị theo đúng vai trò của bạn trong lịch đó.

## Trợ lý AI và lịch xem nhà

Khi đã đăng nhập, trợ lý AI có thể đọc và giải thích lịch xem nhà thuộc tài khoản của bạn (cả hai vai trò):

- đếm và liệt kê lịch theo trạng thái, theo ngày (hôm nay, ngày mai, tuần này, tuần sau, cuối tuần, tháng này) hoặc theo tin;
- cho biết lịch sắp tới gần nhất, lịch đang chờ xác nhận, lịch có đề xuất đổi giờ;
- giải thích một lịch cụ thể: thời gian hiện tại, thời gian đề xuất, trạng thái và vì sao một thao tác chưa làm được;
- cho biết một tin nhận xem nhà vào ngày nào và các khung giờ nào còn có thể gửi yêu cầu.

Trợ lý AI không đặt, chấp nhận, từ chối, đổi, hủy hay hoàn thành lịch và không gửi thông báo thay bạn; mọi thao tác làm trên trang lịch xem nhà. Trợ lý không đọc lịch của tài khoản khác. Khách chưa đăng nhập không tra cứu được lịch cá nhân nhưng vẫn hỏi được quy trình chung và các khung giờ tin đang nhận xem. Số liệu trợ lý nêu là ảnh chụp tại thời điểm hỏi; trang lịch luôn hiển thị trạng thái mới nhất. Không chuyển tiền chỉ để "giữ lịch" trừ khi có quy trình thanh toán chính thức hiển thị trên HomeSpace.
