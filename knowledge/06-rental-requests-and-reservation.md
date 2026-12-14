---
document_id: hs-knowledge-rental-request
title: Yêu cầu thuê, giữ chỗ, đặt cọc và các bước trước khi nhận nhà
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.5.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Yêu cầu thuê, giữ chỗ, đặt cọc và các bước trước khi nhận nhà

Yêu cầu thuê là cách người thuê báo cho chủ nhà biết mình muốn thuê một tin. Chủ nhà duyệt; nếu đồng ý, phòng được giữ cho bạn và bạn chuyển khoản tiền cọc (và tiền thuê tháng đầu khi đến ngày), ký hợp đồng cọc rồi hợp đồng thuê. Tiền được chuyển trực tiếp từ tài khoản ngân hàng của bạn sang tài khoản của chủ nhà; HomeSpace không nhận, giữ hay xử lý tiền. Yêu cầu thuê chưa phải hợp đồng đã có hiệu lực. Đây là mô tả quy trình phần mềm theo hiện trạng, không phải kết luận pháp lý.

Các bước bấm chi tiết từng màn hình nằm ở tài liệu 20 ("Hướng dẫn từng bước dành cho người thuê").

## Làm sao để gửi yêu cầu thuê nhà?

1. Mở trang chi tiết tin và bấm nút "Yêu cầu thuê nhà" ở khu "Bạn quan tâm đến căn này?". Nút chỉ dùng được khi bạn đã đăng nhập, hồ sơ đủ thông tin và đã xác minh danh tính (KYC), và tin đang nhận yêu cầu mới (xem phần lỗi thường gặp bên dưới).
2. Hộp thoại "Gửi yêu cầu thuê nhà" ("Đăng ký quan tâm và thỏa thuận điều kiện thuê") mở ra. Ở đầu hộp thoại có khung "Điều kiện giữ chỗ" nói rõ thời gian bạn có để hoàn tất khoản giữ chỗ sau khi chủ nhà chấp thuận.
3. Điền các mục:
   - "Ngày bắt đầu dọn vào": chọn trên lịch, không được ở quá khứ.
   - "Thời hạn thuê": số tháng, không được thấp hơn thời hạn tối thiểu của tin (hộp thoại ghi "Tối thiểu N tháng"); có các nút tăng giảm "Giảm 1 tháng", "Tăng 1 tháng", "+1 năm" và hệ thống hiện "Dự kiến kết thúc hợp đồng".
   - "Số người sẽ ở thường xuyên": tối thiểu 1 và không vượt số người tối đa của tin; con số này dùng để tính tiền thuê/phí nước.
   - "Phương tiện mang theo": số xe máy, ô tô cần chỗ; hộp thoại hiện "Còn N chỗ" hoặc "Hết chỗ" theo lịch thuê bạn chọn, và không cho chọn quá số chỗ còn.
   - "Thông tin liên hệ của bạn": "Họ và tên" và "Số điện thoại" bắt buộc; "Địa chỉ Email (để nhận hợp đồng & thông báo)" không bắt buộc.
   - Nếu tin cho phép thỏa thuận tiền cọc, có thêm ô "Tiền cọc đề xuất (Thỏa thuận)" với gợi ý nhanh "1 tháng", "2 tháng", "Miễn cọc (0 đ)". Mức đề xuất được gửi chủ nhà xem xét. Với tin có cọc cố định thì hộp thoại ghi rõ: "Không đặt cọc", "Cọc N tháng tiền nhà" hoặc "Cọc theo số tiền".
   - "Lời nhắn gửi chủ nhà (tuỳ chọn)".
4. Xem khung dự toán chi phí hiển thị ngay trong hộp thoại (tiền thuê, tiền cọc, khoản phải chuyển đợt đầu, ước tính tổng). Nếu hộp thoại báo "Chưa thể xác nhận dự toán chi phí" thì chưa gửi được; chờ hệ thống tính xong ("Đang tính toán dự toán thanh toán...") hoặc đổi ngày/số tháng/số xe.
5. Tích ô "Tôi đã đọc và đồng ý điều kiện giữ chỗ (bắt buộc)". Ô này không được tích sẵn; nếu chưa tích, hệ thống báo "Bạn cần đồng ý điều kiện giữ chỗ trước khi gửi yêu cầu thuê." Hệ thống lưu phiên bản điều kiện và thời điểm bạn đồng ý.
6. Bấm "Gửi yêu cầu thuê". Thông báo "Gửi yêu cầu thuê nhà thành công! Chủ nhà sẽ nhận được thông báo để xem xét." nghĩa là yêu cầu đã gửi; trạng thái là "Chờ chủ nhà duyệt". Nút trên tin đổi thành "Đã gửi yêu cầu thuê (Chờ duyệt)".

### Quy tắc khi gửi yêu cầu thuê

- Chỉ gửi được cho tin đang hiển thị công khai và chưa có người được giữ chỗ.
- Mỗi người chỉ có một yêu cầu "Chờ duyệt" hoặc "Đã chấp thuận" cho mỗi tin tại một thời điểm.
- Chủ nhà không gửi yêu cầu thuê cho tin của chính mình.
- Chủ nhà thấy tên, số điện thoại, email, ngày dọn vào, thời hạn, số người ở, số xe, mức cọc và lời nhắn của bạn.
- Chủ nhà có hạn phản hồi (mặc định 24 giờ kể từ lúc bạn gửi; thẻ yêu cầu hiện "Hạn chủ nhà phản hồi: ... (giờ Việt Nam)"). Quá hạn mà chưa phản hồi, yêu cầu tự chuyển "Hết hạn" và bạn nhận thông báo "Yêu cầu thuê hết hạn phản hồi".
- Nhiều người có thể cùng gửi yêu cầu cho một tin; chỉ yêu cầu được chủ nhà chấp thuận mới giữ phòng.

## Làm sao để xem yêu cầu thuê tôi đã gửi?

Vào "Bảng điều khiển" (chọn vai trò người thuê), mục "Yêu cầu đã gửi" (đường dẫn /dashboard/rental-requests/my-requests). Trên di động: tab "Quản lý", vai trò "Người thuê", mục "Yêu cầu đã gửi". Có các tab lọc "Tất cả", "Chờ duyệt", "Đang xử lý thuê", "Đã thuê", "Bị từ chối", "Hết hạn", "Đã hủy". Mỗi thẻ cho biết trạng thái, ngày dọn vào, thời hạn, số người ở, tiền cọc, và một nút chính tùy bước hiện tại: "Thanh toán" (hoặc "Gửi lại chứng từ"), "Mở hồ sơ", "Mở hợp đồng" / "Xem hợp đồng hiệu lực"; ngoài ra có "Xem chi tiết", "Xem bài đăng", "Đề nghị bắt đầu thuê sớm" và "Hủy yêu cầu" khi được phép.

Các trạng thái yêu cầu: "Chờ chủ nhà duyệt", "Đã chấp thuận · đang giữ phòng", "Bị từ chối" (có "Lý do từ chối"), "Hết hạn", "Đã thuê thành công", "Người thuê đã hủy", "Chủ nhà đã hủy", "Hệ thống đã hủy".

## Khi chủ nhà chấp thuận thì chuyện gì xảy ra?

Khi chủ nhà bấm chấp thuận:
- Tin chuyển sang "đang giữ chỗ" cho bạn; những khách khác thấy nút "Đang giữ chỗ (Tạm khóa)". Các yêu cầu "Chờ duyệt" khác của cùng tin bị tự động từ chối (họ nhận thông báo "Yêu cầu thuê không được chọn").
- Bạn nhận thông báo "Yêu cầu thuê đã được chấp nhận. Vui lòng mở yêu cầu để xem bước tiếp theo."
- Khoản thanh toán đầu tiên được mở và bắt đầu đếm hạn giữ chỗ. Hạn này mặc định cấu hình khoảng 60 phút kể từ lúc chấp thuận (hồ sơ hiển thị hạn chính xác; giá trị có thể thay đổi theo cấu hình). Hạn này khác với hạn chờ chủ nhà phản hồi.
- Quá hạn giữ chỗ mà chưa hoàn tất, yêu cầu chuyển "Hết hạn", phòng được mở lại cho khách khác và bạn nhận thông báo "Thời gian giữ chỗ đã hết". Trường hợp tiền hoặc chữ ký đang được xử lý, hệ thống không tự giải phóng phòng; mở hồ sơ để xem bước tiếp theo.

Bốn bước trước khi bắt đầu thuê hiển thị thành thanh tiến trình trong hồ sơ: "Cọc giữ chỗ", "HĐ cọc" (hợp đồng cọc), "Tiền tháng đầu", "HĐ thuê" (hợp đồng thuê). Mỗi bước có trạng thái "Đã xong", "Đang ở bước này", "Sắp tới" hoặc "Không yêu cầu".

## Tiền cọc và tiền thuê tháng đầu phải chuyển lúc nào?

- Nếu ngày bắt đầu thuê là hôm nay và cọc lớn hơn 0: khoản chuyển đầu tiên gồm tiền cọc và tiền thuê tháng đầu.
- Nếu ngày bắt đầu còn ở tương lai: chỉ chuyển tiền cọc trước. Khi chủ nhà xác nhận đã nhận cọc, phòng tiếp tục được giữ; hai bên ký hợp đồng cọc ngay, không cần chờ đến ngày vào. Hồ sơ hiện dòng "Chờ đến ngày bắt đầu thuê"; tiền thuê tháng đầu và việc ký hợp đồng thuê mở vào ngày bắt đầu thuê, không thu lại tiền cọc.
- Nếu tin "Không đặt cọc" hoặc cọc đã thống nhất là 0 đồng: bỏ qua chuyển cọc và hợp đồng cọc ("Không yêu cầu đặt cọc · Bỏ qua hợp đồng cọc"). Nhận nhà hôm nay thì chỉ chuyển tiền thuê tháng đầu; nhận nhà sau thì chờ đến ngày bắt đầu thuê mới mở khoản này. Chưa biết số cọc không được coi là cọc 0 đồng.
- Sau khi chủ nhà xác nhận đã nhận đủ tiền (cọc và tiền tháng đầu), hệ thống tự tạo bản nháp hợp đồng thuê; không có nút tạo thủ công trong luồng bình thường. Nếu bản nháp chưa tạo được (lỗi mẫu hoặc dữ liệu), hệ thống giữ kết quả xác nhận tiền và tự thử lại, không yêu cầu bạn chuyển tiền lần nữa; chờ lâu thì liên hệ hỗ trợ.
- Báo đã chuyển khoản chưa phải là chủ nhà đã nhận tiền. Chỉ khi chủ nhà bấm xác nhận đã nhận đủ thì khoản đó mới "Đã xác nhận". Nếu chủ nhà không phản hồi quá thời hạn xác nhận (mặc định 24 giờ sau khi bạn báo chuyển), hệ thống tự xác nhận khoản đó (trừ khi khoản đang có khiếu nại hoặc báo tiền mặt không có bằng chứng); chủ nhà nhận cảnh báo trước khi việc này xảy ra. Bạn cũng có thể trả bằng tiền mặt rồi báo; chủ nhà vẫn phải xác nhận đã nhận (xem tài liệu 07).

Cách chuyển khoản và gửi chứng từ nằm ở tài liệu 20 (phần "Chuyển khoản và báo đã chuyển") và tài liệu 07.

## Làm sao để nhận nhà sớm hơn ngày đã ghi?

Sau khi cọc đã được xác nhận hoặc hồ sơ được miễn cọc, và khi chưa mở tiền tháng đầu hay bắt đầu ký, người thuê có thể bấm "Đề nghị bắt đầu thuê sớm" (trên thẻ yêu cầu hoặc trong hồ sơ). Chủ nhà xem ngày cũ, ngày mới và các ảnh hưởng rồi quyết định trong thời hạn (mặc định 24 giờ). Ngày đề nghị phải từ hôm nay, trước ngày đã thống nhất và phù hợp khả năng bàn giao/chỗ xe. Chấp nhận sẽ đổi ngày bắt đầu, ngày kết thúc và các kỳ hóa đơn, giữ số tháng và đơn giá đã chốt (ví dụ bắt đầu 25/10 thay cho 01/11 thì kỳ thuê tính từ 25/10). Đề nghị bị từ chối, rút lại hoặc hết hạn không làm mất khoản cọc và ngày thuê cũ. Các thông báo liên quan: "Có yêu cầu đổi ngày bắt đầu thuê", "Đổi ngày bắt đầu thuê được chấp nhận", "Đổi ngày bắt đầu thuê bị từ chối".

## Làm sao để hủy yêu cầu thuê?

- Yêu cầu còn "Chờ duyệt": bấm "Hủy yêu cầu" ở thẻ hoặc ở "Chi tiết yêu cầu thuê". Không ảnh hưởng đến yêu cầu của người khác.
- Đã được chấp thuận nhưng chưa có khoản chuyển nào được báo hoặc nhận: cả người thuê và chủ nhà vẫn bấm được "Hủy yêu cầu", không cần chờ hết hạn giữ chỗ. Hệ thống hủy nghĩa vụ chưa trả, giải phóng chỗ xe và đưa tin về trạng thái hiển thị phù hợp. Cọc bằng 0 là miễn cọc, không phải đã chuyển tiền.
- Đã chuyển hoặc đã nhận tiền, hoặc đã có chứng từ bị từ chối hay kết quả ký chưa rõ: không dùng được hủy nhanh. Vào hồ sơ, tab "Hủy / kết thúc", bấm "Đề nghị hủy và hoàn tiền" (hộp thoại yêu cầu nhập "Lý do hủy" tối thiểu 10 ký tự). Chủ nhà chọn "Đồng ý hủy, hoàn tiền" hoặc "Không đồng ý hủy". Khi đồng ý, chủ nhà có nghĩa vụ chuyển khoản hoàn lại từng khoản đã nhận và bạn bấm xác nhận đã nhận tiền hoàn; việc tạo nghĩa vụ hoàn chưa có nghĩa tiền đã được chuyển.
- Hồ sơ hiển thị quy tắc theo giai đoạn ở khung "Khi nào hủy được, và tiền xử lý thế nào": hợp đồng thuê đã ký đủ hai bên thì không hủy ở đây mà dùng chấm dứt hợp đồng; hợp đồng cọc đã ký đủ nhưng hợp đồng thuê chưa ký đủ thì hủy được nhưng tiền cọc không được hoàn, tiền thuê tháng đầu (nếu chủ nhà đã nhận) được hoàn; các trường hợp còn lại hủy được và hoàn toàn bộ khoản đã nhận.

AI không suy ra tiền đã hoàn hay phòng đã mở chỉ từ việc người dùng nói muốn hủy; cần xem kết quả thực tế trong hồ sơ.

## Khi quá hạn thanh toán hoặc ký thì sao?

Chủ nhà không tự giữ cọc ngay khi hết hạn. Nếu quá hạn thuộc về người thuê (và người thuê đã đồng ý điều kiện giữ chỗ khi gửi yêu cầu), chủ nhà phải gửi "thông báo cuối cùng" và mở thêm ít nhất 24 giờ để bạn thanh toán, ký hoặc phản hồi (nút "Phản hồi / Yêu cầu đối soát" trong hồ sơ). Chỉ sau thời hạn đó, khi chủ nhà xác nhận đã thông báo, chưa bàn giao nhà và không có tranh chấp hay khoản chuyển đang chờ xác minh, mới có thể chốt hủy hồ sơ và giữ cọc đã nhận theo điều kiện giữ chỗ; tiền thuê tháng đầu đã nhận phải được hoàn riêng. Đang báo chuyển tiền, đang tranh chấp, có phản hồi hoặc chưa rõ kết quả ký đều chặn việc giữ cọc. Hồ sơ cũ không có đồng ý điều kiện giữ chỗ không bị áp dụng hồi tố. Hạn ký hợp đồng cọc của người thuê bắt đầu tính từ lúc chủ nhà ký xong (mặc định 48 giờ); quá hạn ký, chủ nhà có thể mở lại hạn sau khi kiểm tra hồ sơ. Một số hồ sơ có thể hiển thị hạn riêng; luôn theo hạn ghi trong hồ sơ.

Đây là mô tả nghiệp vụ phần mềm, không phải kết luận pháp lý hay xác nhận một người cụ thể mất cọc. AI không chốt giữ cọc và không suy kết quả từ việc im lặng.

## Vì sao tôi không gửi được yêu cầu thuê?

- Chưa đăng nhập: "Vui lòng đăng nhập để gửi yêu cầu thuê nhà".
- Hồ sơ chưa đủ: "Cần cập nhật: Thông tin cá nhân, Địa chỉ, Tài khoản ngân hàng, Xác minh danh tính (KYC)" (chỉ liệt kê mục còn thiếu). Vào Cài đặt hoàn tất.
- Chưa KYC: "Vui lòng xác minh danh tính (KYC) trước khi thực hiện thao tác này." với nút "Xác minh ngay".
- Chưa chọn ngày dọn vào, ngày ở quá khứ, số tháng thấp hơn tối thiểu, số người vượt giới hạn, số xe vượt số chỗ còn, thiếu họ tên hoặc số điện thoại: hộp thoại báo lỗi tương ứng, sửa rồi gửi lại.
- Chưa tích đồng ý điều kiện giữ chỗ.
- Tin đã có người được giữ chỗ ("Đang giữ chỗ (Tạm khóa)") hoặc không nhận yêu cầu mới ("Tin hiện không nhận yêu cầu thuê mới").
- Bạn đã có yêu cầu "Chờ duyệt" hoặc "Đã chấp thuận" cho tin này: mở "Xem yêu cầu của tôi".

## Thông báo người thuê nhận trong giai đoạn yêu cầu thuê

"Yêu cầu thuê đã được gửi", "Yêu cầu thuê đã được chấp nhận", "Yêu cầu thuê bị từ chối", "Yêu cầu thuê không được chọn" (tin đã chọn người khác), "Yêu cầu thuê hết hạn phản hồi", "Thời gian giữ chỗ đã hết", "Có yêu cầu hủy thuê", "Yêu cầu thuê đã bị hủy" và các thông báo đổi ngày bắt đầu thuê. Xem ở biểu tượng chuông hoặc trang "Thông báo"; bấm vào để mở đúng hồ sơ. Thông báo chỉ là lịch sử; trạng thái hiện tại xem trong hồ sơ.

Xem thêm tài liệu 16 cho chấm dứt sớm theo thỏa thuận và xử lý khiếu nại trước thuê.
