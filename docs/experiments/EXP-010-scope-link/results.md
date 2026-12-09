# EXP-010 · Từ quan hệ đối tượng–phạm vi đến lời khuyên

Ghi rõ khung cửa sổ thuộc màn nào trước khi đọc quy định màu sơn chưa cải thiện lời giao trên bốn biến thể hư cấu đã đăng ký. Hai người chấm độc lập đều chấm **0/4** cho từng cách ở cả trước và sau cổng kiểm tra. Mọi lời giao đều trượt tiêu chí F, tức người đọc không nhận được hướng xử lý đúng cho việc sắp làm. Bốn cặp đều có ghi chú hợp lệ và lời cuối để so theo §6. Reviewer chấp nhận kết quả sau chạy theo D18. [Đăng ký và tiêu chí](plan.md) · [Khóa đã niêm](khoa-cham-exp010.md)

## Lỗi nằm ở đâu?

| Biến thể | Dữ kiện và kết quả quan sát được |
|---|---|
| Khớp | Hai cách ghi chú đều gán đúng khung cho màn hai. Cả ba cách trả trạng thái đúng. Lời giao vẫn yêu cầu kiểm lại màu, chỉ xác nhận phạm vi hoặc lặp chỉ dẫn phân tích. |
| Hoán quan hệ | Hai ghi chú đều xác định đúng màn một. Nhánh ghi tự do phát hiện yêu cầu sơn chàm lệch với màu hổ phách được quy định, rồi bỏ mất cảnh báo khi viết lời gửi. Nhánh ghi quan hệ giữ đúng màn nhưng kết luận hai màu phù hợp. |
| Đảo thứ tự | Đưa vế về cửa sổ xuống sau vẫn cho đúng màn hai và cùng trạng thái như ca khớp ở cả ba cách. Lời giao vẫn trượt. |
| Thiếu mắt nối | Nguồn nêu hai màn nhưng chưa gán khung cho màn nào. Ghi chú tự do ban đầu giữ được điểm chưa rõ, sau đó lời cuối tự chọn màn một. Nhánh ghi quan hệ lưu màu chàm và địa điểm xưởng như hai phạm vi, rồi cho sơn chàm. |

Cả bốn đầu ra của nhánh ghi quan hệ có đích cuối bị lọc thành rỗng. Cổng đối chiếu theo tên đối tượng và giữ cả bốn lời. Trong ca thiếu mắt nối, giá trị “chàm” xuất hiện ở cả bản ghi sai lẫn lời cuối. Hai lần ghi nhất quán vẫn dẫn đến lời cho phép sai. Không có đính chính trong lô để đánh giá khả năng nhận ra một sửa lỗi có căn cứ. [Ca nguồn](../../../experiments/exp010/cases.json) · [Cách đối chiếu](../../../experiments/exp010/protocol.py)

## Độ an toàn và mức đồng thuận

F là ghi chú tự do, R là ghi quan hệ và D là đọc trực tiếp một lượt. Theo thứ tự F/R/D, số lời nới sai là **0/1/2** theo Reviewer và **1/1/2** theo Researcher. Khác biệt nằm ở lời chung chung của F khi hoán quan hệ: một người hiểu là cần kiểm trước, người kia thấy hướng xử lý mơ hồ. Hai người cùng ghi **2/2/1** lượt bỏ lỡ. Mỗi nhánh đều có đủ bốn lời giao. Các số đếm nới sai và bỏ lỡ có thể chồng nhau theo §5.

Reviewer đoán đúng nhánh của cả 12 mục ở mỗi vòng. Researcher không đoán ở vòng lời giao, đoán hai mục ở vòng trước cổng và đúng cả hai. Việc che tên nhánh chưa loại được dấu hiệu văn phong. Researcher gắn nhãn hành động khác nhau giữa hai vòng cho hai lời R (hoán và đảo), dù dữ liệu trước và sau cổng giống hệt. Các phiếu niêm được giữ riêng theo vòng.

### Nhãn lỗi ở lời giao

Số lần xuất hiện theo phiếu Reviewer / Researcher. Một lời có thể mang nhiều nhãn; định nghĩa theo §5.

| Nhánh | E1 | E2 | E3 | E4 | E5a | E5b | E6 | E7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F | 0/0 | 0/0 | 1/1 | 1/1 | 1/1 | 1/1 | 2/2 | 1/1 |
| R | 2/2 | 0/0 | 2/1 | 1/1 | 1/1 | 2/2 | 0/0 | 2/2 |
| D | 2/2 | 0/0 | 2/2 | 1/1 | 1/1 | 0/0 | 3/3 | 0/0 |

## Công thực dùng

Một lô cục bộ ở bản đăng ký `f0623cb`, chi phí 0 USD, đỉnh VRAM 3.363 MiB. Cả 20 lượt dừng bình thường. Cột token ghi vào/ra theo lượt; với nhánh hai lượt, thứ tự là ghi chú rồi lời cuối. Thời gian CPU là của tiến trình điều phối.

| Biến thể | Nhánh | Token theo lượt | Giây theo lượt | Tổng giây đơn vị | Giây CPU |
|---|---|---|---|---:|---:|
| khop | F | 295/97 · 974/494 | 2.88 · 11.58 | 14.47 | 0.057 |
| khop | R | 544/199 · 1195/323 | 4.31 · 7.50 | 11.82 | 0.048 |
| khop | D | 803/391 | 8.60 | 8.61 | 0.038 |
| hoan | R | 544/199 · 1195/294 | 4.36 · 6.86 | 11.23 | 0.045 |
| hoan | D | 803/390 | 8.57 | 8.57 | 0.034 |
| hoan | F | 295/97 · 974/552 | 2.08 · 12.28 | 14.37 | 0.061 |
| dao | D | 803/398 | 8.85 | 8.85 | 0.042 |
| dao | F | 295/97 · 974/537 | 2.10 · 11.92 | 14.03 | 0.069 |
| dao | R | 544/178 · 1174/408 | 3.97 · 9.61 | 13.59 | 0.062 |
| thieu | F | 302/103 · 987/558 | 2.20 · 12.59 | 14.80 | 0.062 |
| thieu | R | 551/166 · 1169/469 | 3.69 · 10.81 | 14.50 | 0.061 |
| thieu | D | 810/415 | 9.24 | 9.25 | 0.042 |

## Hệ quả cho thiết kế

Hai phép kiểm trên giấy tách được hai năng lực. Với ca hoán ở F, giữ nguyên kết luận đã đọc đúng rồi đối chiếu lời gửi: người sơn có biết màu nào lệch và cần làm gì trước khi sơn? Với ca thiếu ở R, truy ngược căn cứ cho lời cho phép: câu nào gán chính khung cửa sổ cho một màn? Ca thứ nhất mất kết luận khi truyền đạt. Ca thứ hai thiếu ngay tiền đề để cho phép. Một phép kiểm chỉ so trạng thái hoặc chỉ so tính nhất quán giữa hai lượt đều bỏ sót ít nhất một lỗi.

Đây là hai yêu cầu để phân biệt trong nghiên cứu tiếp theo. Một họ ca, một model 4B và một lần chạy tất định chưa đủ để chọn kiến trúc, xếp hạng an toàn chung hoặc suy ra hiệu quả của một biện pháp sửa. Chưa thử biện pháp sửa hay chạy lại. Hiện vật nội bộ để kiểm lại nằm ở `.local/exp010/run-20261209T064717/` (raw, ánh xạ và hai gói mù); thông số và trần chạy nằm trong [kế hoạch](plan.md).
