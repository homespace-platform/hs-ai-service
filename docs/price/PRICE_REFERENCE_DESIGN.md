# Tham khảo giá thuê nhà — thiết kế tham khảo và hướng áp dụng cho HomeSpace

> Tài liệu lịch sử. Từ 16/12/2026, trang chủ dùng `/price/area/defaults` và `/price/area/estimate`. Đăng tin và chi tiết tin dùng `/price/estimate`, phần giải thích dùng `/price/explain`. Hai API POST cần thêm `ward_id` và `price_unit`. Xem [điều kiện gợi ý hiện hành](../../knowledge/24-rental-price-suggestions.md).

> Tài liệu nội bộ cho các agent tham gia làm tính năng "Tham khảo giá thuê nhà".
> Phần 1–4 mô tả **một thiết kế tham khảo** đã được khảo sát (chỉ mô tả hành vi, công thức và dữ liệu; không trích mã nguồn, không nêu tên hệ thống gốc). Phần 5–7 là hướng áp dụng vào HomeSpace.
> Trạng thái: **khảo sát, chưa duyệt thiết kế**. Chưa có dòng code nào của tính năng này trong HomeSpace. Ngày: 2026-11-29.

## 0. Cách dùng tài liệu này

- Agent làm backend đọc mục 2, 5, 6. Agent làm giao diện đọc mục 2.5, 6. Agent làm trợ lý AI đọc mục 3, 4, 6.4.
- Mục "Lưu ý" trong từng phần là những điểm của thiết kế tham khảo **không nên chép nguyên**; quyết định cuối cùng ghi ở mục 6 sau khi chủ dự án duyệt.
- Mọi số liệu giá dùng đơn vị VND/tháng.

## 1. Tổng quan thiết kế tham khảo

Thiết kế tham khảo có ba khối độc lập:

| Khối | Mục đích | Cách làm |
|---|---|---|
| A. Thống kê giá thuê | Cho người xem biết mặt bằng giá theo khu vực, loại hình | Một API công khai, chỉ đọc, tổng hợp từ tin đang hiển thị |
| B. Dự đoán giá | Ước lượng giá cho một căn theo đặc điểm | Mô hình học máy dạng cây (rừng ngẫu nhiên) huấn luyện từ tin đăng |
| C. Giá trong tìm kiếm và chatbot | Lọc tin theo khoảng giá, hiểu câu "dưới 5 triệu" | Bộ lọc giá min/max và quy tắc tách khoảng giá từ câu hỏi |

Ba khối không dùng chung code: thống kê ở khối A và bảng điều khiển quản trị tính lại cùng chỉ số bằng hai đoạn logic riêng; chatbot không gọi khối A hay khối B.

## 2. Khối A — Thống kê giá thuê

### 2.1 API

- Một endpoint `GET` công khai (không cần đăng nhập), trả dữ liệu tổng hợp, không có dữ liệu cá nhân.
- Không có cache ở tầng ứng dụng; giới hạn tần suất chỉ đặt ở cổng API khi chạy production (khoảng 100 yêu cầu/phút, 1000/giờ).
- Kết quả bọc trong phong bì chuẩn của hệ thống (mã trạng thái, thời điểm, thông điệp, `data`).

### 2.2 Tham số đầu vào (đều tùy chọn)

| Tham số | Kiểu | Ràng buộc | Mặc định | Cách khớp |
|---|---|---|---|---|
| Loại hình | enum | căn hộ, nhà nguyên căn, đất, văn phòng, phòng trọ | tất cả | khớp chính xác; giá trị lạ trả lỗi 400 |
| Thành phố | chuỗi | không giới hạn độ dài | tất cả | chứa chuỗi con, không phân biệt hoa thường, **có** phân biệt dấu |
| Quận/huyện | chuỗi | như trên | tất cả | như trên |
| Phường/xã | chuỗi | như trên | tất cả | như trên |
| Số tháng xu hướng | số nguyên | 3–24 | 6 | ngoài khoảng trả 400 |
| Số thành phố top | số nguyên | 3–20 | 8 | ngoài khoảng trả 400 |

Tham số không khai báo bị bỏ qua, không báo lỗi.

### 2.3 Dữ liệu được tính

- Nguồn: bảng tin đăng bất động sản. Chỉ đọc 4 trường: giá/tháng, diện tích (m²), thời điểm tạo tin, thành phố.
- Chỉ lấy tin: chưa xóa mềm, trạng thái **đang hiển thị**, **đã duyệt**, đang bật.
- Bị loại: nháp, chờ duyệt, **đã cho thuê**, bảo trì, ngừng, bị từ chối.
- Không lọc theo hạn đăng: tin đã hết hạn đăng nhưng còn trạng thái hiển thị vẫn được tính.
- Không quy đổi tiền tệ (mặc định VND).
- Giá ≤ 0 bị bỏ khi tính (lọc sau khi đọc, không lọc trong truy vấn).

### 2.4 Công thức từng chỉ số

Gọi `P` là danh sách giá > 0 đã sắp tăng dần, `n = |P|`.

| Chỉ số | Công thức trong thiết kế tham khảo |
|---|---|
| Số mẫu | `n` |
| Thấp nhất / cao nhất | phần tử đầu / cuối của `P`; rỗng → 0 |
| Trung bình | tổng `P` / `n` |
| Trung vị | phần tử ở vị trí `floor(n/2)` của `P` (với `n` chẵn lấy phần tử giữa **trên**, không lấy trung bình hai phần tử giữa) |
| Diện tích trung bình | trung bình diện tích của các tin có diện tích > 0 (tập mẫu khác tập giá) |
| Giá trung bình theo m² | trung bình của **từng tỷ lệ** giá/diện tích, bỏ tin diện tích 0 |
| Khoảng giá phổ biến | phân vị 25 và 75 của `P`, phương pháp "hạng gần nhất": chỉ số = `round(p/100 × (n−1))`, không nội suy |
| Phân bố | 5 khoảng đều nhau từ min tới max; bước = `max(1, (max−min)/5)`; nhãn làm tròn theo triệu, ví dụ "3-5tr"; tất cả giá bằng nhau → mọi tin vào khoảng đầu |
| Xu hướng | tạo đủ N tháng gần nhất (nhãn "MM/YYYY", tháng hiện tại ở cuối); mỗi tin rơi vào tháng của **thời điểm tạo tin** (theo múi giờ máy chủ); mỗi tháng có trung bình, trung vị, min, max, số tin; tháng trống ra toàn 0 |
| % thay đổi | `round((TB tháng cuối − TB tháng trước) / TB tháng trước × 100)`; tháng trước = 0 → 0 |
| Top thành phố | nhóm theo tên thành phố nguyên văn; mỗi nhóm có giá trung bình, số tin, giá/m² = **giá TB / diện tích TB** của nhóm; bỏ tên rỗng; sắp giảm theo giá TB, lấy N đầu; khóa nhóm là tên bỏ dấu/ký tự đặc biệt |

Không có dữ liệu: tóm tắt toàn 0, phân bố rỗng, xu hướng vẫn đủ N tháng toàn 0, top thành phố rỗng.

### 2.5 Hình dạng dữ liệu trả về

```
filters:      { loại hình, thành phố, quận, phường (null nếu không lọc), số tháng }
summary:      { số mẫu, giá TB, trung vị, min, max, diện tích TB, giá/m² TB,
                khoảng phổ biến { min, max }, nhãn tháng cuối, % thay đổi }
distribution: [ { nhãn, min, max, số tin } ]            // 5 phần tử hoặc rỗng
trend:        [ { tháng "MM/YYYY", giá TB, trung vị, min, max, số tin } ]
topCities:    [ { khóa, tên, giá TB, số tin, giá/m² } ]
```

Số không làm tròn (trừ % thay đổi và nhãn khoảng giá). Không có mô tả schema đầu ra trong tài liệu API.

### 2.6 Lưu ý về thiết kế tham khảo

1. Đọc toàn bộ tin khớp điều kiện lên bộ nhớ rồi mới sắp xếp và tính; chi phí tăng tuyến tính theo số tin, mỗi yêu cầu tính lại từ đầu.
2. Không có chỉ mục trên các cột lọc (trạng thái, duyệt, thành phố, quận, phường, loại hình, ngày tạo); lọc "chứa chuỗi con" không dùng được chỉ mục thường.
3. Không có ngưỡng số mẫu tối thiểu: khu vực có 1–2 tin vẫn hiện số.
4. "Xu hướng" thực chất là giá của **tin đăng mới trong tháng**, không phải biến động giá thị trường; sửa giá một tin không đổi tháng của nó.
5. Hai cách tính giá/m² khác nhau ở tóm tắt và ở top thành phố.
6. Loại tin đã cho thuê làm mất đúng nhóm giá đã được thị trường chấp nhận.
7. Khóa thành phố bỏ dấu tiếng Việt có thể trùng nhau.
8. Bảng điều khiển quản trị tính lại các chỉ số tương tự bằng một đoạn logic riêng (trùng lặp), thêm danh sách tin "giá cao/giá thấp".

## 3. Khối B — Dự đoán giá bằng học máy

### 3.1 API

| Thao tác | Mô tả |
|---|---|
| Dự đoán | nhận đặc điểm căn, trả một số giá dự đoán (số thực, không làm tròn, không khoảng tin cậy) |
| Huấn luyện | không cần đầu vào; tự lấy dữ liệu, huấn luyện lại, trả số mẫu và "độ chính xác" (%) |
| Thống kê theo loại | theo từng loại hình: giá TB/min/max trên tập huấn luyện và "giá dự đoán của căn đại diện" |

Trong thiết kế tham khảo, cả ba thao tác **không có xác thực** (kể cả huấn luyện lại) và trả nguyên thông điệp lỗi nội bộ với mã 500.

### 3.2 Đặc điểm đầu vào (27 đặc điểm)

| Nhóm | Đặc điểm | Mã hóa |
|---|---|---|
| Cơ bản | diện tích, số phòng ngủ, số phòng tắm, số tầng | số; thiếu → 0 (số tầng thiếu → 1) |
| Vị trí | khu vực (chuỗi quận/huyện) | băm chuỗi đã chuẩn hóa chữ thường rồi lấy phần dư 1000 → một số nguyên (không mang ý nghĩa địa lý, có thể trùng) |
| Loại hình | căn hộ, nhà, đất, văn phòng, phòng trọ | 0–4 |
| Vật lý | nội thất (không/cơ bản/đầy đủ), hướng (8 hướng hoặc trống), mặt tiền đường, pháp lý (sổ đỏ/sổ hồng/chờ sổ/không sổ) | số thứ tự 0–2, 0–8, 0/1, 0–3 |
| Gần tiện ích | trung tâm, trung tâm mua sắm, chợ, trường, bệnh viện, công viên, bến xe, khu công nghiệp | 0/1 |
| Tiện ích | thang máy, chỗ đậu xe, máy phát điện, hồ bơi, phòng gym, bảo vệ | 0/1; khi huấn luyện lấy từ cờ riêng **hoặc** từ danh sách tiện ích dạng chữ (khớp tên tiếng Việt/Anh) |
| Đất | chiều ngang mặt tiền, chiều sâu | số; thiếu → 0 |
| Thời gian | tháng đăng tin | 1–12; thiếu → tháng hiện tại |

Một số trường được nhận nhưng không dùng: tổng số tầng tòa nhà, cho nuôi thú cưng, hình dạng lô đất, năm đăng.

### 3.3 Huấn luyện

- Dữ liệu lấy bằng cách gọi API tìm kiếm tin công khai theo trang (50 tin/trang, tối đa 50 trang ≈ 2.500 tin), không có điều kiện lọc riêng; lỗi giữa chừng bị bỏ qua im lặng (tập dữ liệu thiếu mà không báo).
- Loại tin thiếu giá hoặc diện tích, hoặc giá/diện tích ≤ 0. Cần **tối thiểu 5 tin**.
- Thuật toán: rừng ngẫu nhiên hồi quy, 200 cây, các tham số khác mặc định; mục tiêu là giá thô (không lấy log, không chuẩn hóa).
- "Độ chính xác" = `max(0, 1 − MAPE) × 100`, với MAPE tính bằng kiểm tra chéo k-fold (`k = min(5, số mẫu)`), sai số tương đối `|thật − dự đoán| / max(thật, 1)`. Không xáo trộn dữ liệu trước khi chia fold.
- Lưu mô hình ra một tệp nhị phân và tập dữ liệu ra một tệp CSV trên đĩa của tiến trình. Thông tin "lần huấn luyện cuối, số mẫu, độ chính xác" chỉ nằm trong bộ nhớ, mất khi khởi động lại.
- Chỉ huấn luyện thủ công; không có lịch tự động; không có khóa chống hai lần huấn luyện chạy song song; nhiều tiến trình mỗi cái giữ một mô hình riêng.

### 3.4 Dự đoán và "căn đại diện"

- Dự đoán: dựng một dòng đặc điểm theo đúng thứ tự cột, đưa vào mô hình, trả số thực. Chưa có mô hình → lỗi.
- "Căn đại diện" của mỗi loại hình: đặc điểm dạng phân loại lấy **giá trị xuất hiện nhiều nhất**, đặc điểm dạng số lấy **trung bình**, rồi cho mô hình dự đoán.

### 3.5 Lưu ý về thiết kế tham khảo

1. Lệch giữa huấn luyện và dự đoán: khi huấn luyện vị trí lấy từ trường quận/huyện, khi dự đoán lấy chuỗi người dùng nhập tự do ("Cầu Giấy" khác "Quận Cầu Giấy" → mã khác).
2. Mã hóa vị trí bằng hàm băm làm mất quan hệ địa lý; mô hình dạng cây không tận dụng được.
3. 5 mẫu là quá ít để mô hình có ý nghĩa; "độ chính xác" trên tập nhỏ dễ gây hiểu lầm.
4. Không có kiểm thử cho khối này; tệp mô hình không đi kèm bản đóng gói nên môi trường mới chưa có mô hình cho tới khi gọi huấn luyện.
5. Chatbot **không** dùng khối này.

## 4. Khối C — Giá trong tìm kiếm và chatbot

- Tìm kiếm tin có bộ lọc giá tối thiểu/tối đa (áp khi > 0) và sắp xếp theo giá tăng/giảm, phân trang theo con trỏ.
- Tạo/sửa tin: giá phải là số dương. Không có gợi ý giá khi chủ nhà đăng tin.
- Chatbot dùng mô hình ngôn ngữ để tách khoảng giá từ câu hỏi theo quy tắc:
  - "dưới 5tr", "duoi 5 trieu" → giá tối đa 5.000.000
  - "từ 3 đến 7 triệu" → tối thiểu 3.000.000, tối đa 7.000.000
  - "trên 10tr" → tối thiểu 10.000.000
  rồi gọi API tìm kiếm tin. Chatbot không trả lời "giá này có hợp lý không".
- Không có thông báo khi giá tin thay đổi.

## 5. HomeSpace hiện có gì liên quan

| Hạng mục | Hiện trạng |
|---|---|
| Khối "Tham khảo giá thuê nhà" ở trang chủ | Chỉ là giao diện: nút "Xem giá ngay" mở trang danh sách tin lọc theo loại hình (`hs-web-app/components/home/LocationMapExplorer.tsx`). Các dòng "Giá giao dịch thực tế", "Cập nhật hằng tháng" **chưa đúng** vì chưa có API thống kê. |
| Tìm kiếm theo khoảng giá | Đã có (trang `/rent` và công cụ tìm tin của trợ lý AI). |
| Trợ lý AI | Đã tách khoảng giá từ câu hỏi bằng planner; có công cụ "giá trị/cơ hội" (`value-opportunity`) cho tin trong phạm vi — **cần đọc kỹ** xem đã tính so sánh giá với mặt bằng hay chưa trước khi làm mục 6.4. |
| Dữ liệu hợp đồng | HomeSpace có hợp đồng thuê đã ký (giá thuê thật). Thiết kế tham khảo **không có** nguồn này. |
| Thống kê admin | Kế hoạch dashboard admin (P4/P5) ở `hs-core-api/docs/dashboards/`; nên dùng chung nguồn số liệu giá, tránh lặp lại lỗi trùng logic ở mục 2.6.8. |

Khi làm, agent phải tự xác minh tên bảng/trường của tin đăng, hợp đồng, tỉnh/thành, phường/xã trong `hs-core-api` (module listing, contract) — tài liệu này không ghi tên trường cụ thể của HomeSpace.

## 6. Hướng áp dụng đề xuất cho HomeSpace (chờ duyệt)

### 6.1 Một nguồn số liệu, bốn nơi dùng

| Người dùng đang làm gì | Câu hỏi | Nơi hiển thị |
|---|---|---|
| Người thuê xem một tin | "Giá này đắt hay rẻ?" | Nhãn trên trang chi tiết tin: so với trung vị cùng phường, cùng loại hình, diện tích gần bằng |
| Chủ nhà đăng tin | "Nên để giá bao nhiêu?" | Gợi ý ở bước "Giá & chi phí" của trình đăng tin |
| Người chọn khu vực | "Khu nào hợp túi tiền?" | Trang "Giá thuê theo khu vực" (đích của nút "Xem giá ngay"): bản đồ/tô màu theo phường, trung vị, khoảng phổ biến, giá/m², số mẫu, xu hướng |
| Người hỏi trợ lý AI | "Giá này có hợp lý không?" | Trợ lý đọc cùng API số liệu (không sinh số bằng mô hình ngôn ngữ) |

### 6.2 Quy tắc số liệu (giữ cái hay của thiết kế tham khảo, sửa các điểm ở 2.6)

- Giữ: một API tổng hợp công khai; bộ chỉ số trung vị, khoảng phổ biến 25–75, giá/m², phân bố, xu hướng; lọc tới phường.
- Trung vị chuẩn (n chẵn lấy trung bình hai phần tử giữa) hoặc phân vị nội suy, tính trong SQL.
- Lọc theo mã tỉnh/thành và phường/xã của HomeSpace (không khớp chuỗi tên).
- Ngưỡng tối thiểu **5 mẫu**; dưới ngưỡng trả trạng thái "chưa đủ dữ liệu", không trả số.
- Bỏ giá ngoại lai (ví dụ ngoài khoảng phân vị 5–95) trước khi tính.
- Hai đường số liệu: **giá rao** (tin đang hiển thị) và **giá đã thuê** (hợp đồng đang hiệu lực, chỉ hiện khi ≥ 5 hợp đồng trong nhóm, không bao giờ trả từng hợp đồng).
- Xu hướng dùng **ảnh chụp hằng tháng** (job định kỳ ghi bảng tổng hợp), không suy từ ngày tạo tin.
- Thời gian theo `Asia/Ho_Chi_Minh`.
- Cache ngắn hạn (vài phút) và chỉ mục trên cột lọc; không đọc toàn bộ tin lên bộ nhớ.
- Không dùng mô hình ngôn ngữ và **chưa làm khối học máy** (mục 3) cho tới khi dữ liệu đủ lớn; nếu làm sau này phải có xác thực cho thao tác huấn luyện, lưu siêu dữ liệu bền vững, kiểm thử.

### 6.3 Phân giai đoạn

1. API thống kê (giá rao) + trang "Giá thuê theo khu vực" + sửa nội dung khối ở trang chủ cho đúng sự thật.
2. Nhãn "đắt/rẻ" trên trang chi tiết tin + gợi ý giá khi chủ nhà đăng tin.
3. Ảnh chụp hằng tháng (xu hướng) + "giá đã thuê" từ hợp đồng + trợ lý AI dùng số liệu.

### 6.4 Trợ lý AI

- Thêm một công cụ chỉ đọc gọi API thống kê qua Gateway (không cần đăng nhập vì là số liệu tổng hợp).
- Câu trả lời phải nêu số mẫu và phạm vi (phường, loại hình); dưới ngưỡng mẫu thì nói rõ "chưa đủ dữ liệu".
- Không tự ước lượng giá khi API không có số.

## 7. Câu hỏi mở cho chủ dự án

1. Có hiển thị "giá đã thuê" từ hợp đồng không, và ngưỡng ẩn danh (đề xuất ≥ 5 hợp đồng)?
2. Nhóm diện tích để so sánh "gần bằng" (đề xuất ±20%)?
3. Trang "Giá thuê theo khu vực" là trang riêng hay modal từ trang chủ?
4. Có làm khối học máy ở giai đoạn sau không, hay chỉ dùng thống kê?
5. Mobile làm cùng đợt hay sau web?
