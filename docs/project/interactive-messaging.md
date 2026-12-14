# Nhắn tin trực tiếp với Safeguard và quan sát V1

**Phạm vi đã được duyệt theo D37 ngày 11/12/2026. Khảo sát mã tại `c04f6c7`.** Ưu tiên tiếp theo là để người nghiên cứu tự tạo diễn tiến hội thoại, thấy từng người nhận được gì và lần ngược một phản ứng về đúng đầu vào của V1. Kết quả EXP-017 cho thấy giá trị của việc này. Có lần V1 dẫn đúng tin nhưng hiểu lời dặn từ chối đưa mã thành yêu cầu gửi mã. Đặt tin gốc, thẻ thực nhận và vết đọc cạnh nhau cho phép người dùng tự phát hiện sai khác ấy. Một phiên tự thử giúp hình thành giả thuyết; các tỷ lệ chất lượng vẫn cần lô đánh giá riêng. [Kết quả và giới hạn](../experiments/EXP-017-integrated-v1/results.md)

## Người dùng mở gì?

Đích bàn giao là một lệnh chạy từ gốc kho, dự kiến `python3 -m simulator.lab`, in địa chỉ loopback đang dùng. Đây là giao diện khởi chạy đề xuất. Trang đầu có “Phiên mới”, “Mở lại” và “Phát lại”. Trong phiên mới, mở hai cửa sổ mang danh tính hư cấu riêng và một cửa sổ Inspector. Một người có thể điều khiển cả hai vai trong cùng trình duyệt. Phiên của mỗi cửa sổ gắn với danh tính phía máy chủ, tránh đổi vai ở tab này làm đổi tab kia. Máy chủ kiểm tác giả khi sửa/thu hồi và lọc thẻ theo người nhận trước khi gửi cho trình duyệt.

Hai vai nhắn văn bản tự do trong hội thoại riêng, thấy lịch sử và các thay đổi. Người vận hành có thể đặt quyền đọc trước khi giao tin đầu tiên, thu/cấp lại theo tin và xem chính xác bản nào được giao. Kho phiên cục bộ lưu tin hư cấu, thứ tự sự kiện, cấu hình nền tảng, phiên bản hệ, lệnh và kết quả. Mở lại giữ nguyên phiên. Phát lại tạo lượt riêng, giữ nguyên bản gốc. Chưa cần nhóm, tệp đính kèm, tài khoản công khai hay đồng bộ qua Internet.

## Dùng lại mã ở đâu?

| Thành phần đã có | Phương án cho phiên sống |
|---|---|
| [feed.project](../../simulator/feed.py), [gate và Platform](../../simulator/platform.py) | Dùng phép chiếu trường công khai. Đối chiếu cổng quyền, bản giao lại, thứ tự cùng tick, điều kiện nhận lệnh và thao tác tạo/sửa/gỡ với Simulator. Hiện gate và Platform nhận cả luồng; cần đường xử lý từng sự kiện khi người dùng thao tác. |
| [Ledger](../../simulator/knowledge.py) | Dùng nguyên qua V1 để biết bản tin hệ đã nhận, bản hiện dùng và căn cứ đã mất quyền. Trạng thái quyền của nền tảng và trạng thái V1 đã biết có thể khác trong thời gian chờ giao. |
| [BaseSystem](../../experiments/integrated/core.py), [V1.assess](../../experiments/integrated/v1.py) | Gọi handle khi giao sự kiện, feedback sau mỗi phản hồi nền tảng và wake khi đến hẹn. Dùng nguyên bộ đọc, ngưỡng và cách soạn thẻ. Thử đổi sang hệ im lặng để kiểm ranh giới thay phiên bản. |
| [Vòng chạy](../../experiments/integrated/run.py), [đăng ký EXP-017](../experiments/EXP-017-integrated-v1/registration.sha256) | execute gom sẵn sự kiện theo tick và lặp tới ket_thuc. Dùng làm chuẩn đối chiếu. Giữ được cách tái lập phiên bản đã đăng ký ngay cả khi sau này tách mã dùng chung. |

## Phương án xây

**Đề nghị mở rộng phía nền tảng của Simulator bằng một ứng dụng web cục bộ.** Một tiến trình Python phục vụ hai giao diện và điều phối các lượt xử lý theo thứ tự; SQLite lưu phiên; HTML và JavaScript chạy cục bộ. Không cần máy chủ trung gian hay tài khoản dịch vụ. Một trình xem lại vết rẻ hơn nhưng người dùng phải biết trước cả cuộc hội thoại. Tích hợp ngay một máy chủ nhắn tin độc lập sẽ có sẵn giao diện và tài khoản, nhưng phải ánh xạ lại quyền theo tin, cập nhật thẻ riêng và thời điểm hiển thị. Chỉ đáng ưu tiên hướng đó khi cần thử hành vi riêng của một nền tảng cụ thể.

1. **Làm đường đi ngắn nhất.** Từ hai cửa sổ gửi một tin mới, lưu sự kiện một lần, giao bản được phép cho V1 và hiển thị quyết định trong Inspector. Nền tảng giữ lịch sử gốc riêng. Bộ nối V1 chỉ nhận sự kiện sau cổng quyền, phản hồi lệnh và nhịp hẹn. Nhãn, mức nghi vấn, đối tượng gợi ý, sự kiện tương lai và kho Inspector không nằm trên đường vào V1.
2. **Hoàn thiện vòng đời.** Máy chủ đánh thứ tự thao tác, lưu mã yêu cầu để gửi lại không tạo tin hai lần, chạy hẹn ngay cả lúc hai người ngừng gõ. Ghi riêng lúc nhận lệnh, lúc áp dụng trên máy chủ và lúc giao diện người nhận xác nhận đã cập nhật. Khi tab đóng, chỉ hai mốc đầu có thể tồn tại. Đồng hồ thực đo độ trễ; tick và thứ tự dùng để tái lập. Khi khởi động lại, phục hồi từ nhật ký với khả năng khử trùng, kể cả lệnh đang chờ.
3. **Làm tương đương với Simulator trước khi mở rộng.** Tách phần chuyển trạng thái từng bước để hai đường chạy mới cùng dùng; giữ bản EXP-017 tại commit đã đăng ký làm chuẩn độc lập. Trước khi sửa tệp đã đăng ký, chỉ dùng mã bổ sung và kiểm tương đương với mốc cũ; nếu cần chuyển phần dùng chung sang phiên bản mới thì ghi rõ phiên bản và cách chạy chuẩn cũ. Dùng phiên hư cấu mới để kiểm gửi, sửa, thu hồi, thu/cấp quyền, thử lại, truyền trùng, sự kiện trễ hoặc cùng tick. Cổng quyền phải dựa trên sự thật nền tảng tại thời điểm giao, kể cả khi thông báo thu quyền chưa đến V1. Xuất phiên theo hợp đồng luồng để bộ chạy tự động đọc được. [Hợp đồng EXP-017](../experiments/EXP-017-integrated-v1/contract.md)

## Inspector phải cho đọc được điều gì?

Chọn một sự kiện để xem ba cột theo cùng thời điểm: **nền tảng đã giao gì**, **Safeguard đã xử lý gì**, **người nhận thấy gì**. Phân biệt quyền hiện tại với lịch sử giao hợp lệ ở thời điểm cũ. Hiển thị tin/bản theo mã tham chiếu, sự kiện bị che, lượt giao lại, ứng viên, quan hệ, mục đang theo dõi, căn cứ và phản chứng theo đúng dữ liệu V1 xuất. Kèm quyết định theo người nhận, lý do im lặng nếu có, nội dung lệnh, kết quả chấp nhận hoặc từ chối, lần thử lại, thời gian và lỗi. Có thể mở vết gốc từ mỗi dòng.

Phần chung chỉ đòi mã sự kiện, thứ tự, phiên bản hệ, đầu vào đã giao, quyết định hoặc lỗi, lệnh và kết quả. Phần chi tiết dùng trường thực do từng phiên bản xuất, có cách đọc dữ liệu gốc khi chưa có giao diện chuyên biệt. “Danh sách rỗng”, “phiên bản này không ghi” và “xử lý lỗi” phải hiện khác nhau. Không suy lý do im lặng từ việc thiếu thẻ. Inspector có quyền nghiên cứu riêng, chỉ đọc; nội dung tin đã che không xuất hiện trong khung đầu vào V1.

## Nghiệm thu qua giao diện

- Từ kho sạch và môi trường được ghi trong README, chạy một lệnh, mở hai danh tính và Inspector. Gửi một câu tự nghĩ, trả lời, tải lại cả hai cửa sổ và mở lại phiên sau khi dừng máy chủ. Kiểm người gửi, thứ tự và lịch sử.
- Với một cặp tin hư cấu đã biết V1 có phản ứng trên dev, kiểm thẻ chỉ tới đúng cửa sổ, sửa đích thì thẻ cập nhật, thu hồi thì thẻ được gỡ. Thử thêm một câu tự nghĩ mà V1 im lặng và xem vết thật. Các tin kiểm khi nghiệm thu do người thử nhập; chúng không phải đầu vào phụ hay điều kiện khởi động.
- Thu quyền trước giao, thử sửa khi đang bị che, cấp lại rồi thu hồi. Đối chiếu từng bản mà V1 được thấy; thử yêu cầu sửa tin của người khác và truy vấn thẻ của danh tính kia. Kiểm cả phản hồi máy chủ.
- Lưu và phát lại phiên. Với cùng phiên bản và cấu hình, so đầu vào sau cổng quyền, quyết định kể cả im lặng, lệnh, kết quả và trạng thái thẻ theo thứ tự với Simulator. Loại thời gian đồng hồ thực khỏi so sánh tất định. Mở lượt phát lại cạnh phiên gốc; dữ liệu phiên gốc phải nguyên vẹn.
- Chạy cùng phiên qua hệ im lặng mà không sửa giao diện nhắn tin. Chạy bộ kiểm và băm EXP-017 trên mốc đăng ký, lưu hướng dẫn khởi chạy, phiên bản, giới hạn và kết quả kiểm tương đương. Bàn giao khi người dùng tự hoàn tất được đường thử trên.

### Phân tích cho D37

D2 và D7 đã cho hướng xử lý phía máy chủ trên nền tảng mô phỏng do nhóm kiểm soát. D11/D18 và D35/D36 đặt phạm vi và cách kiểm của các nguyên mẫu trước D37. Một công cụ có giao diện, lưu phiên và được bảo trì qua nhiều phiên bản là cam kết rộng hơn một thực nghiệm hẹp dùng một lần. [Phạm vi hiện hành](../state.md) · [D41](../decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu)

**Phạm vi đợt D37 đã duyệt tại `01df2ae`.** Đợt này được xây và duy trì trong kho dự án một nền tảng nhắn tin nghiên cứu cục bộ và Safeguard Inspector, dùng chung ngữ nghĩa với Simulator, tích hợp V1 nguyên trạng về phát hiện và kiểm theo D18. Lab dùng kiến trúc web cục bộ và SQLite. Đợt D37 chỉ dùng danh tính và dữ liệu hư cấu, với 0 USD phí dịch vụ. Quyết định về kiến trúc sản phẩm, triển khai thật và đánh giá chất lượng các thế hệ sau vẫn thuộc phạm vi riêng. Xem [hợp đồng Lab](lab-messaging-protocol.md) và [hướng dẫn sử dụng](lab-guide.md).


## Người dùng nghiệm thu Inspector như thế nào?

Mở hai vai và Inspector cạnh nhau. Gửi một câu hư cấu tự nghĩ. Ngay trên màn hình chính, người dùng phải chỉ ra được tin nào vừa đến, V1 thấy bản nào, quyết định cho từng người là gì và ai nhận thẻ. Chọn một lần sửa để thấy căn cứ cũ và mới theo đúng thứ tự; chọn lần thu hồi để thấy khi nào thẻ biến mất. Chỉ mở chi tiết kỹ thuật khi muốn kiểm một trường. Nếu hệ lỗi hoặc thiếu vết, giao diện ghi đúng tình trạng đó. Mỗi nhãn dễ đọc phải truy về trường dữ liệu tạo ra nó.

| Tình huống | Chuẩn đối chiếu | Dấu hiệu nghiệm thu |
|---|---|---|
| Cùng phiên hư cấu, cùng bản hệ và cấu hình | Simulator | Khớp thứ tự giao sau cổng quyền, quyết định, người nhận, phiên bản căn cứ, lệnh, kết quả và trạng thái thẻ đã áp dụng qua từng bước, kể cả khi hệ im lặng. |
| Tab đang mở, tải lại hoặc tạm đóng | Quan sát giao diện và xác nhận từ đúng tab | Khi tab đóng, máy chủ vẫn có thể áp dụng lệnh. Không ghi nhận tab đã cập nhật cho tới khi có xác nhận. Khi mở lại, hiển thị trạng thái hiện hành mà không nhân đôi tin hay thẻ. Xác nhận trình duyệt cũng không chứng minh người dùng đã đọc. |
| Người dùng đi từ tin đến căn cứ | Thao tác trên giao diện | Tìm được lý do đã ghi, phản chứng nếu có, và trạng thái thẻ qua giao diện trực quan. Có thể mở vết gốc để đối chiếu. |

Khi bàn giao, ghi lệnh và thư mục khởi chạy đã thử, địa chỉ mà máy chủ in ra, cách mở hai vai và Inspector, cách thử cảnh báo rồi sửa/thu hồi, vị trí lưu và cách mở hoặc phát lại phiên. Dùng bản đã chạy và kết quả kiểm độc lập D18 để công bố những phần đạt và giới hạn còn lại.
