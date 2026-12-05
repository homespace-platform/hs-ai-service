---
document_id: hs-knowledge-contracts
title: Quy trình hợp đồng, trạng thái và giải thích thuật ngữ
audience: [tenant, landlord]
visibility: public
status: draft
version: 0.4.0
locale: vi-VN
last_reviewed: 2026-11-29
---

# Quy trình hợp đồng trên HomeSpace

Tài liệu giải thích quy trình **chung**. Hợp đồng, trạng thái ký và số liệu của một hợp đồng cụ thể là dữ liệu cá nhân: khi bạn đã đăng nhập, trợ lý AI đọc từ hệ thống của đúng tài khoản bạn. Hướng dẫn ký bằng VNPT SmartCA nằm ở tài liệu "Hướng dẫn ký số bằng VNPT SmartCA"; hóa đơn, hoàn cọc, gia hạn, phụ lục nằm ở tài liệu "Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục". Nội dung dưới đây là mô tả hệ thống, không phải tư vấn pháp lý.

## Một giao dịch thuê gồm những hợp đồng nào?

Với mỗi hồ sơ thuê có thể có:

1. **Hợp đồng cọc** (đặt cọc giữ chỗ): lập sau khi chủ nhà xác nhận đã nhận tiền cọc, có thể ký trước ngày vào ở. Hồ sơ không đặt cọc hoặc cọc bằng 0 đồng **bỏ qua hợp đồng cọc**: không tạo văn bản giữ chỗ 0 đồng, chữ ký cọc hay chứng từ cọc giả. Nếu số cọc chưa xác định thì cần đối soát hồ sơ, không suy ra được miễn cọc.
2. **Hợp đồng thuê**: bản nháp có thể được chuẩn bị sau khi xác nhận cọc. **Ký chính thức chỉ mở từ ngày bắt đầu thuê đã thống nhất và sau khi chủ nhà xác nhận tiền tháng đầu.** Người thuê được nhận nhà và hợp đồng có hiệu lực khi hai bên ký đủ.
3. **Phụ lục, văn bản gia hạn, thỏa thuận chấm dứt sớm**: văn bản riêng, có lượt ký riêng, liên kết với hợp đồng gốc.

HomeSpace không còn bước "biên bản nhận nhà" riêng: ngày thuê, chỉ số điện nước ban đầu và việc kích hoạt hợp đồng nằm trong hợp đồng thuê. Nếu có tranh chấp về bàn giao thực tế, dùng chức năng khiếu nại.

## Trạng thái hợp đồng hiển thị trên giao diện nghĩa là gì?

Nhãn trên trang hợp đồng thuê:

- **"Bản nháp"**: chủ nhà đang soạn; chưa gửi ký.
- **"Chờ chủ nhà ký"**: chủ nhà đã gửi yêu cầu ký SmartCA, đang chờ xác nhận trong ứng dụng VNPT SmartCA.
- **"Chờ người thuê ký"**: chủ nhà đã ký xong, đến lượt người thuê.
- **"Đang hiệu lực"**: hai bên đã ký đủ và chữ ký đã được kiểm tra.
- **"Hết thời hạn thuê"**: hết kỳ thuê nhưng còn phải hoàn tất hóa đơn cuối, trả nhà và quyết toán cọc.
- **"Đã đóng"**: đã hoàn tất quyết toán; PDF đã ký vẫn lưu để tra cứu.
- **"Đã chấm dứt"** và **"Đã hủy"**: không còn bước ký.

Với hợp đồng cọc, nhãn tương ứng là "Chờ chủ nhà ký", "Chờ người thuê ký", "Đã ký đủ", rồi "Đã hoàn tất HĐ cọc" hoặc "Đã chấm dứt".

## Làm sao để mở hợp đồng và biết bước tiếp theo?

1. Đăng nhập. Chủ nhà mở menu **"Hợp đồng cho thuê"**, người thuê mở **"Hợp đồng đi thuê"**, rồi chọn hợp đồng.
2. Trang hợp đồng có các tab: **"Tổng quan"**, **"Ký số & tài liệu"**, **"Thanh toán & cọc"**, **"Hủy / kết thúc"**, **"Nội dung hợp đồng"**, **"Lịch sử"**. Tab "Tổng quan" nêu bước tiếp theo và nút đi tới tab phù hợp.
3. Ký ở tab "Ký số & tài liệu"; hóa đơn và cọc ở "Thanh toán & cọc"; gia hạn, phụ lục, khiếu nại, kết thúc sớm ở "Hủy / kết thúc". Ứng dụng di động có cùng các tab.

## Cách ký hợp đồng trên HomeSpace

Hợp đồng được ký bằng **chữ ký số từ xa VNPT SmartCA**. **Chủ nhà ký trước, người thuê ký sau** trên cùng file PDF; mỗi bên xác nhận trong ứng dụng VNPT SmartCA trên điện thoại, không xác nhận nội bộ trong HomeSpace. Cả hai cần đã xác minh danh tính (KYC) và có chứng thư SmartCA khớp CCCD. Các bước bấm nút, trạng thái và lỗi thường gặp xem tài liệu "Hướng dẫn ký số bằng VNPT SmartCA".

Trước khi ký, kiểm tra tên các bên, địa chỉ thuê, giá, tiền đặt cọc, thời hạn, trách nhiệm, phụ lục và các khoản phí. Không ký nếu còn nội dung sai hoặc chưa hiểu; liên hệ bên còn lại hoặc chuyên gia phù hợp để được giải thích.

Ngày lập in trên Word/PDF là ngày kết xuất, khác với thời điểm chữ ký thực tế của từng bên; không ghi lùi chữ ký khi xử lý muộn.

## Đề nghị nhận nhà và bắt đầu hợp đồng sớm

Đề nghị "nhận nhà và bắt đầu hợp đồng sớm" được chủ nhà chấp nhận sẽ đổi ngày bắt đầu thuê và kỳ hóa đơn sang ngày mới; không giữ nguyên ngày thuê cũ. Các văn bản đã ký hoặc có ngày áp dụng riêng vẫn phải đối chiếu theo đúng ngày hiệu lực.

## Thuật ngữ thường gặp

- **Bên cho thuê:** cá nhân/tổ chức cho thuê bất động sản theo hợp đồng (chủ nhà).
- **Bên thuê:** cá nhân/tổ chức thuê bất động sản theo hợp đồng (người thuê).
- **Tiền thuê:** khoản tiền thuê theo kỳ ghi trong hợp đồng.
- **Tiền đặt cọc:** khoản tiền và mục đích ghi cụ thể trong hợp đồng. Không suy ra điều kiện hoàn hoặc trừ cọc nếu điều khoản không nêu rõ.
- **Thời hạn thuê:** khoảng thời gian thuê hai bên thỏa thuận.
- **Chữ ký số / VNPT SmartCA:** chữ ký điện tử từ xa gắn với CCCD, xác nhận bằng ứng dụng điện thoại. Hiệu lực pháp lý của từng vụ việc phải căn cứ pháp luật và tư vấn pháp lý; HomeSpace không cam kết kết quả pháp lý.
- **KYC / xác minh danh tính:** xác minh người dùng bằng CCCD trước khi ký số.
- **Phụ lục:** văn bản sửa đổi một số điều khoản của hợp đồng đang thực hiện, chỉ có giá trị khi hai bên đã ký đủ và đến ngày hiệu lực của phụ lục.
- **Văn bản gia hạn:** văn bản riêng kéo dài thời hạn thuê, chỉ áp dụng sau khi hai bên ký đủ.
- **Quyết toán cọc:** bước cuối hợp đồng xác định khoản khấu trừ và số tiền hoàn cho người thuê.

## Ba mốc thời gian khác nhau của một hợp đồng

1. **Thời điểm ký:** lúc các bên hoàn tất chữ ký. Ký đủ chưa có nghĩa thời hạn thuê đã bắt đầu.
2. **Thời điểm hiệu lực của hợp đồng/phụ lục:** hợp đồng đã ký đủ ở trạng thái "Đang hiệu lực"; phụ lục chỉ áp dụng từ **ngày hiệu lực ghi trên phụ lục**, dù đã ký trước đó.
3. **Thời gian thuê thực tế:** từ ngày bắt đầu thuê đến hết thời hạn thuê.

Cần phân biệt: đã ký đủ, đang có hiệu lực, đang trong thời hạn thuê, đã hết thời hạn thuê, đã chấm dứt và đã tất toán. Hợp đồng có thể đã ký đủ nhưng chưa đến ngày bắt đầu thuê; có thể đã hết thời hạn thuê nhưng chưa tất toán tiền cọc và chi phí cuối kỳ. Nhãn trạng thái có thể cập nhật chậm hơn thời điểm hết hạn một khoảng ngắn; khi đó thông tin ngày tháng là căn cứ chính.

## Ngày kết thúc và ngày thuê cuối cùng khác nhau thế nào?

HomeSpace tính **ngày kết thúc không bao gồm**: đó là ngày đầu tiên không còn thuộc thời hạn thuê. **Ngày thuê cuối cùng là ngày liền trước ngày kết thúc.** Ví dụ thuê 3 tháng từ 16/10/2026: ngày kết thúc (không bao gồm) là 16/01/2027 và ngày thuê cuối cùng là 15/01/2027. Số ngày còn lại tính cả ngày hôm nay và dừng ở ngày thuê cuối cùng.

## Phụ lục đã ký nhưng chưa tới ngày hiệu lực thì có áp dụng chưa?

Chưa. Điều khoản đang áp dụng tại một ngày là điều khoản trong hợp đồng gốc hoặc trong **phụ lục đã ký đủ có ngày hiệu lực không muộn hơn ngày đó** (nhiều phụ lục thì lấy phụ lục có ngày hiệu lực gần nhất). Phụ lục được tạo sau cùng chưa chắc là phụ lục đang áp dụng.

Ví dụ: hợp đồng gốc từ 16/10/2026; phụ lục 1 hiệu lực 16/11/2026; phụ lục 2 đã ký đủ nhưng hiệu lực 16/12/2026. Ngày 16/11/2026 điều khoản hiện hành là của phụ lục 1 và phụ lục 2 chỉ là "sắp áp dụng". Từ đúng ngày 16/12/2026 phụ lục 2 mới áp dụng.

Các trạng thái thường gặp của phụ lục:

- **Đang thương lượng hoặc chờ phản hồi:** chưa phải điều khoản hiện hành.
- **Đã duyệt, chờ ký:** chưa đủ chữ ký nên chưa có giá trị áp dụng.
- **Đã ký đủ, chờ đến ngày hiệu lực:** là điều khoản sắp áp dụng.
- **Đang áp dụng:** là phụ lục hiện hành tại ngày xem.
- **Đã bị thay thế, bị từ chối, đã rút hoặc hết hạn:** không phải điều khoản hiện hành.

Hóa đơn đã phát hành giữ nguyên số liệu tại thời điểm phát hành; phụ lục có hiệu lực sau đó không làm thay đổi hóa đơn cũ.

## Gia hạn được duyệt thì hợp đồng đã dài thêm chưa?

Chưa. Gia hạn do **người thuê** gửi yêu cầu trong khoảng **30 ngày cuối** trước ngày kết thúc thuê, chọn 1–36 tháng và ghi lý do. Chủ nhà xem xét. Khi được chấp thuận, HomeSpace tạo một **văn bản gia hạn riêng** để hai bên ký; hợp đồng hiện tại **chưa được kéo dài** cho tới khi văn bản gia hạn được ký đủ và áp dụng. Chi tiết từng bước nằm ở tài liệu "Hóa đơn hằng tháng, thanh toán, hoàn cọc, gia hạn và phụ lục".

Một số tình huống chưa thể gửi yêu cầu: chưa đến hoặc đã quá cửa sổ gia hạn, hợp đồng không còn hiệu lực, đang có phụ lục chờ hoàn tất, đang có đề nghị chấm dứt hoặc đã có yêu cầu gia hạn cho kỳ đó. Hệ thống kiểm tra lại khi bạn thao tác.

## Hết thời hạn thuê và hoàn cọc

Khi không có tiền cọc thực giữ thì bỏ qua chuyển khoản và xác nhận hoàn cọc. Hai bên vẫn phải hoàn tất hóa đơn kỳ cuối, xác nhận trả nhà và thống nhất các nghĩa vụ còn lại. Nếu cọc ban đầu bằng 0 nhưng sau đó đã thu cọc bổ sung thì quyết toán theo số tiền thực giữ. Các bước chi tiết xem tài liệu hóa đơn và hoàn cọc.

## Trợ lý AI có thể giải thích gì về hợp đồng của bạn?

Khi bạn **đã đăng nhập**, trợ lý có thể đọc dữ liệu hợp đồng của **chính tài khoản bạn** để trả lời: bạn có bao nhiêu hợp đồng, hợp đồng nào sắp hết hạn, đã ký đủ chưa, điều khoản và giá đang áp dụng, nội thất và các khoản phí, phụ lục hiện hành hay sắp áp dụng, điều kiện gia hạn lúc này, tình trạng hóa đơn, tiền cọc và hoàn cọc.

Giới hạn quan trọng:

- Trợ lý **chỉ đọc và giải thích**: không ký, không sửa điều khoản, không gửi hay chấp thuận gia hạn, không xác nhận thanh toán, không thay đổi dữ liệu. Muốn thực hiện, bạn thao tác trên trang hợp đồng của HomeSpace.
- Trợ lý chỉ thấy hợp đồng mà tài khoản đang đăng nhập là một bên. Khách chưa đăng nhập không xem được hợp đồng cá nhân.
- Dữ liệu được đọc lại ở mỗi câu hỏi và kèm thời điểm đọc. Nếu có nhiều hợp đồng, trợ lý hỏi bạn chọn hợp đồng nào thay vì đoán. Khi không đọc được dữ liệu, trợ lý nói rõ là chưa đọc được.
- Câu trả lời giải thích nội dung hợp đồng, không khẳng định tính hợp pháp và không thay thế tư vấn pháp lý.

Nếu một câu hỏi cần cả dữ liệu riêng và hướng dẫn chung, hai phần được trình bày tách nhau.

> Mẫu, điều khoản, các loại hợp đồng hỗ trợ và quy trình ký cần được rà soát cùng bộ phận pháp lý trước khi duyệt. Nội dung trên là bản làm việc đã đối chiếu với hành vi của hệ thống nhưng chưa được product owner hoặc pháp lý phê duyệt.
