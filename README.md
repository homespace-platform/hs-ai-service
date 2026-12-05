# HomeSpace AI Service

## Tư vấn tìm phòng và câu hỏi tiếp theo

Khi trả từ hai kết quả cùng loại, AI dùng bảng để khách dễ đối chiếu, cả ở lượt tìm đầu
và các câu hỏi tiếp theo (ví dụ “tôi muốn thuê cho gia đình”). Bảng phòng được dựng từ dữ
liệu đầy đủ vừa đọc, giữ các cột và số thứ tự đang xét; lời tư vấn ngắn và lựa chọn chính
được tách riêng. Model nhận `tableRendered` để không kể lại từng phòng hay vẽ bảng trùng.
Danh sách hợp đồng, lịch hẹn và các khung giờ xem nhà cũng dùng bảng; giữ nguyên quyền
truy cập, phân trang và phân biệt lịch hiện tại với đề xuất đổi giờ chưa được duyệt.
Một kết quả, câu hỏi làm rõ, thông báo lỗi và hướng dẫn thao tác không bị ép thành bảng.

Trước khi tìm listing, AI thu thập khu vực/địa điểm, loại hình, ngân sách và số người ở.
Mỗi lượt chỉ hỏi tối đa hai thông tin còn thiếu, giữ các điều kiện khách đã cung cấp.
Khách có thể nói rõ chưa chốt loại hình, chưa biết số người hoặc chỉ muốn khảo sát giá;
hệ thống không tự đặt giới hạn thay khách. Thông tin sinh viên, người đi làm, gia đình hoặc
làm từ xa chỉ được lưu khi khách tự mô tả, không tự suy ra con nhỏ, phương tiện hay ngân sách.

Hội thoại được lưu đầy đủ trong MongoDB; tiêu chí, mục đích thuê và ID phòng đang xem được
giữ riêng trong `renterSearchState`, không phụ thuộc cửa sổ 8 tin nhắn gần nhất gửi cho model.
Khi khách trả lời riêng mục đích thuê (ví dụ “tôi muốn thuê cho gia đình”), hệ thống giữ nhóm
phòng và các điều kiện trước đó, đọc lại dữ kiện từ Core để tư vấn; không tìm tiêu đề theo
chữ “gia đình”, không tự thêm số phòng ngủ hay điều kiện về trẻ nhỏ. Nếu khách nói thêm ngân
sách, số người hoặc khu vực mới thì xử lý thay đổi đó trước khi tìm lại.

Lượt bổ sung đối tượng thuê dùng **bảng tư vấn riêng**, không lặp bảng ảnh và thông tin cơ bản
ở lượt tìm đầu: mỗi phòng có điểm phù hợp, điểm cần cân nhắc, tiện ích trong tòa nhà và các
địa điểm xung quanh liên quan. Một truy vấn giới hạn trong nhóm đang xem kiểm tra lại điều kiện;
một batch Nearby đọc quan hệ đã lưu, tối đa 5 địa điểm/nhóm/phòng. Mô hình đối chiếu toàn bộ
dữ kiện phòng cùng Nearby để chọn một phòng và giải thích ngắn bằng thông tin đã xác minh.
Sinh viên được hỏi đúng trường, người đi làm được hỏi nơi làm việc nếu chưa rõ; không tự
coi một trường bất kỳ là trường của khách hay suy ra quãng đường/thời gian đi làm. Không
tìm boundary, không gọi TomTom trong lượt tư vấn tiếp này. Nếu thiếu Nearby hoặc mô hình
tư vấn lỗi, vẫn hiển thị thông tin đã đọc được và không bịa điểm phù hợp/lựa chọn chính.
Địa điểm đã ghi nhận vẫn được liệt kê và cung cấp làm ngữ cảnh tư vấn khi kho chưa phủ đủ
phạm vi. Chỉ bằng chứng đủ phủ mới dùng để so sánh khoảng cách; số địa điểm nhiều/ít hay
nhóm đang thiếu không được biến thành điểm chất lượng hoặc kết luận khu vực không có tiện ích.

Câu bổ sung như “tôi là sinh viên thì nên chọn phòng nào?” đi cùng luồng tư vấn theo hoàn
cảnh, không rơi về bảng tìm kiếm cơ bản. Với nghề/lối sinh hoạt chưa có trong mẫu câu nhanh,
một bước AI ngắn đọc hoàn cảnh bằng JSON có trích dẫn nguyên văn, rồi lưu `renterProfile.description`
và chọn tối đa bốn nhóm Nearby liên quan. Ví dụ làm ca đêm, đã nghỉ hưu, vừa học vừa làm
được giữ chi tiết để tư vấn; không ép mọi khách vào cùng khuôn sinh viên/đi làm/gia đình.
Bước đọc hoàn cảnh không có tham số để tạo bộ lọc phòng hay gọi nhà cung cấp bản đồ. Nếu
khách đồng thời đổi ngân sách, khu vực, số người hoặc tiêu chí bắt buộc, các trích dẫn đó
được chuyển sang bộ lọc chuẩn để xử lý; không bỏ qua điều kiện mới. Thiếu thông tin hoặc
không xác minh được trích dẫn thì hỏi lại thân thiện, giữ nhóm phòng và tiêu chí cũ.

Khách có thể nói **“quay lại”**, **“trang trước”**, **“quay lại 2 trang”** hoặc **“xem lại nhóm
phòng đầu tiên”** để mở lại đúng nhóm đã xem. “Xem thêm” sau khi quay lại đi tới nhóm đã lưu
kế tiếp trước khi tìm tin mới. Memory giữ các nhóm ID và vị trí xem, tối đa 50 nhóm trong
200 ID đang lưu; không lưu ảnh, giá hoặc nội dung phòng. Mỗi lần mở lại kiểm tra đúng nhóm
với tiêu chí hiện tại qua Core và đọc lại dữ liệu công khai. Không tìm boundary hoặc gọi
TomTom trong thao tác điều hướng. Hết kết quả không xóa nhóm đang xem hay biến thành lỗi
không có phòng. Hội thoại cũ được khôi phục các nhóm từ toàn bộ lịch sử đã lưu, không cần
chat mới hay thay schema CSDL; bộ tiêu chí mới bắt đầu lịch sử nhóm mới.

Chat cũ bị gán nhầm từ khóa persona được khôi phục khi đọc, dựa vào lượt đã đưa từ khóa vào
trong toàn bộ lịch sử và nhóm phòng gần nhất cùng tiêu chí. Chỉ sửa ngữ cảnh sử dụng cho
lượt tiếp theo, không viết lại tin nhắn đã lưu; truy vấn cố ý tìm chữ “gia đình” trong tiêu đề
vẫn được giữ. Giá, khả năng hiển thị và các dữ kiện phòng luôn đọc lại từ Core.

Khi trả bảng kết quả, AI cân nhắc **một tin trong chính trang đang hiển thị**, tách biệt tin
boundary. Lời khuyên gồm link và tối đa hai dữ kiện đã kiểm chứng. Một lượt đánh giá chung
xử lý cả lựa chọn chính và boundary tùy chọn; nếu bước phụ lỗi, bảng kết quả vẫn được giữ.
Quy tắc áp dụng mọi tiêu chí, không chỉ WC: các hạng mục dùng chung (bếp, ban công, lối đi,
đồng hồ điện/nước...) không được lấy làm lý do ưu tiên, kể cả gợi ý boundary. Khi chưa có ưu
tiên cụ thể, so sánh tất cả hạng mục riêng/chung đã biết; không gán trọng số hay đặt riêng WC
lên trên tiêu chí khác. Chỉ hạn chế tư vấn một lựa chọn khi có phương án cùng loại, đủ cùng
dữ kiện, không kém riêng tư ở mục nào và tốt hơn ít nhất một mục. Nếu mỗi phòng có lợi thế
khác nhau hoặc thiếu dữ kiện, giữ lại để mô hình cân nhắc theo nhu cầu. Bảng và bộ lọc không đổi.
Sinh viên không đồng nghĩa chấp nhận dùng chung. Mục giống nhau ở cả nhóm (WiFi, phí quản lý,
sức chứa...) và điểm bất lợi không được dùng làm lý do tích cực; mô hình nhận danh sách
`usefulReasonFields` đã đối chiếu cho từng tin. Không có khác biệt có lợi thì không bịa lý do.
Lời khuyên dùng câu tự nhiên như “tiền thuê đã bao gồm phí dịch vụ và rác”, không dùng
“Phí dịch vụ/rác đã gồm trong tiền thuê: Có”. Bảng dữ kiện vẫn giữ nhãn để dễ đối chiếu.
Câu hỏi “vì sao bạn ưu tiên phòng được chọn?” đọc lại cả nhóm từ Core, chọn các khác biệt
có ý nghĩa và giải thích bằng bảng đối chiếu ngắn; không lưu bản sao giá/diện tích trong memory.

Sau kết quả, AI hỏi tối đa một câu để hiểu thêm mục đích thuê hoặc ưu tiên chưa rõ; không
lặp lại câu đã hỏi khi “xem thêm”. Persona giúp tư vấn và đặt câu hỏi, không tự trở thành
bộ lọc cứng. Nearby chỉ đọc kho địa điểm đã lưu, không gọi TomTom khi chat.

Các lượt hỏi tiếp về nhóm phòng (tiện ích tòa nhà, phí, nội thất, Nearby…) cũng có bước chọn
một tin chính theo nhu cầu và persona đã biết. Bảng giữ nguyên các cột/số thứ tự; lựa chọn chính
được thêm riêng bên dưới, không cắt nhóm xuống ba tin. Hỏi “tiện ích” chưa rõ sẽ làm rõ nguồn:
WiFi/thang máy/giặt phơi là tiện ích tòa nhà; trường học/siêu thị/bệnh viện bên ngoài là Nearby.
Câu “Các phòng trên có những tiện ích nào xung quanh?” phải gọi `get_listing_nearby_places`,
không được đọc tiện ích tòa nhà để trả lời thay.

Nearby dùng một batch `POST /api/v1/public/listings/ai/nearby-summary` cho nhóm tối đa 20 tin,
đọc các quan hệ đã lưu trong CSDL với `nearestPerGroup=5`. Bảng do ứng dụng dựng, mỗi nhóm
có tối đa 5 tên địa điểm trong phạm vi mặc định 2 km; đồng bộ trang đầu khi lọc nhóm tại
chi tiết tin đăng (5 địa điểm/trang). Khoảng cách chỉ dùng nội bộ để lọc và đối chiếu,
không hiển thị trong bảng AI, danh sách hay popup bản đồ. Không gửi toàn bộ 100 POI
của từng tin cho AI. Nhóm thiếu bằng chứng được ghi “Chưa có thông tin cho nhóm này”,
không suy ra không có tiện ích. Dữ kiện Nearby dùng để tư vấn chỉ lấy từ phạm vi đã phủ;
giáo dục chung không được xem là đúng trường đại học của sinh viên. Nếu thiếu bằng chứng vị trí,
AI vẫn có thể cân nhắc dữ kiện căn phòng, nhưng không bịa ưu thế về vị trí.

Gợi ý câu hỏi luôn có câu hỏi về Nearby sau kết quả. Memory chỉ giữ ID/phạm vi và các mã
trường dùng để giải thích; không giữ bản sao POI. Khi hỏi lại phải đọc dữ liệu mới từ Core.

“Vì sao bạn ưu tiên phòng được chọn?” đọc lại **toàn bộ nhóm phòng đang xét** từ Core,
cho mô hình chọn các tiêu chí liên quan và điểm cần cân nhắc từ ma trận đã kiểm chứng.
Ứng dụng dựng bảng tối đa 5 tiêu chí, mỗi phòng một cột cùng nhận xét ngắn; dữ kiện chung không
được trình bày thành lợi thế riêng. Bước này không tìm lại phòng, không gọi boundary hay
TomTom. Nếu lý do trước có Nearby, chỉ đọc lại các quan hệ POI đã lưu.

Khi câu hỏi đang về **tiện ích xung quanh**, bước đề xuất chỉ được dùng bằng chứng Nearby
liên quan; không lấy bếp, WiFi, phí Internet hay nội thất làm lý do chọn. Bộ đánh giá ở lượt
này chỉ nhận ma trận địa điểm, có thể không chọn khi dữ liệu chưa đủ phủ/không có khác biệt
đã xác minh. Bảng vẫn liệt kê các địa điểm đã ghi nhận, không suy nhóm thiếu là khu vực không
có tiện ích, không xếp hạng theo số POI. AI hỏi trường/nơi làm/loại tiện ích muốn ưu tiên khi
chưa rõ. Memory lưu hướng tư vấn `NEARBY` cùng ID và mã bằng chứng, không lưu tên POI hay
khoảng cách; câu “vì sao chọn phòng?” đọc lại cả nhóm và giải thích đúng hướng này bằng bảng,
không đổi sang lý do trong phòng. Các lý do cũ còn được xác minh được đối chiếu trước khi
bổ sung tiêu chí mới. Nếu bằng chứng đã đổi, nói chưa đủ cơ sở, không tự hợp thức hóa lựa chọn cũ.

API trả `suggestedQuestions` (tối đa bốn câu hỏi hoàn chỉnh), lưu cùng câu trả lời trong
lịch sử tài khoản và phiên khách. Frontend hiển thị ngay trên ô chat ở cả trang chat và
khung chat trang chủ. **Bấm gợi ý chỉ điền vào ô nhập; người dùng tự gửi.** Không dùng
biểu mẫu, chỗ trống điền thông tin hoặc tự gửi câu hỏi. Tin nhắn cũ không có trường này
vẫn đọc được; không đổi schema CSDL và không cần seed lại.

Kiểm tra: `uv run pytest tests/unit -q`. Sau cập nhật, khởi động lại AI service và tải lại
frontend. Ví dụ thử theo thứ tự:

1. “Mình là sinh viên muốn thuê phòng trọ.” → hỏi khu vực/ngân sách, chưa tìm listing.
2. “Ở phường Gò Vấp, TP.HCM, dưới 3,5 triệu, ở 2 người. Ưu tiên phòng rộng, mình đã có giường tủ.”
   → bảng bốn tin, chọn một tin chính; boundary chỉ hiện nếu có lợi thế đủ bằng chứng.
3. “Vì sao bạn ưu tiên phòng được chọn?” → đọc đúng tin chính, không nhầm boundary.
4. “Các phòng trên có những tiện ích nào xung quanh?” → bảng Nearby, chọn một phòng chính,
   không tìm boundary và không gọi TomTom.
5. “Xem thêm.” → trang tiếp theo, giữ ngân sách và nhu cầu; chọn một phòng chính trong nhóm mới,
   không tìm boundary lại.

## Gợi ý boundary theo ngữ cảnh người thuê

Kết quả chính luôn giữ nguyên điều kiện và ngân sách khách đã chốt. Ví dụ **dưới 4,5 triệu**:
43 tin khớp được phân trang như bình thường, mỗi trang mặc định4 tin. Công cụ phụ
`POST /api/v1/public/listings/ai/value-opportunity` lấy riêng tối đa8 ứng viên trong **4,5–5 triệu**.
Mốc500k tính từ **trần ngân sách**, không phải giá của một phòng trong bảng.
Nếu ngân sách dùng `<=4,5 triệu`, nhóm phụ bắt đầu **trên**4,5 triệu; nếu dùng `<4,5 triệu`,
căn đúng4,5 triệu có thể được cân nhắc nhưng lời gợi ý phải nói “chạm mức ngân sách”.

Core chỉ nới đúng cận trên tiền thuê, giữ các điều kiện khác: khu vực, loại hình, người ở,
ngày nhận, nội thất bắt buộc, chi phí khác, Nearby, v.v. Trường hợp cận ngân sách trong nhánh OR
không thể thay an toàn thì không mở rộng. Không xử lý lẫn giá theo người/m² với giá cả phòng/tháng.
Bộ ứng viên có giới hạn, đa dạng theo tin mới/diện tích/giá; không tải hàng nghìn tin cho AI lọc.

Trong bước đánh giá chung, AI dùng cùng mô hình listing đã cấu hình để đọc **toàn bộ nhóm đang hiển thị**,
nhu cầu và ưu tiên đã lưu. Không còn chọn riêng một phòng yếu làm đối chiếu, không bắt buộc đạt một ngưỡng
m² hoặc một field cố định. Một ban công đã có ở phòng rẻ hơn không đủ để gợi ý phòng đắt hơn chỉ vì có ban công.
AI được quyền không chọn nếu lợi ích nhỏ, không liên quan, còn thiếu bằng chứng hoặc phải đánh đổi quá nhiều.

`wholePageAdvantageFields` xác minh riêng từng field so với **từng phòng trên trang**: phải tốt hơn
cả nhóm theo dữ kiện so sánh được, không có phòng bằng/tốt hơn và không thiếu giá trị đối chiếu.
Không cộng lợi thế từng phần rồi hiển thị một field vốn đã có ở phòng rẻ hơn. Ví dụ WC
`Riêng/Chung/Chung/Chung` và ứng viên WC riêng thì **WC không phải lý do gợi ý**. Nếu ứng viên
rộng35m² trong khi cả nhóm tối đa29m², diện tích có thể làm lý do; AI vẫn cân nhắc tiền thêm,
nhu cầu và đánh đổi để quyết định chọn hoặc bỏ qua. Cùng quy tắc áp dụng WC/bếp/ban công,
nội thất, sức chứa, phí cùng đơn vị, ngày nhận và nội quy có nhu cầu rõ; không khóa theo diện tích.
Không coi khác tầng/nội quy là tốt hơn nếu chưa chứng minh đáp ứng đúng nhu cầu được nêu.
Toàn bộ field cấu trúc và các dòng thiết bị/nội quy được đưa vào ma trận (không cắt âm thầm
ở dòng24/field80); giới hạn tổng byte đầu vào vẫn được giữ. Nếu không có lợi ích hợp lệ hoặc AI
đánh giá không đáng thêm tiền, không render boundary và vẫn giữ bảng/lựa chọn chính.

Các nhu cầu định tính như “đã có giường tủ”, “ưu tiên phòng rộng”, “nội thất không quan trọng” được giữ
trong `searchState.needs` bằng lời khách nói, kể cả khi “xem thêm”; không biến chúng thành diện tích tối thiểu
hay bộ lọc nội thất do AI tự đoán. Câu “mình cần thuê phòng…” không chuyển sang hỏi hợp đồng cá nhân
chỉ vì đồng thời có từ “tiền thuê” và “mình đã có”. Bảng tìm phòng vẫn có diện tích và thông tin cơ bản;
câu “cho xem4 phòng” không tự yêu cầu một bảng kiểm kê giường tủ.
`valuePriorities` lưu field catalog, chiều HIGHER/LOWER/IGNORE và trích dẫn xác nhận tương ứng.
Nó chỉ hướng dẫn thứ tự đọc toàn bộ nhóm ứng viên và kiểm tra lý do gợi ý, không đổi bộ lọc cứng.
Ví dụ nội thất được khách nói là không quan trọng sẽ không được dùng để biện minh thêm tiền.

Payload đánh giá dùng nhãn chung và giữ nguyên giá trị/đơn vị từng tin để không vượt giới hạn đầu vào
vì lặp metadata. `verifiedComparisons` cung cấp các chênh lệch dữ kiện đã kiểm chứng cho AI đánh giá;
không phải thang điểm chất lượng. So sánh bằng nhau, khác đơn vị hoặc chưa biết không trở thành lợi thế.
Không loại đề xuất chỉ vì đếm được hơn3 điểm đánh đổi; chúng vẫn được giữ trong bằng chứng đánh giá nội bộ.
AI nhận rõ hai mức riêng: trần tìm kiếm chính và trần được cân nhắc thêm500.000đ; không từ chối ứng viên
chỉ vì cao hơn trần chính. Một lượt đánh giá đọc đủ từng ứng viên trước khi chọn; phần đánh giá nội bộ không
hiện ra khách hàng. AI chọn field có ý nghĩa, backend tự ghép các tin so sánh từ dữ kiện đã xác minh.

Đầu ra AI chỉ là ID và bằng chứng có cấu trúc; ứng dụng kiểm tra ID, dữ kiện thật, so sánh cả nhóm,
điểm tốt trùng với phòng rẻ hơn, các phí/điểm đánh đổi đã biết trước khi tự dựng lời gợi ý.
Không đưa mô tả quảng cáo, ảnh, độ yên tĩnh/an ninh hoặc dữ liệu thiếu thành lợi ích đã xác minh.
Ngày nhận đều trước/hôm nay không được xem là lợi thế “nhận sớm hơn”. Phí có đơn vị khác nhau không tự cộng
thành tổng khi chưa biết lượng dùng. Giá và dữ kiện listing luôn đọc mới; memory chỉ giữ tiêu chí/ID.

Chỉ hiện tối đa **một đoạn chữ ngắn có link dưới bảng**, ghi rõ tiền thuê, **vượt ngân sách bao nhiêu**
và **một lợi thế nổi bật đã kiểm chứng**, kèm một mốc nhóm ngắn khi so sánh được (ví dụ35m² so với
mức tốt nhất29m²). Không liệt kê so sánh từng tin, phí/đánh đổi hay lời nhắc dài.
Không thêm cột/card thứ5, không tăng trần ngân sách
trong state, không cộng ứng viên vào43 tin chính. Boundary chỉ được xét ở lần tìm đầu đã có kết quả,
hoặc khi đổi phường/tỉnh/thành. `searchState.boundaryArea` ghi dấu khu vực đã xét dù không có ứng viên.
Hỏi tiếp, so sánh Nearby, “xem thêm”, đổi giá/tiện nghi hoặc reset trong cùng khu vực không gọi lại
tool boundary. Chuyển khu vực mới có thể xét lại, vẫn tôn trọng từ chối vượt ngân sách.
“Xem thêm” chỉ lấy trang tiếp theo trong43 tin; ID gợi ý không nhập vào tập tin chính.
`matchedTotal` trong Core v2 là tổng khớp trước loại ID phân trang, tránh trừ số tin còn lại hai lần.

Không gọi nhóm phụ khi thiếu trần tiền thuê, không có tin chính, thiếu đơn vị tiền so sánh,
chỉ hỏi chi tiết/so sánh trong tập đã chọn, hoặc khách từ chối tăng ngân sách/gợi ý.
“Dưới/tối đa X” bình thường khác “X là hết khả năng, không thể tăng”. Quyết định từ chối được lưu
qua các lượt “xem thêm”, tải lại và các câu hỏi chi tiết; chỉ thay khi khách đổi ý rõ ràng.
Không có ứng viên thì bước đánh giá chung chỉ chọn tin chính. Có ứng viên cũng dùng cùng **một lượt OpenAI**;
không gọi TomTom/Geoapify và không ghi dữ liệu Nearby.
Nếu tool/model phụ lỗi, quá hạn hoặc không có lựa chọn thuyết phục, giữ nguyên bảng chính và bỏ gợi ý.

Cấu hình nghiệp vụ bắt buộc, không phải secret:
- Core `hs-api-service/src/main/resources/application.properties`: `listing.ai.value.max-extra-monthly=500000`, `listing.ai.value.candidate-limit=8`.
- AI `src/homespace_ai/application.properties`: `listing.value-advice.timeout-seconds=18` (tổng thời gian bước phụ).

Sau khi cập nhật, khởi động lại Core và AI service. Không cần đổi schema hay seed lại CSDL.
Kiểm thử offline: `uv run pytest tests/unit/test_nearby_followup_workflow.py tests/unit/test_nearby_listing_advice.py tests/unit/test_listing_value_advice.py tests/unit/test_boundary_pagination.py -q`.
Kiểm thử PostgreSQL nằm trong `AiListingSearchPostgresTest`, chỉ chạy với CSDL test dùng một lần.

FastAPI microservice for HomeSpace AI capabilities, local RAG knowledge base, and platform agent integration:

- Listens on port `8084` in local development.
- Registers as `HS-AI-SERVICE` with Eureka at `http://localhost:8761/eureka`.
- Is reached by client applications through API Gateway:
  - User Q&A: `/api/v1/ai/**`
  - Admin Knowledge Base: `/api/v1/admin/ai/**` (strictly authorized by `GatewayRouteAuthorization` for role `ADMIN`).
- Validates internal Gateway secret `X-Internal-Secret` to reject untrusted direct traffic on port 8084.
- Storage: Dedicated PostgreSQL instance with `pgvector` on port `5433`; AI conversation history uses the existing MongoDB container on port `27017` in its own `homespace_ai` database.
- Local Embedding: `intfloat/multilingual-e5-small` via `sentence-transformers` running on CPU (384-dimensional vector, normalized).
- Generative Layer: OpenAI Responses / Disabled mode for synthesis with source citations.

Listing search and comparison use live Core listing data. Landmark and nearby criteria use
Core's existing place store and verified straight-line distances when that data is available.
Missing coverage is not treated as proof that no amenity exists. Chat never scans providers
or calls TomTom/Geoapify; no nearby provider API key is required in the AI service.

---

## 1. Quick Start Locally

### Step 1: Start PostgreSQL AI (pgvector)

In `hs-infra`, the `postgres-ai` container runs `pgvector/pgvector:pg16` on host port `5433`:

```powershell
cd D:\Workspace\homespace\hs-infra
docker compose -f docker-infra.yml up -d postgres-ai mongodb
```

> **Kiểm tra cổng 5433:**
>
> ```powershell
> Get-NetTCPConnection -LocalPort 5433 -ErrorAction SilentlyContinue
> ```
>
> Nếu cổng 5433 đã bị chiếm bởi tiến trình khác, bạn có thể đổi port mapping trong `docker-infra.yml` (ví dụ `5434:5432`) và cập nhật `AI_DATABASE_URL` trong `.env` tương ứng.

The AI service also needs `AI_MONGODB_URI` (see `.env.example`). Conversation endpoints
create their index automatically at startup. History is scoped to the authenticated
Gateway user ID; deleting a conversation removes its stored messages.

### Step 2: Install Dependencies & Run Database Migrations

In `hs-ai-service`:

```powershell
cd D:\Workspace\homespace\hs-ai-service
Copy-Item .env.example .env
uv sync
uv run alembic upgrade head
```

Generate a private Gateway trust value, then set the **same** value as
`GATEWAY_INTERNAL_SECRET` in `hs-ai-service/.env` and
`hs-gateway-server/.env.dev` before using authenticated AI endpoints:

```powershell
[Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
```

The old example value `hs-internal-gateway-secret-dev-2026` is rejected. Do
not commit either real `.env` file. Restart Gateway and AI Service after the
change. If `GENERATION_PROVIDER=disabled`, retrieval still works but `/agent/ask`
returns `GENERATION_UNAVAILABLE` with citations instead of pretending an
excerpt is a generated answer.

### OpenAI generation and model allocation

Set `GENERATION_PROVIDER=openai` and `OPENAI_API_KEY` in the ignored server-side
`.env`. Do not expose the key to the frontend, screenshots, logs, or Git.
Gemini/Groq clients and fallback configuration are no longer used.

| Task | Default model | Purpose |
| --- | --- | --- |
| RAG / admin general answers | gpt-4o-mini | Lower-cost answers from retrieved documents |
| Listing tool planning | gpt-4.1-mini | Strict native function calls using the Core field catalog |
| Listing answers / comparisons | gpt-4.1-mini | Ground answers in full live public Core evidence |

Each model can be changed independently via `OPENAI_RAG_MODEL`,
`OPENAI_TOOL_MODEL`, and `OPENAI_LISTING_MODEL`. GPT reasoning models use
`OPENAI_REASONING_EFFORT=low`; non-reasoning models use `GENERATION_TEMPERATURE`.
Models must support Responses API; the tool model must also support strict function calling.
The defaults above are non-reasoning models: no reasoning parameter is sent.
Local mocked tests verify routing and request compatibility, not live model answer quality.

Embedding remains local: `intfloat/multilingual-e5-small`. No re-ingestion or
OpenAI embedding cost is required. RAG retrieval and Core authorization are unchanged.
Core tool JSON is passed intact: no field filtering or payload compaction is introduced.
Provider context windows and account token/rate limits still apply.

Responses requests use `store=false` (this does not override OpenAI abuse-monitoring
retention). Logs contain task/model/token usage, including cached and reasoning tokens;
never prompts, tool result bodies, API keys or provider error bodies. Use these logs and
the OpenAI project usage dashboard to track spend. Prepaid credit can still run out.
No automatic upgrade to a more expensive model is enabled.

Output budgets (not input payload caps) default to 4096 tokens for RAG/planning and
16384 for listing answers. If an answer hits the output budget, retry once with twice
the budget (maximum 32768), never present a partial answer. Retries can incur extra
cost. HTTP 429/transient network/5xx failures are retried once; exhausted billing
quota, auth failures and invalid requests are not retried. Restart AI service after
changing `.env`.

Listing follow-ups persist internal `listingContext` (displayed IDs in their original order)
on assistant messages in the existing owner-scoped Mongo history. No Mongo migration is
required. Legacy conversations recover references from assistant Markdown. Unambiguous
comparisons/recommendations/ordinals re-read these IDs from Core without a paid planner call;
new searches still use the native tool planner. This state is not a cache of prices or availability.
The answer prompt allows grounded ranking/calculations and distinguishes rent from total costs.
Missing tool plans ask for clarification rather than claiming an API outage. Diagnostic events
`listing_tool_selected`, `listing_plan_missing`, and `listing_request_failed` include request ID
and failure stage/type/status, never prompt/history, bearer tokens, or response bodies.

Listing presentation: ask responses and saved assistant messages expose `listingIds` and
`listingPositions`. Browse returns a short introduction plus verified IDs, not Markdown links
or card facts. Generated listing answers use strict OpenAI Structured Outputs (`answer`,
`listingIds` with an enum of fresh tool-result IDs), validated again by the application.
Recommendation IDs are separate from the full internal follow-up scope. Web hydrates each
card through the existing public Core listing-detail API, using a dedicated compact chat card; clicks open
a new tab with `noopener noreferrer`, preserving the conversation. Reads are lazy, deduplicated
in flight, limited to three concurrent requests, and not cached across reopens. Hidden/expired
listings render unavailable; transient read errors can retry. Old saved messages default to no
cards (their existing links also open new tabs). No Mongo migration or paid live test is required.

Verification (unit tests do not call the paid API):

```powershell
uv run pytest tests/unit -q
# Opt-in: three paid smoke requests with synthetic data, no DB/Gateway calls.
uv run python scripts/smoke_openai.py --live
```

### Step 3: Run Ingestion Worker (Terminal 2)

The worker processes asynchronous embedding jobs safely with lease-based locking and atomic version activation:

```powershell
cd D:\Workspace\homespace\hs-ai-service
uv run python -m homespace_ai.knowledge.ingestion.worker
```

### Step 4: Start AI Web API (Terminal 1)

```powershell
cd D:\Workspace\homespace\hs-ai-service
uv run uvicorn homespace_ai.main:app --app-dir src --host 0.0.0.0 --port 8084 --reload
```

---

## 2. Ingest Sample Knowledge Documents

Use Admin at `http://localhost:5000/operations/knowledge` to drag/drop or select up to 50 Markdown files (1 MB each). Upload creates the next numeric version and queues a worker job, even when contents are unchanged. `README.md` is excluded. `visibility: admin` remains restricted to admins. You can also use the CLI:

```powershell
uv run python -m homespace_ai.knowledge.ingestion.cli_import --dir knowledge
```

Identity is the normalized filename (Unicode NFC, case-insensitive), not the front-matter document_id. Version numbers are server-managed: 1, 2, 3, ...; migration preserves existing document IDs. Do not re-run the CLI after every restart: PostgreSQL persists the documents and vectors.

On startup the service imports `knowledge/*.md` in the background, one file at a time. A file whose content already exists as a version (or whose document is archived) is skipped, so later Admin edits survive restarts; changing the file in the repo publishes a new version that replaces them.

Choose **Mở và chỉnh sửa Markdown**, edit the full Markdown with YAML metadata, and click **Cập nhật và áp dụng version mới**. Every save increments the version; a stale editor receives 409 rather than overwriting a newer update.

The old active version remains available until replacement succeeds. Activation and deletion of obsolete vector chunks happen in one transaction. Failed ingestion leaves the old vectors intact. Version text/metadata and jobs remain as audit history; retired versions are archived. An older worker cannot roll back a newer active version. Archived documents cannot be edited by this workflow.

Apply the additive migration, then restart both API and worker on the updated code:

```powershell
uv run alembic upgrade head
```

Legacy duplicate filenames produce a conflict rather than silently merging documents. Legacy approve/publish routes remain for old drafts and retrying failed ingestion; new uploads/edits do not need those manual steps.

---

## 3. Endpoints & Gateway URL Mapping

Gateway automatically strips route prefixes:

- Admin calls enter Gateway at `/api/v1/admin/ai/...` and are rewritten to `/admin/...` at FastAPI.
- User calls enter Gateway at `/api/v1/ai/...` and are rewritten to `/...` at FastAPI.

### Admin Knowledge Endpoints (Requires role `ADMIN`)

| Purpose                    | Gateway Path                                        | Service Internal Path                     | Method             |
| -------------------------- | --------------------------------------------------- | ----------------------------------------- | ------------------ |
| Upload Markdown document   | `/api/v1/admin/ai/knowledge/documents`              | `/admin/knowledge/documents`              | `POST` (multipart) |
| Upload multiple files      | `/api/v1/admin/ai/knowledge/documents/batch`        | `/admin/knowledge/documents/batch`        | `POST` (202, files[]) |
| Open editable Markdown     | `/api/v1/admin/ai/knowledge/documents/{id}/content` | `/admin/knowledge/documents/{id}/content` | `GET` |
| Save next Markdown version | `/api/v1/admin/ai/knowledge/documents/{id}/content` | `/admin/knowledge/documents/{id}/content` | `PUT` (202, markdown + expectedVersionId) |
| List documents (paginated) | `/api/v1/admin/ai/knowledge/documents`              | `/admin/knowledge/documents`              | `GET`              |
| Document detail & versions | `/api/v1/admin/ai/knowledge/documents/{id}`         | `/admin/knowledge/documents/{id}`         | `GET`              |
| Patch draft metadata       | `/api/v1/admin/ai/knowledge/documents/{id}`         | `/admin/knowledge/documents/{id}`         | `PATCH`            |
| Approve document           | `/api/v1/admin/ai/knowledge/documents/{id}/approve` | `/admin/knowledge/documents/{id}/approve` | `POST`             |
| Publish (enqueue job)      | `/api/v1/admin/ai/knowledge/documents/{id}/publish` | `/admin/knowledge/documents/{id}/publish` | `POST` (202)       |
| Reindex active version     | `/api/v1/admin/ai/knowledge/documents/{id}/reindex` | `/admin/knowledge/documents/{id}/reindex` | `POST` (202)       |
| Ingestion job status       | `/api/v1/admin/ai/knowledge/jobs/{jobId}`           | `/admin/knowledge/jobs/{jobId}`           | `GET`              |
| Archive document           | `/api/v1/admin/ai/knowledge/documents/{id}/archive` | `/admin/knowledge/documents/{id}/archive` | `POST`             |
| Diagnostic vector search   | `/api/v1/admin/ai/knowledge/search`                 | `/admin/knowledge/search`                 | `POST`             |

### User Endpoints (Authenticated)

| Purpose                     | Gateway Path              | Service Internal Path | Method |
| --------------------------- | ------------------------- | --------------------- | ------ |
| Ask AI agent (RAG Q&A)      | `/api/v1/ai/agent/ask`    | `/agent/ask`          | `POST` |
| Gateway identity diagnostic | `/api/v1/ai/auth/me`      | `/auth/me`            | `GET`  |
| Ping                        | `/api/v1/ai/ping`         | `/ping`               | `GET`  |
| Liveness Probe              | `/api/v1/ai/health/live`  | `/health/live`        | `GET`  |
| Readiness Probe             | `/api/v1/ai/health/ready` | `/health/ready`       | `GET`  |

### Frontend entry points

- Web app: `http://localhost:3000/chat?channel=ai` calls the Gateway ask API.
  AI sessions are persisted in MongoDB, scoped to the authenticated owner.
- Admin portal: `http://localhost:5000/operations/knowledge` supports Markdown
  bulk upload, Markdown editing with automatic versioning/ingestion, job status, reindex, archive,
  and diagnostic retrieval. All actions use Gateway URLs and the logged-in
  admin's bearer token.
- Sample files are working drafts: Admin must review them before upload/apply. This action now explicitly queues ingestion automatically, irrespective of the file's `status` field.

---

## 4. Model Caching & Offline Operation

- The local embedding model `intfloat/multilingual-e5-small` (~470 MB) is downloaded on first use and permanently saved to `MODEL_CACHE_DIR` (`./models_cache`).
- Subsequent restarts and queries run 100% offline from the local cache on CPU without making external network calls.
- Chunks are prefixed with `passage: ` and user questions are prefixed with `query: ` as specified by the E5 model family.

---

## 5. Security & Verification

1. **Gateway Internal Token (`X-Internal-Secret`)**:
   Gateway strips incoming client headers and attaches a trusted internal secret. Any direct requests to port 8084 lacking this secret are rejected with `403 Forbidden`.
2. **Access Control (ACL)**:
   Documents with `visibility: admin` are filtered out at the SQL query level before cosine similarity computation and are never included in context prompts or citations for non-admin users.
3. **Prompt Injection Defense**:
   Knowledge chunks are treated as untrusted text data. The system prompt instructs the model to ignore any instructions inside document text attempting to override system behavior.
4. **Realtime / Personal Data Detection**:
   Queries asking for personal state (current rent amount, listing approval status, contract signing state) are classified as `OUT_OF_SCOPE` without querying static documentation.

---

## 6. Testing & Quality Benchmarks

Test managed versions and legacy migration in a new disposable PostgreSQL database (removed afterward; no OpenAI requests or embedding downloads):

```powershell
uv run python scripts/test_managed_knowledge.py
```

Run unit and contract tests without changing a database:

```powershell
uv run pytest -v
```

Database integration tests are deliberately skipped in the default run. To run
them, point `AI_DATABASE_URL` at a **dedicated database whose name ends in
`_test`**, apply migrations there, and set `HS_RUN_RAG_INTEGRATION=1`.
The Vietnamese benchmark additionally needs `HS_RUN_RAG_BENCHMARK=1` and
approved sample knowledge in that isolated database. Never point the benchmark
at a development/production database: the original test approves draft records.

```
Set-Alias uv "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe"

ter1:
uv run uvicorn homespace_ai.main:app --app-dir src --host 0.0.0.0 --port 8084 --reload

ter2:
uv run alembic upgrade head
uv run python -m homespace_ai.knowledge.ingestion.worker
```

API and worker validate the RAG tables/columns at startup. If `worker_heartbeats`
or other knowledge tables are missing, startup stops with a migration instruction
instead of repeatedly failing or registering an unusable API in Eureka. Run the
migration in the service folder using the same `AI_DATABASE_URL`, then restart
both processes. `/health/ready` also rejects an incomplete schema.

In Admin, 100% upload means file bytes have been sent, not that ingestion has
completed. The UI shows a separate waiting-for-API state and limits batch request
waiting to 60 seconds. After a timeout, inspect the document list before retrying:
the server might already have saved some files, and retrying creates new versions.

## Conversation quality update — 01/11/2026

Fee comparisons now use a compact table followed by verified, objective-specific advice.
Fee comparisons show the published rates only: no automatic fixed/monthly totals, no extra vehicle-count
question to calculate them, and no Nearby suggestion chip after this topic. A Nearby inventory question
shows the places table without an unsolicited room verdict; explicit recommendation requests still work.
Restart **AI service**, then reload chat to apply this revision.
No seed, schema migration, database reset or new environment variable is needed for this update.

Next-question chips follow the active listing/contract/appointment topic and business state; clicking
still only fills the existing composer. No chat request scans TomTom or performs a business write.
See [implementation and test report](docs/AI_CONVERSATION_QUALITY_IMPLEMENTATION.md) for the changes,
commands, recorded model smoke and the remaining manual acceptance checks.
