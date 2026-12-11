# Đề xuất mở rộng Messaging Platform của Safeguard Lab

### Phân tích cho D38

**Đã duyệt cả ba đợt theo D38.** Mốc khảo sát là `e13ae76`, mã Lab được D18 nghiệm thu ở `7a6cb09`. Đề xuất mở rộng công cụ nghiên cứu cục bộ để người dùng kể một câu chuyện qua nhiều loại tin, rồi quan sát chính xác phần nào tới được Safeguard. Giữ Python, SQLite, hai vai hư cấu và giao diện hiện có ở đợt đầu. Không cần dịch vụ ngoài, phân tích tệp, OCR, ASR hay model mới.

## Khoảng cách so với Lab hiện tại

| Hoạt động | Có ở bản bàn giao | Phần nên bổ sung |
|---|---|---|
| Soạn, gửi, sửa, thu hồi văn bản | Hai vai, kiểm tác giả phía máy chủ, mỗi lần sửa có phiên bản. Ô soạn giới hạn 2.000 ký tự. | Tin có nhiều phần theo thứ tự, ví dụ lời nhắn và hai ảnh. Giữ cách gửi văn bản bằng Enter. |
| Ảnh, video, âm thanh, PDF, tài liệu và tệp khác | Cửa sổ chat chỉ gửi chuỗi văn bản. | Nút đính kèm, kéo thả hoặc dán ảnh, xem trước, thêm chú thích, bỏ tệp trước khi gửi. Ảnh hiện trong dòng chat, âm thanh/video có điều khiển phát; PDF, tài liệu và định dạng lạ luôn có thẻ tên, loại, dung lượng và tải bản gốc theo quyền. |
| Tin thoại | Chưa có thu âm hay phát tin thoại. | Thu, dừng, nghe lại, gửi hoặc hủy. Nếu không cấp quyền micro vẫn gửi được tệp âm thanh hư cấu có sẵn. |
| Liên kết | URL đi như chữ thường; V1 có logic cho một số liên kết trong văn bản. | Hiển thị địa chỉ và tên miền, giữ nguyên chữ người gửi. Dùng đích hư cấu nội bộ khi cần thử mở; không tự tải trang, ảnh hay bản xem trước bên ngoài. |
| Trả lời, chuyển tiếp | Chưa có quan hệ tin nguồn; mỗi phiên chỉ có một hội thoại hai người. | Trả lời đúng tin/bản, bấm để về nguồn nếu còn quyền. Chuyển tiếp tạo tin mới, có nhãn và chọn đích. Bổ sung danh sách hội thoại hư cấu để thử việc gửi sang nơi khác. |
| Đã gửi, đã nhận, đã đọc | Có xác nhận tab vẽ **thẻ cảnh báo**. Chưa có biên nhận của từng tin chat. | Gắn biên nhận với tin, người nhận và thời điểm. Hiển thị cạnh bong bóng tin. |
| Quyền, lịch sử, phát lại | Bật/tắt đọc theo tin; có bản giao đã che, nhật ký thao tác SQLite, vết xử lý và so Lab với Simulator. | Quyền theo phần nội dung, quyền lấy tệp và phiên bản; giữ lịch sử quyền, quan hệ, biên nhận và dữ liệu nhị phân để phát lại độc lập. |
| Thành viên và ngữ cảnh | Simulator cũ biểu diễn được vào/rời; giao diện hai người chưa cho thao tác đó. | Sau chuyển tiếp, cân nhắc nhóm nhỏ và thay đổi thành viên để thử ai được thấy lịch sử. Phản ứng biểu tượng là ứng viên sau đó. Chỉ báo đang gõ, trạng thái online và trang trí ít giúp kiểm nguồn thông tin hơn. |

Căn cứ khảo sát là [giao diện chat](../../simulator/lab/static/chat.js), [vòng đời phiên và lược đồ SQLite](../../simulator/lab/session.py), [bộ kiểm luồng sự kiện](../../simulator/feed.py), [hướng dẫn Lab](lab-guide.md) và [bằng chứng D18](../../evaluation/interactive/d18-7a6cb09/README.md). Đây là đối chiếu mã và kết quả nghiệm thu hiện có; các chức năng đề xuất chưa được thử trên người dùng.

## Lựa chọn kiến trúc

| Phương án | Lợi ích | Chi phí hoặc rủi ro |
|---|---|---|
| Nhét tên tệp, trích dẫn và trạng thái vào chuỗi văn bản hiện tại | Ít thay đổi nhất, sớm có bản trình diễn | V1 có thể cảnh báo vì chữ do nền tảng sinh ra; không phân biệt được quyền đọc chú thích và quyền mở ảnh, không tái lập được tệp từ tên. |
| Mở rộng Lab bằng giao thức nền tảng có phiên bản, kèm phép chiếu sang V1 **(đề xuất)** | Giữ giao diện và bộ đối chứng đã nghiệm thu; cùng một hội thoại có thể được phát lại đầy đủ hoặc dùng để xem đầu vào của V1 | Phải duy trì hai đường phát lại và kiểm rõ chỗ bị lược bỏ. |
| Thay Lab bằng một máy chủ nhắn tin có sẵn | Có sớm nhiều thao tác người dùng | Phải ánh xạ quyền, lịch sử, biên nhận và thời gian của máy chủ đó sang Simulator. Chưa có bằng chứng giảm chi phí tổng hoặc giữ được tính tất định. |

**Giao thức.** Đặt định dạng sự kiện nền tảng mới bên cạnh `safeguard-stream/1`. Bộ kiểm cũ có danh sách trường đóng và yêu cầu chuỗi nội dung không rỗng. Một sự kiện mới cần mã duy nhất, hội thoại, tác nhân, thứ tự máy chủ, nhịp phát/giao, tin và phiên bản liên quan. Bản tin mang các phần có mã và kiểu riêng: chữ do người gửi viết, liên kết, ảnh, âm thanh, video hoặc tệp; tin thoại là âm thanh có nguồn ghi âm. Dùng mã tài sản để tham chiếu tệp. Quan hệ trả lời/chuyển tiếp, đổi quyền, sửa, thu hồi và biên nhận là dữ kiện có cấu trúc. Lệnh gửi lại cùng mã yêu cầu chỉ tạo một thay đổi. Giữ các nhịp trống khi xuất để lịch hẹn V1 vẫn chạy đúng.

**Quyền và tham chiếu.** Đề xuất dùng cấu hình dễ hiểu “cho đọc cả tin” làm mặc định cho người soạn, có tùy chọn theo phần trước/sau gửi. Kiểm quyền tại máy chủ riêng cho người tham gia và cho Safeguard, cả với mô tả tệp, tên, URL và dữ liệu gốc. Mã tệp không tự cấp quyền tải. Trả lời lưu tin nguồn và phiên bản đã trả lời; chỉ hiện trích dẫn khi còn quyền, ghi rõ nguồn đã sửa hoặc thu hồi. Đề xuất coi chuyển tiếp là bản sao của các phần người gửi được phép chia sẻ, có quyền riêng ở đích; không truyền quyền mở hội thoại gốc. Thu hồi nguồn làm mất đường về nguồn; bản sao đã chuyển tiếp vẫn tồn tại trừ khi thu hồi riêng. Đây là lựa chọn cho Lab cần duyệt, ảnh hưởng trực tiếp đến kịch bản nghiên cứu. Nhật ký ghi được cái đã giao trước khi thu quyền, và chặn truy cập mới sau thời điểm đó.

**Lưu trữ.** Đợt đầu đề xuất lưu cả byte tệp trong SQLite, một bản cho mỗi nội dung trùng băm, có kích thước và kiểu đã kiểm tra. Tạo tài sản, bản tin, liên kết và thao tác trong một giao dịch; một bản sao nhất quán của cơ sở dữ liệu đủ để mở lại. Hạn mức kích thước theo tệp và phiên phải hiển thị trước khi gửi; chọn con số sau khi thử ảnh, PDF và clip hư cấu trên máy đích. Nếu video làm sao lưu/phát lại quá chậm, đánh giá kho tệp ngoài SQLite với bản kê băm trước khi đổi. Định dạng không phát được vẫn có thẻ tệp. Dữ liệu thiếu/hỏng phải báo cụ thể. Định dạng mới có phiên bản riêng; mở phiên cũ bằng bộ đọc cũ, không ghi đè dữ liệu gốc để chuyển đổi.

**Simulator và V1.** Tách bộ áp dụng sự kiện nền tảng mới để Lab trực tiếp và Simulator chạy cùng quy tắc quyền, phiên bản và biên nhận. Simulator phải có bộ tình huống viết tay với kết quả mong đợi độc lập để tránh hai bên cùng mắc một lỗi. Đường cũ chạy nguyên mã, cấu hình, fixture và băm của EXP-017. Với phiên mới, bộ chuyển đổi chỉ giao văn bản/chú thích do người dùng viết và được cấp quyền, theo ngữ nghĩa cũ. URL đã gõ giữ nguyên. Tin chỉ có PDF không tạo tin văn bản giả cho V1. Nếu bản sửa bỏ hoặc che phần chữ từng giao, phải làm mất hiệu lực bản chữ cũ theo ngữ nghĩa sửa/thu hồi/quyền cũ; nếu cấp lại, giao đúng bản hiện hành. Ghi ánh xạ từng phiên bản và lý do bỏ qua; với nhiều đoạn chữ cần chốt quy tắc nối và thứ tự trong đặc tả trước khi viết mã. Các biên nhận, quan hệ và mô tả do nền tảng sinh ra không tự trở thành lời người gửi. So kết quả V1 với Simulator cũ trên **cùng luồng đã chiếu**; ghi riêng sự kiện phong phú mà V1 không nhận.

## Inspector cần cho người dùng thấy gì?

Ví dụ hư cấu: Mây gửi Bút một PDF kèm lời “Đây là hóa đơn”. Đọc theo từng phần và từng phiên bản, tại thời điểm lượt xử lý:

| Câu hỏi trên Inspector | Căn cứ hiển thị | Kết quả ví dụ |
|---|---|---|
| Nền tảng có gì? | Bản tin, tệp thực có, lịch sử và phiên bản | Một PDF và một chú thích. |
| Safeguard được phép tiếp cận gì? | Quyết định của cổng quyền cho vai Safeguard tại nhịp đó | Cả hai được cấp quyền. Thu quyền tệp ở nhịp sau vẫn giữ được lịch sử ở nhịp trước. |
| Hệ đang chạy thực nhận gì? | Bản giao thực tế và xác nhận nhận tại đầu vào; phân biệt mô tả tệp với byte thực đã đọc | V1 chỉ nhận chú thích. PDF ghi “được phép, chưa giao cho V1”. |
| Hệ có thể xử lý gì và đã xử lý gì? | Khả năng khai báo của phiên bản và vết thực thi gắn với phần/bản | V1 hỗ trợ chữ; chỉ ghi “đã xử lý chú thích” khi có vết tương ứng. PDF ghi “V1 chưa hỗ trợ”. Thiếu bằng chứng thì ghi “chưa xác định”; quyết định im lặng vẫn là một kết quả. |

Người dùng xem bản tóm tắt trước, mở chi tiết để thấy dữ liệu và mốc gốc. Việc render ảnh ở cửa sổ chat không được ghi là Safeguard đã mở ảnh. Tương tự, “đã gửi” là máy chủ đã lưu, “đã nhận” cần xác nhận từ ứng dụng người nhận; đề xuất “đã đọc” là biên nhận khi bong bóng xuất hiện trong vùng nhìn của tab đang hoạt động, có chú giải rằng đây là tín hiệu giao diện. Mở lại tab, hai tab cùng vai và tab nền cần cho kết quả nhất quán.

## Thứ tự triển khai và cửa nghiệm thu

| Đợt | Người dùng làm được gì và vì sao ưu tiên | Điều kiện để coi là đạt |
|---|---|---|
| 1. Một hội thoại giàu nội dung chạy trọn vòng | Gửi ảnh hóa đơn và PDF hư cấu kèm chữ, xem ở vai kia, sửa chú thích, đổi quyền từng phần, thu hồi, mở lại và phát lại. Đây là lát cắt nhỏ nhất buộc cả chat, quyền, tệp, V1 và Inspector làm đúng ngay từ đầu. | Từ bản clone sạch, hai cửa sổ và Inspector thể hiện đúng ví dụ bốn lớp trên; kiểm cả PDF không chú thích, chữ được phép/tệp bị che và ngược lại. Thu quyền chặn tải lại, lỗi gửi không để tin nửa vời. Băm byte trước/sau mở lại và dữ liệu phát lại khớp. |
| 2. Trải nghiệm thường ngày trong một hội thoại | Gửi nhiều tệp, clip, âm thanh, ghi âm, liên kết, trả lời và xem biên nhận; giữ thao tác xem/nghe trong dòng chat. | Hai vai gửi/nhận từng loại; hủy ghi âm, từ chối micro, tệp không hỗ trợ hoặc quá lớn đều có kết quả rõ. Thử trả lời rồi sửa/thu hồi nguồn, tab đóng khi gửi, mở lại mới nhận và cuộn tới tin mới báo đọc. Không có yêu cầu mạng ngoài. |
| 3. Chuyển ngữ cảnh và bàn giao | Chọn giữa các hội thoại, chuyển tiếp sang đích, đối chiếu quyền và nguồn. Đây là lúc thêm ngữ cảnh thứ hai có ích hơn việc sớm làm danh bạ hoặc hệ thống bạn bè. | Ba danh tính hư cấu, hai hội thoại có thành viên khác nhau. Người ở đích chỉ mở được bản sao được chia sẻ. Thử nguồn bị sửa/thu hồi, gửi trùng, dừng/mở lại, xuất rồi phát lại ở thư mục mới. Đóng gói hướng dẫn trải nghiệm, dữ liệu mẫu và bằng chứng D18. |

**Mốc bảo toàn và kiểm độc lập.** Trước và sau mỗi đợt chạy đủ 114 kiểm cũ với Node, kiểm 22 băm EXP-017 và đối chiếu các phiên văn bản chuẩn về đầu vào, quyết định, lệnh và vòng đời thẻ. Không dùng tập niêm phong để chỉnh hành vi. Bổ sung bộ dữ liệu hư cấu riêng cho nền tảng mới và kết quả kỳ vọng theo từng vai. So Lab và Simulator về thứ tự, quyền, nội dung, quan hệ, biên nhận đã ghi và băm tệp; ghi riêng thời gian trình duyệt, không đòi tạo lại thời gian thực khi phát lại. Gói xuất phục vụ nghiên cứu phải ghi rõ phạm vi dữ liệu toàn nền tảng và tách khỏi bản giao hạn quyền. Đo kích thước cơ sở dữ liệu, thời gian gửi/mở lại/phát lại trên cùng bộ mẫu trước khi tối ưu. Reviewer độc lập chạy bản clone sạch, thao tác Chromium và kiểm một trường hợp mất quyền giữa phiên. Chỉ bàn giao khi có commit xác định, hướng dẫn, fixture, kết quả và giới hạn trong kho.

**Kiến nghị ban đầu tại `7ec5503`.** Ưu tiên đợt 1 với giao thức nền tảng riêng, tệp trong SQLite và phép chiếu V1. Hai điểm hành vi cần thống nhất trước các đợt sau là nghĩa của “đã đọc” và vòng đời bản chuyển tiếp. Nhóm nhỏ chỉ nên đưa lên trước nếu câu hỏi nghiên cứu đầu tiên cần thay đổi thành viên. Tất cả các đợt dùng loopback và dữ liệu hư cấu, chi phí dịch vụ bằng không.
