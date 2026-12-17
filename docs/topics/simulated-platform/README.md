# Môi trường nhắn tin mô phỏng cần tái hiện và kiểm soát những gì để nghiên cứu, đánh giá và trình diễn Safeguard?

Tóm tắt: **Quyết định (D7).** Môi trường nhắn tin mô phỏng là đối tượng tích hợp để nghiên cứu, đánh giá và trình diễn. **Suy luận, tin cậy cao về nguyên tắc.** Độ trung thực cần xét theo kết luận muốn kiểm. Phát lại có chú giải giúp kiểm logic trong ca đã định. Chuyển giao sang nền tảng thật cần dữ liệu hoặc hành vi tham chiếu độc lập. **Đề xuất, tin cậy trung bình.** Dùng ranh giới theo nghĩa sự kiện, quyền và hiệu ứng cảnh báo để thay nguồn tích hợp. Giữ điều khiển mô phỏng và nhãn ở phía bộ thử. Q-016 và Q-017 đã trả lời một phần.
Bí danh: simulated messaging platform, simulator, testbed, demo, sim-to-real, fidelity, deterministic replay, contract testing, ports and adapters, anti-corruption layer, CloudEvents, mô phỏng, nền tảng mô phỏng, môi trường thử nghiệm, độ trung thực, phát lại xác định, kiểm hợp đồng, ranh giới tích hợp, trình diễn, mo phong, nen tang mo phong, moi truong thu nghiem, do trung thuc, phat lai xac dinh, kiem hop dong, ranh gioi tich hop, trinh dien
Rà soát lần cuối: 2026-12-05

## Vì sao quan trọng với Safeguard

- Giúp nghiên cứu không phụ thuộc vào việc nền tảng thực tế có cấp quyền hay không (D7).
- Cho phép chủ động kiểm soát thông tin đầu vào, sự kiện, quyền truy cập, điều kiện vận hành và các tình huống cần nghiên cứu.
- Là nền cho [đo lường](../evaluation/README.md): luồng sự kiện có thể phát lại, đúng như giao thức đo đang đề xuất.

## Ranh giới với Safeguard

Theo [Vision](../../vision.md), nền tảng mô phỏng cung cấp nguồn, sự kiện và quyền cho lõi, nhận lại nhận định có căn cứ và chịu trách nhiệm về chính sách cùng hành động can thiệp. Các đề xuất về đường trả cảnh báo dưới đây mô tả luồng tích hợp để quan sát tác động tới người dùng.

- **Quyết định (D7).** Môi trường mô phỏng không thuộc năng lực cốt lõi của Safeguard.
- **Đề xuất.** Lõi Safeguard xử lý dữ liệu và khả năng thực tế được mô tả qua ranh giới tích hợp. Cách xác thực, giao dữ liệu và ánh xạ khác nhau có thể nằm ở adapter. Bộ điều khiển mô phỏng cung cấp kịch bản và đáp án cho bộ thử. Thiết kế này cần được kiểm bằng việc thay nguồn mà giữ nghĩa tương tác. [Ports và adapters](../../sources/ports-and-integration-adapters.md), [kiểm khả năng thay môi trường](fidelity-and-boundary.md#kiểm-khả-năng-thay-môi-trường).

## Những gì môi trường có thể cần tái hiện (Suy luận, rút từ các chủ đề khác)

- **Biến đổi của thông tin:** tin mới, tin bị sửa, xóa, thay thế, chuyển tiếp, thông tin mất hiệu lực. Xem [Vision, câu hỏi mở về biểu diễn](../../vision.md#các-câu-hỏi-mở-về-biểu-diễn).
- **Phạm vi quan sát và quyền truy cập, như các điều kiện có thể cấu hình:** từ phạm vi rộng theo giả định thử tới các quyền giới hạn theo từng cấu hình. Quyền thực tế tại nhà vận hành còn phụ thuộc thỏa thuận và loại hội thoại. Ví dụ: thiếu sự kiện xóa, cửa sổ gửi 24 giờ. Xem [tích hợp](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp).
- **Điều kiện vận hành:** sự kiện đến muộn, trùng, sai thứ tự, thiếu; đường dẫn tệp hết hạn; tải cao. Xem [tích hợp](../integration-privacy/README.md#hệ-quả-cho-các-chủ-đề-khác).
- **Hai trục thời gian:** lúc sự kiện xảy ra, và lúc Safeguard được phép thấy. Xem [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Đường trả cảnh báo của nền tảng:** giao, cập nhật, gỡ cảnh báo, và quan sát được việc người xem đã thấy hay chưa. Xem [vòng đời cảnh báo](../warning-lifecycle/README.md).
- **Kịch bản và nhãn:** hai lớp nhãn (hồi cứu, và theo thời điểm) cùng các ca có phản chứng. Xem [đo lường](../evaluation/temporal-evaluation.md).
- **Trình diễn:** cho người xem thấy cảnh báo, căn cứ của nó, và việc cập nhật hoặc thu hồi.

## Yêu cầu thực nghiệm đã rút ra (2026-12-05)

Bản gom thành mô tả nghiên cứu, kèm đề xuất lát code đầu tiên: [experiment-base.md](experiment-base.md).

Nhiều chủ đề cần cùng một thứ: **luồng sự kiện có kiểm soát, phát lại được, có chú giải theo từng tiền tố (prefix) của hội thoại** (**Suy luận, tin cậy cao**). Đây là lý do môi trường mô phỏng và giao thức đo nên được thiết kế cùng nhau. Các yêu cầu đã nêu:

- **Ba loại mốc thời gian để đo** gồm lúc thông tin có hiệu lực, lúc Safeguard có thể biết, và lúc nó sinh ứng viên quan hệ nếu có. Hai mốc đầu liên quan nguồn và giao nhận, mốc sinh ứng viên thuộc dấu vết Safeguard. [Mạng thông tin](../information-network/README.md#hệ-quả-cho-các-chủ-đề-khác), [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Các loại kịch bản cần có** ([suy luận](../reasoning/README.md#hệ-quả-cho-các-chủ-đề-khác)):
  - Thiếu dữ liệu.
  - Căn cứ được bổ sung, hoặc bị thu hồi.
  - Đính chính đến muộn.
  - Ca lạ nhưng lành tính.
  - Cùng một luồng nhưng với các lịch sử cảnh báo cũ khác nhau. Đây là phép thử HYP-005.
- **Kịch bản theo họ lừa đảo (family):** giữ lại cả họ để thử khả năng tổng quát; có ca bình thường khác miền. Có thể thay đổi thời điểm xuất hiện bằng chứng quyết định ([Q-006](../reasoning/README.md)).
- **Chú giải theo tiền tố:** quan hệ nào có căn cứ, và cảnh báo nào hợp lý, tại từng thời điểm ([đo lường](../evaluation/temporal-evaluation.md)).
- **Đo tách bạch:**
  - Độ phủ sinh ứng viên.
  - Chất lượng kiểm chứng.
  - Chi phí cập nhật.
  - Kết quả cảnh báo.
  - Các loại lỗi: không có căn cứ khả dụng, bỏ sót căn cứ có sẵn, suy ra sai.

### Bổ sung sau kiểm chéo (2026-12-05)

- **Mức nhìn thấy nội dung**, là một điều kiện có thể cấu hình: bản rõ; chỉ metadata; chỉ phần được báo cáo hoặc chuyển tiếp. Lý do: với chat mã hóa đầu cuối, kể cả nhà vận hành cũng không thấy nội dung ([tích hợp](../integration-privacy/README.md#hệ-quả-của-mã-hóa-đầu-cuối-đối-với-d7-2026-12-05)). Đây cũng là một chiều cần xét trong Q-016.
- **Vòng hở và vòng kín.** Phát lại một luồng cố định là thử **vòng hở**: cảnh báo không làm thay đổi hội thoại. Thực tế, khi cảnh báo hiện ra, người dùng và kẻ gian sẽ phản ứng, nên chính cảnh báo tác động tới diễn biến và tới xác suất "lừa đảo xảy ra về sau". Kết quả vòng hở chỉ có giá trị trong phạm vi đó. Cần thêm một nhánh thử **vòng kín**, nơi kịch bản phản ứng với cảnh báo, và có nhãn riêng (**Đề xuất**).
- **Dữ liệu hư cấu và pháp lý.** Thử mất quyền, xóa, phát lại, hạn lưu và quyền gửi dữ liệu ra ngoài trên dữ liệu hư cấu ([Q-011](../integration-privacy/processing-conversation-data.md#nghiên-cứu-và-đánh-giá-ở-môi-trường-d7)).

## Hiểu biết hiện tại

### Độ trung thực cần thiết cho từng phép đo

- **Dữ kiện.** Nghiên cứu xác nhận mô hình của Sargent gắn độ chính xác với mục đích sử dụng và các biến đầu ra. Robotics kiểm biến thiên của ảnh mô phỏng bằng thử trên phần cứng, còn Sim2Rec đối chiếu với vận hành thật và chỉ ra các mô phỏng có thể cùng sai khi ngoại suy sang hành động chưa có trong dữ liệu. **Suy luận.** Safeguard cần làm rõ kết luận nào thay đổi khi quyền, thời điểm có căn cứ, mẫu hội thoại hoặc phản hồi giao cảnh báo thay đổi. Một giao diện giống thật ít giá trị cho phép đo logic nếu luồng sự kiện khác thực tế. [Độ trung thực và chuyển giao](../../sources/simulation-validity-and-transfer.md).
- **Đề xuất.** Bắt đầu từ phát lại có chủ đích để kiểm đúng mốc và chống dựa vào thông tin tương lai. Dùng kiểm thử mô phỏng xác định như FoundationDB làm căn cứ cho việc giữ lại điều kiện có thể tái hiện và gây lỗi có kiểm soát. Với tải thật, đo riêng độ trễ và tài nguyên. Với chất lượng phát hiện hoặc ảnh hưởng tới người dùng thật, đối chiếu trên ca hoặc thông số tham chiếu độc lập, trong phạm vi được phép. [FoundationDB](../../sources/foundationdb-deterministic-simulation.md), [bảng theo loại kết luận](fidelity-and-boundary.md#độ-trung-thực-theo-loại-kết-luận).
- **Dữ kiện.** Matrix Complement kiểm hành vi giao thức nhắn tin hộp đen. SimulatorArena so độ giống hội thoại và mức khớp xếp hạng trợ lý với người chấm thật. ScamPilot mô phỏng hội thoại giữa hai tác nhân cho một nghiên cứu giáo dục, còn SCRIPTMIND dùng mô phỏng để xét mức nghi ngờ trước cảnh báo. **Suy luận.** Trình diễn, tương thích giao thức, phát hiện trên tiền tố và ảnh hưởng lên hành vi cần đối chứng riêng. Có thể dùng ca viết trước làm đối chứng và ca tương tác để thử độ nhạy với phản ứng, với tập cố định dùng để so các phương án. [Testbed nhắn tin và hội thoại](../../sources/messaging-and-dialogue-testbeds.md).

### Ranh giới giao tiếp có thể thay thế

- **Đề xuất.** Trao đổi ở mức thông tin được phép quan sát, yêu cầu đọc thêm nếu được phép, ý định tạo/sửa/gỡ cảnh báo và kết quả đích có thể xác nhận. Tách quyền xem hay tác động khỏi đặc điểm vận chuyển. Safeguard cần phân biệt sự kiện chưa nhận, sự kiện nguồn công bố xóa, tín hiệu chưa được cấp và thay đổi quyền đã được thông báo. Phiên bản sự kiện nghiệp vụ, phạm vi định danh và nghĩa các mốc thời gian cần nhất quán khi qua bộ chuyển. [Ports và lớp chuyển đổi](../../sources/ports-and-integration-adapters.md), [CloudEvents và kiểm hợp đồng](../../sources/cloudevents-and-contract-testing.md).
- **Dữ kiện và suy luận.** Telegram công bố xóa tin trong kết nối Business và thiếu sự kiện xóa tin thường tương ứng trong danh mục Bot API. WhatsApp Cloud API có mã media và thử giao lại webhook. Zalo OA có cửa sổ gửi Tin Tư vấn, còn Messenger Page có sự kiện sửa tin. Những chênh lệch đó có thể thử bằng cách đổi khả năng và điều kiện giao. Hợp đồng cần giữ được sự khác nhau giữa “đã tiếp nhận”, “đã thực hiện” và “đã quan sát việc hiển thị hoặc gỡ”, theo tín hiệu từng đích cung cấp. Khả năng nội bộ do nhà vận hành chia sẻ theo D7 vẫn chưa biết. [So sánh các mô hình tích hợp](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp).
- **Suy luận.** CloudEvents minh họa cách dùng định danh nguồn và sự kiện để nhận diện giao trùng và cách tách phiên bản vỏ khỏi lược đồ nội dung. Pact kiểm kỳ vọng giữa bên sử dụng và bên cung cấp. Cần thêm phép thử chuỗi sự kiện để xác nhận hành vi khi hết quyền, sửa đến trễ hoặc cảnh báo có hiệu lực ngoài hệ thống. Chạy cùng ca qua hai nguồn có nghĩa tương đương là một cách kiểm độc lập với mô phỏng. [CloudEvents và Pact](../../sources/cloudevents-and-contract-testing.md), [phép kiểm ranh giới](fidelity-and-boundary.md#kiểm-khả-năng-thay-môi-trường).
- **Dữ kiện trong mã tham khảo ở `02e2c2f`.** `partner_demo.py` có demo cục bộ đi qua adapter demo. `service/http.py` phân tách nhận sự kiện, đọc cảnh báo và xác nhận vị trí đọc. `service/__main__.py` dùng `FixtureDecisions`. **Suy luận.** Hai luồng cung cấp ví dụ về giao diện và khác biệt giữa đã nhận dữ liệu với đã kết thúc một bước xử lý. Xác nhận vị trí đọc feed chưa chứng minh người dùng thấy cảnh báo. Chưa kiểm hai luồng thay thế được cho nhau hay phù hợp với D7. [Ghi chú mã hiện có](../../sources/g3m-codebase-2026-12-03.md).

## Câu hỏi và giả thuyết

### Q-016 — Môi trường mô phỏng cần độ trung thực tới đâu để kết quả nghiên cứu có giá trị với nền tảng thật?

Trạng thái: mở, **đã trả lời một phần**. **Tin cậy cao** về nguyên tắc cần xác nhận theo mục đích và đầu ra. **Tin cậy trung bình** về các chiều độ trung thực đã xác định cho Safeguard. Chưa có đối chiếu với hệ đích được cấp quyền.

2026-12-05: phác thảo → mở (đối chiếu [các chiều và điều kiện chuyển giao](fidelity-and-boundary.md#độ-trung-thực-theo-loại-kết-luận)).

### Q-017 — Ranh giới giao tiếp giữa Safeguard và môi trường mô phỏng nên là gì, để Safeguard không phụ thuộc vào mô phỏng?

Trạng thái: mở, **đã trả lời một phần**. **Tin cậy cao** rằng mô phỏng thuộc phía tích hợp theo D7. **Tin cậy trung bình** về đề xuất đổi nguồn qua adapter và giữ tách bộ chấm. Chưa kiểm các năng lực bắt buộc, khả năng thay thế hoặc mức tổn thất ngữ nghĩa khi chuyển đổi.

2026-12-05: phác thảo → mở (so [cách phân định trách nhiệm](fidelity-and-boundary.md#cách-phân-định-trách-nhiệm-ở-ranh-giới) với các giới hạn quan sát trong Q-010).

### Q-019 — Khi có nguồn tham chiếu đích, sai lệch nào đủ lớn để đảo kết luận của phép thử?

Trạng thái: phác thảo. Phụ thuộc Q-016 và [đo lường](../evaluation/README.md). Xét riêng sai lệch về tỷ lệ nền, độ phủ sửa/xóa, mốc đủ căn cứ và khả năng hiển thị hay gỡ.

### HYP-007 — Cùng nghĩa tương tác và điều kiện nhận biết cho kết quả đánh giá tương đương khi thay môi trường

Trạng thái: phác thảo. **Giả thuyết.** Hai nguồn thử độc lập cho cùng dữ kiện được phép, mốc khả dụng, khả năng giao nhận và phản hồi ngoài đã kiểm soát sẽ cho cùng đường căn cứ và ý định cảnh báo trong cấu hình có thể lặp lại, sau khi đối chiếu định danh. Thay riêng khả năng hoặc quyền tạo khác biệt đúng tại bước bị tác động. Liên quan [phép kiểm ranh giới](fidelity-and-boundary.md#kiểm-khả-năng-thay-môi-trường).

## Hệ quả cho các chủ đề khác

- **Đo lường.** Chấm theo điều Safeguard có thể biết, báo cả khoảng khác biệt giữa trạng thái gốc và trạng thái quan sát. Ghi riêng phát lại logic và kết quả đo trên môi trường có đồng hồ thật. [Giao thức đo](../evaluation/temporal-evaluation.md).
- **Mạng thông tin và suy luận.** Giữ nghĩa các mốc hiệu lực và đã biết qua adapter. Nhãn hồi cứu giữ phía chấm, và bộ sinh kịch bản hoặc kết luận cũ chưa đủ để trở thành căn cứ. [Mạng thông tin](../information-network/README.md), [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Tích hợp và vòng đời cảnh báo.** Xác minh riêng quyền tác động và tín hiệu quan sát được việc giao, hiển thị hoặc gỡ. Báo phần đường giao nhận đã kiểm, nhất là khi chỉ quan sát được đến xác nhận tiếp nhận. [Tích hợp](../integration-privacy/README.md), [vòng đời cảnh báo](../warning-lifecycle/README.md).

## Điều còn thiếu

- **Chưa biết.** Điều kiện và số liệu nào của nền tảng đích sẽ được dùng để xác nhận chuyển giao, đặc biệt là phân phối hội thoại, độ phủ sự kiện và ranh giới quan sát việc hiển thị.
- **Chưa kiểm.** Chưa chạy mô phỏng, so hai nguồn tích hợp, thử tải, đo phản ứng người dùng hoặc thử API thật. Chưa chọn công nghệ, định dạng sự kiện hay giao thức.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo theo D7.
- 2026-12-05: tổng hợp yêu cầu thực nghiệm từ suy luận, mạng thông tin, ranh giới dữ kiện và đo lường.
- 2026-12-05: trả lời một phần Q-016 và Q-017. Phân biệt độ trung thực theo kết luận, đối chiếu ranh giới theo nghĩa tương tác và bổ sung Q-019, HYP-007.
- 2026-12-05: thêm mức nhìn thấy nội dung, phạm vi vòng hở và vòng kín, và các ca pháp lý trên dữ liệu hư cấu (từ kiểm chéo của Reviewer và Q-011).
- 2026-12-05: thêm mô tả nền thực nghiệm chung và đề xuất lát code đầu tiên (chờ duyệt).
