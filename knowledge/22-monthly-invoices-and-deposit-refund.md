---
document_id: hs-knowledge-monthly-invoices-deposit-refund
title: Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.1.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục

Tài liệu mô tả quy trình **chung** đang được triển khai. Hóa đơn, số tiền, hạn và trạng thái của một hợp đồng cụ thể phải đọc từ hệ thống khi đã đăng nhập. HomeSpace không nhận hay giữ tiền: hai bên giao nhận trực tiếp bằng chuyển khoản hoặc tiền mặt; HomeSpace ghi nhận chứng từ và xác nhận.

## Hóa đơn hằng tháng được phát hành khi nào?

- Chỉ hợp đồng thuê đang có hiệu lực mới có hóa đơn định kỳ. Mỗi kỳ tính từ ngày bắt đầu thuê cộng n tháng đến ngày bắt đầu thuê cộng n+1 tháng (ngày kết thúc kỳ không bao gồm). Kỳ không nhất thiết là tháng dương lịch.
- Hóa đơn nháp xuất hiện cho chủ nhà từ ngày cuối cùng của kỳ. **Người thuê chưa thấy bản nháp**; chỉ thấy sau khi hóa đơn được phát hành.
- Chủ nhà có thể chốt chỉ số điện/nước và phí phát sinh rồi phát hành ngay trong ngày cuối kỳ. Hạn nhập chỉ số là đầu ngày kết thúc kỳ (24 giờ kể từ đầu ngày cuối kỳ). Nếu chủ nhà không phát hành, đến hạn hệ thống tự phát hành khi đủ dữ liệu hợp lệ và **tạm điền chỉ số cũ cho phần còn thiếu** (đánh dấu tự điền). Thiếu chỉ số đầu hoặc biểu phí hợp lệ thì chưa thể tự phát hành.
- Hóa đơn cuối kỳ gồm phí dịch vụ cố định, điện/nước thực dùng và khoản phát sinh **của kỳ vừa kết thúc**, cộng **tiền thuê kỳ kế tiếp** nếu còn kỳ thuê. Tiền thuê tháng đầu đã trả lúc bắt đầu nên không thu lại. Hóa đơn kỳ cuối chỉ quyết toán chi phí, không thu tiền phòng ngoài thời hạn thuê.
- Hóa đơn đã phát hành giữ nguyên số liệu tại thời điểm phát hành. Hóa đơn 0 đồng tự đóng là đã thanh toán, không cần chuyển khoản.

## Hạn thanh toán và phí chậm thanh toán là bao nhiêu?

- Hạn thanh toán mặc định: **23:59:59 của ngày chốt kỳ cộng thêm 4 ngày** (tức 5 ngày lịch, tính cả ngày chốt kỳ). Hợp đồng cũ đã ký trước đây có thể giữ quy tắc riêng đã ký; hạn cụ thể luôn ghi trên hóa đơn. Chủ nhà phát hành thủ công muộn thì người thuê vẫn có tối thiểu 24 giờ.
- Hệ thống nhắc người thuê trước hạn (khoảng 24 giờ). Quá hạn mà chưa thanh toán, hóa đơn chuyển sang "Đã quá hạn".
- Chủ nhà chỉ chọn **cách tính và mức phí**: không phạt, phạt một lần, hoặc phạt theo ngày. Số ngày ân hạn bằng 0; phạt theo ngày tối đa **5 ngày** mỗi hóa đơn (ví dụ 100.000đ/ngày thì tối đa 500.000đ). Điều khoản phí nằm trong hợp đồng đã ký; hợp đồng không có phí chậm trả thì không phát sinh phí.
- Phí hiện thành dòng "Phí chậm thanh toán" trên hóa đơn và số tiền QR được cập nhật. **Phí tạm dừng tăng khi người thuê đã báo thanh toán bằng tiền mặt hoặc chuyển khoản và đang chờ xác nhận**, hoặc khi đã được xác nhận nhận tiền. Nếu chứng từ bị từ chối, phí được tính lại theo số ngày trễ, loại trừ thời gian khoản đó đang bị khiếu nại.
- Nếu số tiền hóa đơn đổi (ví dụ do phí phạt), khi báo chuyển khoản hệ thống yêu cầu làm mới và chuyển đúng số mới: "Số tiền hóa đơn tháng đã thay đổi...".

## Làm sao để thanh toán hóa đơn tháng? (người thuê)

1. Đăng nhập, mở **Hợp đồng đi thuê** rồi mở hợp đồng thuê.
2. Vào tab **"Thanh toán & cọc"**, mục **"Hóa đơn thuê"**. Dùng ô **"Chọn kỳ hóa đơn"** để chọn kỳ cần trả (hóa đơn cần xử lý được ưu tiên hiển thị). Có thể bấm "Làm mới hóa đơn".
3. Đọc chi phí và tổng tiền. Nếu đã đưa tiền mặt, chọn **Tiền mặt**, kiểm tra số tiền và giờ giao, bấm **Báo đã trả tiền mặt**. Có thể kèm ảnh, PDF hoặc MP4. Bỏ qua bước chuyển khoản và QR. Không có bằng chứng thì cần chủ nhà xác nhận thủ công.
4. Nếu chọn chuyển khoản, chuyển trực tiếp cho chủ nhà theo thông tin: **Ngân hàng, Số tài khoản, Người nhận, Số tiền, Nội dung chuyển khoản**, hoặc quét **VietQR thanh toán hóa đơn**. Chuyển đúng số tiền và đúng nội dung.
5. Ở mục **"Chứng từ chuyển khoản"**, chọn ảnh hoặc PDF biên lai (tối đa 15 MB). Trên ứng dụng di động có thể chụp ảnh, chọn từ thư viện hoặc chọn tệp PDF.
6. Bấm **"Tôi đã chuyển khoản"**. Màn hình báo "Đã gửi chứng từ. Chờ chủ nhà xác nhận nhận tiền."
7. Chờ chủ nhà xác nhận. Nếu đã trả thì không cần trả thêm lần nữa.

Gửi chứng từ là **báo đã chuyển**, chưa phải đã nhận tiền. Tiền chỉ được xem là đã nhận khi chủ nhà xác nhận, hoặc hệ thống tự xác nhận khi chủ nhà không phản hồi quá hạn (xem bên dưới). Chủ nhà đã nhận tiền cũng có thể tự xác nhận trước mà không cần người thuê báo.

## Chủ nhà xác nhận hoặc từ chối chứng từ thế nào?

1. Mở hợp đồng cho thuê → tab "Thanh toán & cọc" → "Hóa đơn thuê", chọn kỳ có trạng thái chờ xác nhận.
2. Kiểm tra số tiền đã thực nhận, đối chiếu tiền mặt đã đếm hoặc giao dịch ghi có trên tài khoản. Nếu đã nhận đủ trước khi khách báo, bấm **Tôi đã nhận đủ tiền** và chọn đúng phương thức nhận.
3. Nếu đã nhận đủ số tiền: bấm **"Xác nhận đã nhận tiền"** rồi xác nhận "Đã nhận đủ". Hóa đơn chuyển sang "Đã thanh toán".
4. Nếu chưa nhận hoặc chứng từ không đúng: bấm **"Không chấp nhận chứng từ"** và nhập lý do (bắt buộc). Người thuê thấy lý do và có thể **gửi lại chứng từ**.

## Nếu chủ nhà không xác nhận thì sao?

Sau khi người thuê gửi chứng từ, bên nhận có khoảng **24 giờ** để phản hồi. Hệ thống nhắc bên nhận trước (khoảng 12 giờ). Nếu hết hạn mà **không có phản hồi** (không xác nhận cũng không từ chối) và không có khiếu nại đang mở trên hồ sơ, hệ thống **tự xác nhận đã nhận tiền** và gửi thông báo cho cả hai bên. Chứng từ đã bị từ chối, báo tiền mặt không kèm bằng chứng, khoản đang khiếu nại hoặc lần báo còn chờ lúc Admin phân xử thì không bị tự xác nhận; bên nhận phải xử lý thủ công. Khi khoản hóa đơn đang khiếu nại, khoản đó tạm dừng phí chậm và không cộng dồn sang kỳ sau; hóa đơn khác vẫn phát hành. Không truy thu phí cho thời gian tạm dừng. Vì vậy chủ nhà nên kiểm tra tài khoản và phản hồi đúng hạn.

## Chứng từ thanh toán và email

- Mỗi khoản đã được xác nhận có một phiếu riêng. Xem tại menu **"Lịch sử thanh toán"**, tab **"Thuê nhà"**, bấm **"Xem hóa đơn PDF"** hoặc **"Tải PDF"**. Nếu PDF chưa sẵn sàng, hệ thống báo đang chuẩn bị; xem lại sau ít phút.
- Khi thanh toán được xác nhận, HomeSpace gửi email "Thanh toán thành công" kèm **biên nhận PDF**; email biên nhận vẫn được gửi dù bạn đã tắt thông báo email. Các email nhắc khác (hóa đơn mới, sắp đến hạn, quá hạn...) theo cài đặt thông báo email của bạn.
- Khi hai bên ký đủ hợp đồng cọc, email thông báo kèm PDF cọc đã ký. Khi ký đủ hợp đồng thuê, email kèm cả PDF thuê và PDF cọc nếu có. Nếu miễn cọc thì chỉ có PDF thuê. Kiểm tra tùy chọn email hợp đồng và mục **Ký số & tài liệu** nếu chưa thấy tệp.

## Gia hạn thời gian trả một hóa đơn (không phải gia hạn hợp đồng)

- Người thuê gửi đề nghị thêm **1–30 ngày** kèm lý do ngay trong hóa đơn. Chủ nhà có **48 giờ** để quyết định; không đồng ý thì hạn không đổi và nếu hết hạn phản hồi, phí được tính bù.
- Nếu duyệt trước hạn, số ngày cộng vào hạn hiện tại; nếu đã quá hạn, tính từ lúc chủ nhà đồng ý.
- Phí đã chốt được giữ nguyên trong thời gian được gia hạn. Trễ sau hạn mới thì phí tiếp tục theo điều khoản đã ký, trong trần 5 ngày phạt của hóa đơn; trần không đặt lại.

## Hóa đơn quá hạn lâu: chủ nhà được làm gì?

- Sau khi **hết 5 ngày quá hạn**, chủ nhà có thể: cộng khoản nợ sang hóa đơn kỳ sau chưa phát hành; dời hạn thanh toán 1–30 ngày; hoặc thông báo đơn phương chấm dứt hợp đồng (kèm lý do ít nhất 10 ký tự).
- Với thông báo đơn phương, người thuê **không cần bấm đồng ý**, nhưng có **24 giờ** để khiếu nại xin cộng nợ hoặc dời hạn. Có khiếu nại đúng hạn thì chờ chủ nhà quyết định (đồng ý thì đổi phương án, từ chối thì hợp đồng chấm dứt ngay). Không khiếu nại thì hết 24 giờ hệ thống ghi nhận chấm dứt. Nếu người thuê đã báo thanh toán đang chờ xác nhận thì việc chấm dứt tạm dừng; nếu đã được xác nhận thanh toán thì quyết định bị rút.
- Nếu chủ nhà chưa chọn gì, sau **10 ngày quá hạn** hệ thống tự chốt chuyển nợ sang hóa đơn kỳ sau (khi đủ điều kiện và còn kỳ sau chưa phát hành); QR hóa đơn cũ bị hủy, người thuê trả theo hóa đơn mới. Hệ thống không tự chấm dứt hợp đồng ở mốc 10 ngày.
- Chấm dứt không có nghĩa đã nhận lại phòng hay đã xử lý cọc; bàn giao và cọc xử lý riêng và nợ còn lại vẫn giữ nguyên.

## Khi hợp đồng hết thời hạn thuê, tiền cọc được hoàn thế nào?

Khi hết thời hạn thuê, hợp đồng chuyển sang "Hết thời hạn thuê". Hết thời hạn **không tự** xác nhận đã trả nhà hay trả hết nợ.

1. **Hoàn tất hóa đơn**: hai bên thanh toán và xác nhận mọi hóa đơn, kể cả hóa đơn kỳ cuối. Điện, nước, dịch vụ trả qua hóa đơn, **không trừ vào cọc**. Còn hóa đơn chưa hoàn tất thì bước quyết toán bị khóa. Nếu cần thu chi phí chưa thu, chủ nhà phát hành "hóa đơn bổ sung kỳ cuối" qua phần "Quyết toán & hoàn cọc"; thanh toán xong mới lập đề xuất cọc.
2. **Chủ nhà lập đề xuất quyết toán**: trong tab "Thanh toán & cọc" của hợp đồng cọc (hoặc mục "Quyết toán & hoàn cọc" của hợp đồng thuê), chủ nhà nhập nội dung (ít nhất 10 ký tự), tích xác nhận đã nhận lại phòng trống, chìa khóa, tài sản, thêm khoản khấu trừ nếu có (mỗi khoản có căn cứ, số tiền dương, có thể đính kèm tối đa 5 ảnh/PDF, 15 MB mỗi tệp) rồi bấm **"Gửi đề xuất quyết toán"**. Hệ thống tính "Hoàn cho người thuê dự kiến" hoặc "Người thuê trả thêm dự kiến". Hư hại tài sản đưa vào khấu trừ cọc, không thu hai lần.
3. **Người thuê phản hồi** (hạn phản hồi mặc định 48 giờ kể từ khi chủ nhà gửi đề xuất): đọc khấu trừ và số tiền, tích xác nhận đã trả nhà rồi bấm **"Đồng ý quyết toán"**, hoặc **"Chưa đồng ý · Gửi yêu cầu đối soát"**. **Im lặng không được coi là đồng ý**; quá hạn chỉ làm hồ sơ hiển thị "Quá hạn phản hồi · cần xử lý".
4. **Hoàn cọc**. Sau khi người thuê đồng ý, nếu còn tiền hoàn hệ thống tạo khoản hoàn cọc với hạn mặc định **15 ngày** (theo hợp đồng, từ 1 đến 90 ngày). Chủ nhà trả tiền mặt rồi báo hoặc chuyển khoản và gửi chứng từ. Người thuê xác nhận sau khi nhận đủ, có thể xác nhận trước khi chủ nhà báo. Nếu có bằng chứng hợp lệ và khách im lặng sau cảnh báo, hệ thống có thể tự xác nhận sau khoảng 72 giờ kể từ khi báo. Không tự xác nhận tiền mặt thiếu bằng chứng, khoản đang khiếu nại, lần báo bị từ chối hoặc còn chờ lúc Admin kết luận.
5. **Khấu trừ lớn hơn cọc**: người thuê phải trả phần còn thiếu cho chủ nhà qua khoản "khoản quyết toán còn thiếu"; chủ nhà xác nhận đã nhận.
6. **Không có tiền cọc thực giữ**: bỏ qua chuyển khoản hoàn cọc; hai bên vẫn hoàn tất hóa đơn, xác nhận trả nhà và quyết toán các khoản còn lại.
7. Khi khoản hoàn hoặc khoản còn thiếu được xác nhận đã nhận, hồ sơ chuyển "Đã hoàn tất xử lý tiền cọc" và hợp đồng đóng ("Đã đóng"). Người thuê đồng ý đề xuất đồng thời là xác nhận đã trả nhà; chủ nhà gửi đề xuất đồng thời là xác nhận đã nhận lại nhà, và hệ thống giải phóng tin đăng. "Đã báo chuyển hoàn" khác với "người thuê đã nhận được tiền hoàn".

## Tôi không đồng ý khoản khấu trừ cọc, phải làm gì?

1. Mở đề xuất quyết toán trong "Thanh toán & cọc" và bấm **"Chưa đồng ý · Gửi yêu cầu đối soát"**.
2. Nhập lý do (ít nhất 10 ký tự) nêu khoản chưa đồng ý; có thể đính kèm tối đa 5 ảnh JPG/PNG/WebP hoặc PDF, mỗi tệp không quá 15 MB làm minh chứng. Bấm **"Gửi yêu cầu đối soát"**.
3. Hồ sơ chuyển "Người thuê yêu cầu đối soát"; chưa tạo khoản hoàn hay khoản phải trả cho tới khi chủ nhà gửi đề xuất mới.
4. Chủ nhà đối chiếu minh chứng và gửi đề xuất phiên bản mới; người thuê phải đọc và đồng ý lại.
5. Nếu hai bên không thống nhất, mở khiếu nại ("Khiếu nại đề xuất quyết toán") từ thông báo hoặc mục khiếu nại để HomeSpace xem xét. HomeSpace admin không tự sửa số tiền: đóng khiếu nại không tự hoàn tiền hay xác nhận đồng ý; người thuê vẫn phải đồng ý đúng phiên bản đề xuất cuối.

## Chấm dứt sớm trước khi hết hạn thuê

Xem tài liệu "Xử lý trước thuê và chấm dứt sớm theo thỏa thuận". Tóm tắt: hợp đồng đã ký đủ không thể hủy; kết thúc sớm bằng thỏa thuận hai bên, chỉ chọn ngày cuối của một kỳ thuê, ký phụ lục riêng bằng SmartCA, rồi trả nhà, hóa đơn cuối và quyết toán cọc như trên.

## Làm sao để gia hạn hợp đồng thuê?

1. **Người thuê** gửi yêu cầu trong vòng **30 ngày cuối** trước ngày kết thúc thuê: mở hợp đồng thuê → tab **"Hủy / kết thúc"** → mục **"Gia hạn thời gian thuê"** → nhập **số tháng thêm** (1–36) và lý do ít nhất 10 ký tự → **"Gửi yêu cầu gia hạn"**. Tổng thời gian thuê sau gia hạn tối đa 120 tháng.
2. **Chủ nhà** có 48 giờ (và trước hạn ký) để trả lời. Bấm **"Duyệt & tạo văn bản"** để chấp thuận. Từ chối hoặc quá hạn thì yêu cầu kết thúc; người thuê có thể gửi đề nghị mới nếu còn trong thời gian cho phép.
3. Hệ thống tạo **văn bản gia hạn** riêng, giữ nguyên giá, chính sách và cọc. Chủ nhà kết xuất PDF và ký trước, người thuê ký sau bằng SmartCA, trước khi ngày thuê cuối cùng bắt đầu.
4. **Hợp đồng chỉ được kéo dài khi văn bản gia hạn được ký đủ.** Duyệt mà chưa ký không làm thời hạn dài thêm; quá hạn ký thì yêu cầu hết hiệu lực.
5. Không gửi được khi chưa đến hoặc đã quá cửa sổ 30 ngày, hợp đồng không còn hiệu lực, đang có phụ lục chờ hoàn tất, đang có đề nghị chấm dứt hoặc đã có yêu cầu gia hạn cho kỳ này.

## Phụ lục (điều chỉnh hợp đồng) hoạt động thế nào?

- Muốn đổi điều khoản đã ký (giá thuê, phí, số người...), dùng mục **"Phụ lục / điều chỉnh"** trong tab **"Hủy / kết thúc"** của hợp đồng đang có hiệu lực. Một bên gửi đề xuất, bên kia phản hồi (hạn phản hồi mặc định 48 giờ), rồi hai bên ký phụ lục bằng SmartCA (hạn ký mặc định 48 giờ, chủ nhà ký trước).
- Phụ lục chỉ áp dụng khi **đã ký đủ hai bên và đến ngày hiệu lực ghi trên phụ lục**. Chưa ký đủ thì điều khoản cũ vẫn áp dụng. Hóa đơn đã phát hành không bị tính lại theo phụ lục.
- Đề xuất bị rút, từ chối, hết hạn hoặc bị phụ lục khác thay thế thì không áp dụng.

## Tôi có thể hủy hợp đồng đã ký không?

Hợp đồng thuê đã ký đủ hai bên không thể hủy. Muốn kết thúc sớm phải thống nhất chấm dứt sớm (xem trên). Hết hạn thuê thì thực hiện quyết toán và hoàn cọc như mục trên. Khi chủ nhà thông báo đơn phương chấm dứt do hóa đơn quá hạn, áp dụng quy trình quá hạn nêu ở trên.

## Muốn dùng hợp đồng giấy và tự quản lý ngoài HomeSpace thì làm sao?

Trong **Quản lý hợp đồng**, một bên chọn **Đề nghị tự quản lý**, bên kia chọn **Đồng ý dừng quản lý**. Khi cả hai đồng ý, HomeSpace dừng phát hành từ kỳ thuê tiếp theo, vẫn chốt chi phí kỳ hiện tại. Hợp đồng, tình trạng phòng, số dư và các khoản đã phát hành được giữ nguyên. Việc tải PDF hoặc in hợp đồng không tự dừng hóa đơn.

Nếu một bên im lặng, đề nghị dừng hoặc bật lại có hạn phản hồi 48 giờ. Hệ thống nhắc rồi cho thêm 48 giờ trước khi đưa vào danh sách cần Admin hỗ trợ. Có thể nhờ hỗ trợ tại **Khiếu nại**. Im lặng không thay cho đồng ý.

## Cả hai bên không dùng HomeSpace nữa có tiếp tục phát hành hóa đơn không?

Sau 2 kỳ liên tiếp có hóa đơn quá hạn còn phải trả mà không ghi nhận hoạt động hay thanh toán, nếu đủ điều kiện, HomeSpace cảnh báo cả hai bên. Trong 7 ngày từ cảnh báo, chọn **Tiếp tục trên HomeSpace** để duy trì quản lý. Nếu vẫn không có hoạt động và điều kiện còn thỏa, hệ thống tạm dừng phát hành hóa đơn, phí mới và nhắc nợ. Hợp đồng, tình trạng phòng và số dư vẫn được giữ nguyên. Việc tạm dừng không xóa nợ, không xác nhận thanh toán và không chấm dứt hợp đồng.

## Làm sao bật lại hóa đơn sau khi tạm dừng?

Trong **Quản lý hợp đồng**, một bên chọn **Đề nghị bật lại**, bên kia chọn **Đồng ý bật lại**. Khi hai bên đồng ý, quản lý tiếp tục từ kỳ tiếp theo, không phát hành bù cho thời gian dừng. Hai bên tự thu xếp tiền thuê kỳ đầu khi bật lại và chi phí trong khoảng dừng. Với điện nước theo chỉ số, chủ nhà cung cấp mốc đầu kỳ mới.
