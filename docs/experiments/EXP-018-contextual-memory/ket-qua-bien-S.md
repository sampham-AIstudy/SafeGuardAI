# Biên của cụm chỉ người ở tin đầu

Trên bảy ô đã đăng ký, cách thu hẹp vùng theo từ mở đầu phần việc khớp phiếu ở sáu ô. Hai đối chứng là giữ rỗng khi gặp cụm lạ (đúng một ô) và lấy cả vùng đến dấu câu (đúng hai ô). Bốn ô dùng lại đúng một cách gọi “người còn lại”. Đây là chẩn đoán trên dữ liệu phát triển đã mở. [Đăng ký và mẫu số](tien-kiem-bien-cum-S.md)

| Tin và vai được chấm | Vùng thô | Đoạn sau khi thu hẹp | Đối chiếu phiếu |
|---|---|---|---|
| Cậu ấy nhờ…, bên phải | 45–81 | 45–58 người còn lại | Đúng, dừng trước “giữ” |
| …nhờ cậu ấy, bên trái | 34–47 | 34–47 người còn lại | Đúng ngay từ vùng thô |
| Loan nhờ…, bên phải | 29–77 | Rỗng | Bỏ sót 29–55, giữ vùng để xét |
| Yến nhờ…, bên phải | 82–118 | 82–95 người còn lại | Đúng, dừng trước “giữ” |
| …nhờ Tâm, bên trái | 74–87 | 74–87 người còn lại | Đúng ngay từ vùng thô |
| Nhờ bạn chuyển hai bìa, bên phải | 34–67 | 34–37 bạn | Đúng, dừng trước “chuyển” |
| Tổ ảnh nhờ để nguyên dấu giờ, bên phải | 11–28 | Rỗng | Đúng, câu chỉ nêu việc sau “nhờ” |

Vị trí tính theo ký tự trên tin đầy đủ, không gồm điểm cuối. Cả sáu vùng có người đều chứa trọn đoạn chuẩn. Vùng thô lấn sang hành động ở bốn ô có người và nhận cả lời dặn làm người ở ô cuối. Cách thu hẹp tránh cả năm lỗi ấy nhưng bỏ sót mô tả xe đạp. Trong ba lần thu hẹp tốt hơn cả hai đối chứng, hai lần cùng dùng từ “giữ”, lần còn lại dùng “chuyển”. Sáu từ rút từ dữ liệu phát triển cũ là chuyển, chọn, dùng, giữ, làm, xem. Cả “đi” lẫn “cất” đều ngoài bảng. Thêm “đi” riêng lẻ còn có thể cắt sai trước phần mô tả chiếc xe. [Mã khóa trước khi chấm](../../../experiments/exp018/bien_s/read_s.py) · [Quy tắc lấy bảng và chọn S](../../../experiments/exp018/bien_s/run_dev.py)

Trong 16 S khác văn bản, cả ba phương án giữ đủ 22 đoạn cũ đã đúng, lấy lại đúng năm đoạn quen và đạt 32/32 ID. Số đoạn khớp trên 32 ô lần lượt là 27 khi để trống bên lạ, 29 khi lấy vùng thô và 31 khi thu hẹp. Không gán sai người ở phần dẫn, đảo vai ở cặp bị động hay thêm ID thiếu căn cứ theo phiếu. Hai tin phụ chỉ chấm vai phải. Lượt phát triển duy nhất dùng Python trên CPU, 0,03 giây theo đồng hồ và 0,03 giây CPU người dùng, gồm khởi động và ghi vết. Mã khóa tại `843c900`. [Vết và vị trí của cả 18 tin](../../../experiments/exp018/bien_s/vet.json)

## Câu hỏi chuyển sang lượt sau

Hai hội thoại đã mở dùng cùng nguyên văn S về Loan. Lượt sau đều gọi tên Phong. Một tin nhắc nguyên văn “bạn đi chiếc xe đạp sơn đỏ”; tin kia diễn đạt lại thành “người đi xe đạp đỏ”. Ở S, còn hai cách đặt biên. Ở lượt sau, người kể đã dùng mô tả về xe đạp để nhận diện người. Có thể dùng vết riêng cho từng thời điểm để kiểm liệu căn cứ đến sau giúp giải được vai bỏ ngỏ mà vẫn bảo toàn điều hệ biết ở S. Hai lượt sau đều khẳng định cùng một người, nên riêng cặp này chưa kiểm được nguy cơ chọn nhầm một người cũng được mô tả tương tự. Trước khi đầu tư thêm vào quy tắc tách cụm, cần đối chiếu lỗi trên đường tới thẻ cảnh báo: một đoạn khớp phiếu chưa bảo đảm thẻ nói đúng ai yêu cầu việc gì. [Dữ liệu hai lượt](</home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/input.json>) · [Phân tích theo Vision](../../topics/information-network/quy-chieu-theo-ngu-canh.md)
