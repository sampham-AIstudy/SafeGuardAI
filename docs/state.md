# Safeguard · 22/12/2026

Theo [Vision](vision.md), mục tiêu là để Safeguard tự nhận biết, liên kết và khai thác thông tin đa phương thức được phép dùng, suy luận về dấu hiệu lừa đảo rồi xét lại nhận định khi nguồn thay đổi. Nền tảng quyết định chính sách và can thiệp.

## Evaluation · Đang thảo luận, chưa giao việc xây (#9580, #9597)

Chủ dự án tạm khép Lab để chuyển sang Evaluation, phát sinh thì làm tiếp. Cảnh báo được tính là kịp khi đến trước lúc người dùng bị thiệt hại về tài sản, như mất tiền hoặc bị chiếm máy. Chủ dự án còn băn khoăn hội đồng có chấp nhận bộ đo tự xây hay không, nên chưa duyệt bộ hội thoại dựng.

Khảo sát của Researcher và Engineer, có Reviewer phản biện, thống nhất bảy bộ hiện có chỉ đo từng kỹ năng. Còn thiếu chấm sau từng tin, cặp lừa đảo và lành cùng bối cảnh, xét lại sau sửa hoặc thu hồi, chấm căn cứ và đầu vào chung với Lab. ICFD-31k không làm bộ đo chính theo [bản kiểm cũ](../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md). Reviewer tái hiện lỗi hệ chết giữa lúc phát hội thoại làm lượt chạy không chấm được, chưa sửa.

## [Lab theo phiên](project/lab-phien-core.md) (#8902, #9019) · Tạm khép, đã nghiệm thu giao diện mới

Chủ dự án duyệt cải tạo Lab. Mỗi phiên vào thẳng Chat, đổi vai trong phiên và có một Inspector. Khi tạo phiên, Lab tự chọn Core mới nhất. Chọn bản nào thì bản đó dựng lại toàn bộ lịch sử được phép, lưu riêng theo phiên và phiên bản. Ngoài chế độ kiểm kỹ thuật, khi chưa có Core thì Lab chỉ hiện Chat. Hai bộ xử lý thử A và B chỉ kiểm luồng dữ liệu. Đường chạy Core cũ trong Lab và phát lại đã bị chặn.

Engineer làm phần máy chủ ở `fbe6e9b`, `b64d01b` và `ee5ce49`. Bản cuối gắn phiên bản quyền vào phản hồi và thêm mã lý do thiếu nguồn. Designer làm giao diện ở `779e023`, `c3612d4`, `da47ee9`, `4e6071c`, `a4e7014` và `c14d9d9`. Reviewer từ chối bốn lần rồi [nghiệm thu `c14d9d9`](../.local/reviewer-9179/README.md) theo tiêu chí #9131. Nguồn chỉ hiện khi có xác nhận quyền gửi sau lúc nhận dữ liệu và còn hạn 500 ms. Khi biết quyền đổi hoặc nhận 403, trang che nguồn trong tối đa 2,9 ms. Từ lúc rút quyền đến khi nguồn biến mất tối đa 439,67 ms, ở 375 và 1440 px, cả hai chế độ. Hồi quy đạt 82/82 lượt trình duyệt, 113/113 bài Python và 3 bộ JS.

Chủ dự án đã thử Lab ở cổng 8780 sau khi khởi động lại bằng `c14d9d9` và thấy đa phần đầy đủ. Ở #9200, chủ dự án chốt bốn điểm. Khi dựng lại lịch sử, quyền của mỗi tin tính theo lúc tin đến. Kết quả dựng lại của từng bản Core được gửi về nền tảng để xem mỗi bản xử lý thế nào. Ngoài chế độ kiểm kỹ thuật, khi chưa có Core thì Lab không hiện gì. Bỏ các đường xem Inspector cũ V2–V4. Ở #9205, chủ dự án xác nhận nền tảng ghi riêng quyết định theo từng bản và hiện trong Inspector, không đẩy cảnh báo mới vào Chat cho tin cũ. Engineer làm phía máy chủ ở `6a82e53`: quyết định nền tảng theo bản và mốc, trường `nhan_dinh` và `an_sau_xu_ly` cho dải mốc, phiên thường chưa có Core trả rỗng, đường xem V2–V4 trả 404, dọn khóa dẫn xuất và dòng đọc tệp sau rút. Đạt 119/119 bài Python Lab và 3 bộ JS. Engineer thêm số phần thiếu của từng mốc ở `7eabe6c`. Reviewer nghiệm thu máy chủ theo phương án A.

Ở #9409, chủ dự án muốn Lab bỏ việc cho phép hoặc cấm Safeguard đọc từng phần, để Safeguard đọc được toàn bộ hội thoại, thay phương án A và B về tệp bị rút quyền. Khi quay lại một bản từng chạy, bản đó giữ kết quả của chính nó và chỉ xử lý phần còn thiếu, thay cách hiểu ở #9386 trong `34a067f`. Bản chọn lần đầu vẫn tự phân tích từ đầu và không dùng kết quả của bản khác. Engineer làm máy chủ ở `9cf4419`. Designer bỏ phần quyền trên giao diện và sửa lỗi hiển thị ở `5fbadf3`, `0842cdc` và `11c2640`.

Reviewer chưa nhận `0842cdc` vì ba lỗi giao diện, rồi nghiệm thu `11c2640` ([công cụ đo](../.local/reviewer-9435/)). Trong phiên mới, cả 66 phần gồm chữ, ảnh, tệp, ghi âm và video đều tới đủ hai bộ thử. Đổi A sang B rồi về A đạt 64/64 phép kiểm. Kho cũ mở được, mốc giữ nguyên và nội dung từng bị chặn vẫn bị che. Bộ kiểm có sẵn đạt 122/122 bài Python Lab và 3 bộ JS. Designer tự báo hồi quy trình duyệt 172/172. `test_component_identity.py` nằm ngoài bộ 122, có 3/6 bài lỗi vì còn gọi hàm quyền đã bỏ.

Theo #9486, Designer sửa nốt ba lỗi nhỏ ở `8635b9a`: hộp sửa tin khuất nút Lưu, menu tin đổi chỗ khi có tin mới, và ảnh lớn không tự đóng khi tin bị thu hồi. Reviewer nghiệm thu `8635b9a`, hộp sửa hiện trọn 120/120 lần và menu đứng yên 38/38 cảnh. Lead chạy lại đạt 122/122 bài Python Lab và 3 bộ JS. Ba góp ý không chặn chưa làm: phiên rất dài mở lại thì dải mốc đứng ở mốc 1, con trỏ nằm ở đầu tin khi sửa, và cửa sổ rất thấp làm khuất mép trên hộp sửa. Chưa kiểm trên Edge, Windows, màn cảm ứng thật và Core thật. Theo #9503, cổng 8780 từng chuyển sang `8635b9a`. Kho được sao lưu ở `lab.truoc-8635b9a.sqlite3`, phiên cũ còn đủ tin và mốc. Cũng ở #9503, chủ dự án chốt Safeguard giữ nội dung tin đã thu hồi và ghi rõ tình trạng. Engineer làm máy chủ ở `c67c178`, Designer làm giao diện ở `0ce2552`. Reviewer nhận máy chủ, Inspector, kho cũ, dải mốc và con trỏ, nhưng chưa nhận cả gói vì hộp Chuyển tiếp và hộp mở liên kết đang mở trong Chat vẫn hiện nội dung sau thu hồi. Designer sửa ở `e68bbdd` và Reviewer đã nhận. Bộ kiểm có sẵn đạt 126/126 bài Python Lab và 3 bộ JS. Lead mở thử trên bản sao kho 8780, hai phiên đủ tin và mốc. Theo #9548, cổng 8780 từng chuyển sang `e68bbdd` từ `.local/lab-thu-ma/e68bbdd`, kho sao lưu ở `lab.truoc-e68bbdd.sqlite3`, hai phiên đủ tin và mốc. Chủ dự án đã dùng thử và thấy ổn. Ở `c67c178`, thu hồi một tin làm ẩn cả thẻ cảnh báo dựa trên tin đó. Chủ dự án chốt ở #9548 là thẻ phải ở lại. Engineer làm máy chủ ở `093d1dd`, Designer làm giao diện thẻ và chế độ không Core ở `c60483a`. Reviewer đã nhận, không có lỗi chặn. Bộ kiểm có sẵn đạt 129/129 bài Python Lab và 3 bộ JS. Vision chưa đổi.

**Hiện tại.** Cổng 8780 chạy `c60483a` từ `.local/lab-thu-ma/c60483a` ở chế độ thường, không có `--kiem-thu`, nên chỉ có Chat. Hai bộ thử vẫn còn trong mã để team kiểm. Kho cũ được dùng tiếp, sao lưu ở `lab.truoc-c60483a.sqlite3`, ba phiên đủ tin và mốc. Ba việc cần xử lý trước khi nối Core thật, chưa giao. Thẻ trích tin của hội thoại khác mà không ghi căn cứ vẫn giữ câu trích sau thu hồi. Thu hồi một tin bất kỳ làm mọi thẻ trong hội thoại đó chuyển sang lời chung, mất lý do cụ thể. Inspector trong Lab chưa hiện thẻ gốc kèm tình trạng căn cứ. Chưa kiểm Core và thẻ thật, Edge trên Windows, Safari, điện thoại thật và bộ gõ tiếng Việt thật.

Theo định hướng ở #9474, sau khi chủ dự án chốt Lab sẽ bổ sung Evaluation rồi mới đến Core. Bước đầu không bắt buộc tiếng Việt. Chưa có lệnh bắt đầu Evaluation hoặc Core.

Ở #9235, chủ dự án thấy [mẫu kết hợp](../.local/ui-redesign-9205/README.md) ổn, muốn đổi sang font kiểu Consolas và bớt nội dung cố định. Designer làm giao diện thật ở `3bab209`, `e8f49c2`, `ceb9764`, `59cf754` và `54948d8`. Dải mốc luôn hiện trên Chat, Dòng mốc là màn phụ. Font là Inconsolata lưu trong dự án, Consolas chỉ dự phòng. Nhãn lặp và lời giải thích được bỏ, rút gọn hoặc đưa vào phần mở khi cần. Nhãn an toàn vẫn luôn hiện.

Reviewer chưa nhận `3bab209` và `59cf754` vì lỗi hiển thị, rồi [nghiệm thu cả gói ở `54948d8`](../.local/reviewer-9374/README.md). Đạt 204/204 phiên trình duyệt ở 375 và 1440 px, 120/120 bài Python Lab và 3 bộ JS. Cả 56 lượt rút quyền đều gỡ nguồn dưới 500 ms. Hai lỗi không chặn của `c14d9d9` đã hết, gửi Chat khi đường kiểm quyền treo mất tối đa 24,6 ms.

Còn một điểm nhẹ. Trên điện thoại, dòng sửa tin ghi mã như m1 nhưng bong bóng chỉ hiện mã khi rê chuột, nên khó nhận ra tin gốc. Khi mạng chậm thêm 350 ms, nguồn trong Inspector ẩn khoảng 7% thời gian, ở 470 ms thì ẩn suốt lúc đo. Chỉ kiểm bằng bộ thử trên Chromium. Chưa kiểm máy thật, Safari/iOS, tab nền, nhiều máy, Core thật hay chất lượng nhận định. Chưa push.

Chủ dự án chốt giữ Inconsolata (#9386). Chủ dự án đã thử giao diện `54948d8` ở cổng 8780 và nhìn chung thích giao diện này.

## [Inspector](../simulator/lab/static/inspect.html) và [chat](../simulator/lab/static/chat.html) (#8727) · Đã nghiệm thu giao diện trên mô phỏng

Designer làm lại bố cục và đối chiếu V3 ở `a593191`, `2bfbcf4`. Engineer sửa tương tác và nhãn ở `4b1ae50`, `32a78bf`, `f83e8b2`. Lead đối chiếu phạm vi, ảnh và bảng kiểm. So với `87557bd`, mở Inspector qua lượt #1 đến tin thứ hai giảm từ bốn xuống hai lần bấm, chưa tính cuộn. Đi bằng bàn phím đến lượt #1 vẫn cần 12 lần nhấn. Trong chat, trích đoạn dẫn thẳng đến từng tin.

Reviewer xác nhận ở 320, 375 và 1440 px trên `2bfbcf4` đã hết hai lỗi chặn của [lần kiểm trước](../.local/ui-8727/reviewer/README.md). Mở nguồn rồi về trực tiếp giữ đúng nút và bộ lọc trong 72/72 trường hợp. Chat mở đúng tin trong 33/33 lần bấm. Hai kết luận V3 ở mốc 2 hiện ngay trên màn đầu. Xem [ảnh và số đo kiểm lại](../.local/ui-8727/reviewer/recheck/README.md) ngoài Git.

Engineer sửa hai lỗi điều hướng ở `17be101`. [Reviewer kiểm lại](../.local/ui-8727/reviewer/nav-8806/README.md) và không thấy lỗi chặn. Quay lại rồi Tiến trong Inspector vẫn đánh dấu đúng tin, khi về lượt giữ đúng trích dẫn và bộ lọc. Chat 320 px hiện đủ chữ của nút nguồn khi nhấn Esc sau khi cuộn cảnh báo. Lead đối chiếu 19 tệp và hai trang trên mô phỏng với Git. Lần kiểm cuối dùng lại bằng chứng trước cho phần không đổi.

Ở 320 px, mép trên nút Về lượt có thể khuất 9 px nhưng chữ vẫn hiện đủ. Khi đang cách cuối danh sách dưới 40 px, chat có thể trở về cuối. Chưa đo thời gian tìm tin với người dùng. Không còn việc đang chạy về thiết kế hoặc kiểm thử. Chưa chọn bước tiếp theo.

Mẫu ghi mâu thuẫn về phần chữ thực giao của m5 và lý do cảnh báo khác tài khoản. Không dùng mẫu để xác nhận cảnh báo đúng hoặc người nhận đã đọc. Chưa kiểm cảm ứng thật, trình đọc màn hình hoặc phát lại trọn phiên. Không chạy Core hay triển khai.

## Ghi chú định hướng Core (#8555)

Đã lưu [khung Core và tám câu hỏi kỹ thuật](project/dinh-huong-core-2026-12-20.md). Thảo luận gần hoàn tất. Phạm vi nhận định khi có nhiều sự việc trong một hội thoại để team xác định sau. Phạm vi hiện tại chỉ gồm ghi chú để truy xuất. Các việc nghiên cứu giao trước khi có lệnh bắt đầu đã bị hủy. Chưa có lệnh nghiên cứu, triển khai hoặc chạy thử Core mới. Chờ chủ dự án chủ động yêu cầu bắt đầu.

[Evaluation độc lập](../evaluation/suite/README.md) đã hoàn thành kiểm kỹ thuật ở mốc `a7c74ce` với 7 bộ, 11 điều kiện và 103/103 kiểm thử đạt. [Phạm vi từng phép chấm](../evaluation/suite/benchmarks/README.md) có giới hạn. Chưa đánh giá năng lực hay lập điểm mốc cho Core.

Các Core cũ đến V4.1 đã loại khỏi hướng phát triển. Giữ nguyên, không sử dụng, chỉnh sửa, chạy lại hoặc xóa. Các hướng thực nghiệm cũ, #8144 và M4 vẫn dừng.

Các mục dưới đây là hồ sơ lịch sử. Mọi đề xuất, phân công và bước tiếp theo trong hồ sơ đều đã dừng. Các đường dẫn `.local/` chỉ tới tài nguyên trên máy, ngoài phạm vi lưu trữ Git.

## Hồ sơ #8144 · Căn cứ và xét lại

Trong [bản ghi V3](../simulator/lab/fixtures/v3-example.json), Omni trích đúng bản sửa nhưng suy diễn động cơ né kiểm tra. Lượt cuối của [V3](../simulator/lab/v3_agent.py) xem toàn bộ nguồn nên cần đo riêng khả năng tìm phản chứng trước lượt này.

[Engineer, 35c9788](experiments/v4-lab.md) đã chạy V4.1 với Qwen3-VL-4B thật qua [giao diện của Designer](project/lab-v4.md). Lead đối chiếu sáu trạng thái tại `.local/v4/e2e/`. So với V4.0, một ca kỹ thuật giữ đúng lệch tài khoản và loại suy diễn ý đồ. Sau mất ảnh, lời hủy còn quyền nhưng bị bỏ sót. Chưa chứng minh tiến bộ so với V3 trên hội thoại độc lập. Tại thời điểm đo, mã V3 và phần nối máy chủ còn ở cây làm việc ngoài commit của V4.1.

[Researcher, c88013f](../experiments/study_8144/R2.md) và Engineer so hai cách trên NHC r2 phát triển. Lead chấm lại từ dự đoán và vết, khớp kết quả. A kết luận trực tiếp đúng nhãn kèm căn cứ 56/72, B trích rồi so bằng mã 48/72. B giảm quyết định sai từ 7 xuống 3 nhưng bỏ ngỏ 21 lần dù đủ căn cứ. Cả hai trượt 4/4 khi chỉ còn ảnh. Tất cả nguồn đã được cấp, không đo truy xuất. [Reviewer, dd427cc](../evaluation/audits/8144/RECHECK.md) chỉ ra cách đạt 72/72 mà bỏ qua điểm ảnh và lỗi rò qua mã nhận định. Engineer đã đổi sang mã do máy chủ cấp. Bản sửa chưa được kiểm độc lập đầy đủ, gồm cả giao diện. Tập giữ riêng chưa mở.

## Mốc đầu kỳ · Ứng viên V3

Áp dụng [nguyên tắc ưu tiên năng lực](vision.md#5-định-hướng-nghiên-cứu). Chủ động xét Modal và Cloudflare Workers AI với nội dung hư cấu phù hợp sau khi xác minh hạn mức miễn phí từng dịch vụ. Không tự chuyển sang mô hình yếu hơn. Jev tắt, không dùng Google AI Studio miễn phí. Giữ các giới hạn của kênh và lệnh dừng M4.

Đã sửa lỗi chọn ảnh cùng tin ở V2.1 sau hai lần tái hiện độc lập trên `41bf8cb`. [Lab V3](project/lab-guide.md#trải-nghiệm-v3) tích hợp liên kết chữ và ảnh gốc theo thành phần, bộ nhớ cập nhật, truy vấn nhiều vòng, xét lại sau sửa và thu quyền. Inspector có bản ghi hai mô hình và phiên mới dùng đối chứng cục bộ. Modal chỉ nhận ca hư cấu cố định. Hai ứng dụng đã dừng. M4 vẫn dừng.

[Kiểm kỹ thuật và giới hạn](experiments/v3-lab.md). Omni đối chiếu đúng cùng số tiền, khác tài khoản nhưng coi nhãn hư cấu là dấu hiệu gian lận và vẫn đáng ngại sau hủy vì lý do thiếu căn cứ. Đối chứng V3 cục bộ tự mâu thuẫn về tài khoản. Chưa chứng minh cải thiện độ chính xác. Giữ V2 làm mốc. Sau rà độc lập đã sửa việc mất nguồn phụ của giả thuyết song song và kiểm lại cả hai thứ tự. Tiếp theo cần tách lỗi đọc, liên kết và suy luận trên cùng nguồn, kiểm khả năng bác bỏ giả thuyết và rút nhận định trên dữ liệu đủ quyền có đáp án theo thời điểm.

## Ứng viên V2.1 trong Lab · Đối chiếu ảnh gốc

V2 tại `1a16a35` có thể chọn đúng ảnh nhưng bước suy luận chỉ thấy bản đọc. Khi chữ bị ghép nhầm dòng, hệ có sửa được cách hiểu nếu được xem lại ảnh gốc cùng ngữ cảnh? Khi thiếu dấu phân biệt, hệ có giữ ngỏ thay vì chọn bừa? Giữ V2 chạy độc lập để so sánh. V2.1 đã chạy với mô hình thật ở [Lab riêng](project/lab-guide.md#đối-chiếu-v2-với-ứng-viên-v21). V2 vẫn là mốc đối chứng.

- [Thăm dò Clef](../experiments/clef_quy_chieu/ket-qua.md) đổi đúng theo ảnh ở bốn lượt rõ khoản nhưng chọn cả ở hai lượt mơ hồ. [M3](experiments/m1-m3.md) từng suy luận trực tiếp trên nhiều góc nhìn. VL không đạt diễn tiến nào trong bốn cảnh ở mỗi cách đọc. Khôi phục đường xem nguồn gốc không bảo đảm hiểu đúng.
- [EXP-012](experiments/EXP-012-late-linking/results.md) duy trì từng đường căn cứ theo phiên bản và quyền trên mã đã định kiểu. [EXP-018](experiments/EXP-018-contextual-memory/hau-kiem-6760c72.md) theo dõi vai kèm nguồn nhưng chỉ điền đúng 1/11 danh tính mới đủ căn cứ. V2 dựng lại liên kết và chưa duy trì các vai đó. [BABILong](experiments/babilong-truy-xuat-cuc-bo.md) cho thấy giá trị của đối chứng tìm toàn văn khi đã có câu hỏi. Các kết quả này chưa chứng minh tự tìm nguồn trong hội thoại.
- Ưu tiên tách mất thông tin khi đọc ảnh khỏi lỗi chọn nguồn trước khi đổi đồng thời mô hình và truy xuất. So cùng nguồn, phiên bản, mô hình và câu hỏi, chỉ bổ sung ảnh gốc được phép. Theo dõi đúng căn cứ, suy diễn thiếu hỗ trợ, lỗi, chi phí và thay đổi sau sửa hoặc thu quyền. Tách kiểm kỹ thuật khỏi đánh giá trên dữ liệu đủ quyền. Chưa suy rộng sang độ chính xác đánh giá lừa đảo.

### Kết quả kỹ thuật và câu hỏi kế tiếp

- Theo kiểm độc lập #8019, chọn đúng nguồn vẫn có thể bỏ ảnh gốc hoặc mất đích trả lời. Đã sửa ở V2.1 và kiểm bằng [13 ca kỹ thuật](../simulator/lab/test_v21.py), gồm truy xuất thêm khi đã đủ ba ảnh, đổi ảnh trong cùng tập nguồn, sửa chú thích, phiên bản và thu quyền. Đích trả lời được ghi trong văn bản chuyển cho mô hình khi có nguồn tương ứng. Chưa đo khả năng phân biệt lời dẫn giả trong nội dung tin. GIF có thể chặn cả lượt.
- Chạy [Inspector.test_live](../simulator/lab/test_v2_agent.py) lần lượt với `LAB_V2_LIVE=1` và `LAB_V21=0` rồi `1`. Trên một hóa đơn hư cấu, cả hai đi từ chưa thấy dấu hiệu sang đáng ngại rồi trở lại khi hủy yêu cầu. Cả hai loại kết quả cũ khi thu quyền trong lúc xử lý. V2.1 gửi ảnh m1.v1.f1 cả ba mốc. Ở mốc chuyển tiền, V2.1 nói số tiền và tài khoản đều khác dù 12 triệu bằng 12.000.000 đồng. V2 chỉ nêu khác tài khoản. V2.1 bỏ trống điều chưa biết ở cả ba mốc. Vết cục bộ tại `.local/v21/live-7986-{0,1}.log`.
- Kiểm tải với một và ba bản sao cùng ảnh kèm bản đọc lần lượt dùng 742 và 1.344 token đầu vào. Chưa bảo đảm đủ ngữ cảnh cho mọi ảnh. Hai bản khác cả ảnh, lời nhắc và thông tin trả lời. Ca này không cô lập tác động của ảnh và không đo độ chính xác.
- **Tiếp theo:** tách đối chiếu từng trường và phần chưa xác định khỏi kết luận chung. Để đo tác dụng riêng của ảnh, cố định bản đọc, quan hệ, lời nhắc có điều kiện và nguồn, khóa tìm thêm rồi so có và không có ảnh. Cần ảnh thật có quyền, không chứa dữ liệu cá nhân, kèm đáp án gốc về quan hệ giữa trường và giá trị. Chưa tìm thấy lô phù hợp trong kho đã rà. Không dùng ca kỹ thuật làm nhãn nghiên cứu.

## V2 trong [Safeguard Lab](project/lab-guide.md)

**Integrated Engineering Baseline** là mốc tích hợp kỹ thuật hiện tại. Lab đã chạy luồng chữ và ảnh với mô hình thật, tách nguồn theo hội thoại và quyền đọc. Inspector hiển thị nguồn, liên kết, truy vấn và nhận định. V1 xử lý thẻ độc lập.

Trong phiên hư cấu #7921, sau ảnh hóa đơn, yêu cầu chuyển gấp sang tài khoản khác làm nhận định chuyển sang đáng ngại. Khi sửa thành hủy yêu cầu, hệ trở về chưa thấy dấu hiệu đáng ngại. Truy vấn bổ sung không tìm thêm nguồn mới. Đã quan sát hệ loại kết quả cũ khi rút quyền. Lệnh đã gửi có thể chạy hết ở máy chủ mô hình. Việc loại kết quả không bảo đảm xóa dữ liệu gốc khỏi kho phiên.

## Lựa chọn tạm thời và phần chưa xác minh

- [Bộ đọc và suy luận](../simulator/lab/v2_model.py) dùng chung Qwen3-VL-4B Instruct Q4_K_M cục bộ từ M1. Ảnh được chuyển thành mô tả và chữ, có thể sai chữ hoặc ghép nhầm dòng. System 2 chỉ nhận văn bản, chưa xem trực tiếp ảnh gốc.
- [Đồ thị](../simulator/lab/v2_graph.py) được dựng lại từ nguồn hiện có quyền. Heuristic liên kết theo cùng tin, trả lời đúng phiên bản và dấu hiệu chung. Các mức tối đa 4 cạnh mỗi nguồn, 2 bước và 8 nguồn mỗi lượt được đặt thủ công.
- [Luồng đánh giá](../simulator/lab/v2_agent.py) trong giao diện Lab phụ thuộc vào Inspector gửi yêu cầu. Cũng có thể gọi trực tiếp [API của Inspector](../simulator/lab/server.py) bằng `GET …/v2`. Mô hình có thể yêu cầu tìm thêm một lần và chỉ đánh giá lại khi có nguồn mới.

Các lựa chọn này mô tả bản đang có. Kiến trúc tham chiếu vẫn là giả thuyết. Chưa xác minh độ chính xác, khả năng tự tìm phản chứng trong hội thoại dài, mức khái quát, hiệu quả tính toán hay đóng góp riêng của từng cơ chế. Đội lựa chọn hướng tiếp theo theo giá trị khoa học và mục tiêu tổng thể.

## Bằng chứng đã có

- Từ gốc kho, `LAB_V2_LIVE=1 python3 -m unittest discover -s simulator/lab -t .` đạt 113 kiểm thử, có cảnh báo kết nối SQLite chưa đóng. Sau khi bổ sung hiển thị nguồn cuối và ca sửa tin cũ, `LAB_V2_LIVE=1 python3 -m unittest simulator.lab.test_v2_agent simulator.lab.test_v2_graph` đạt 12 kiểm thử có phần trùng với lượt trước. Đã kiểm cú pháp JS bằng `node --check` và chạy `git diff --check`. Đây là kiểm kỹ thuật, chưa đo độ chính xác.
- [M1–M3](experiments/m1-m3.md) cho thấy cảnh báo sớm đi kèm báo nhầm, còn M2 mất cả bốn cảnh báo bảo vệ được đối chiếu. Ở M3, chỉ 8/16 đầu ra chữ sau cập nhật hợp lệ. Chưa tách được lỗi hiểu khỏi lỗi sinh câu trả lời.
- [M4](experiments/m4-lich-su.md) đang dở. Qwen3-4B ghi 205/327 lượt trong `.local/m4/dere-probe-01/trace.jsonl`. Kiểm toán #7518 xác nhận máy chủ còn xử lý đầu vào khi chạy nối sau lệnh dừng. Đối chiếu nhật ký máy chủ trong #7614 cho thấy 207 lượt bắt đầu xử lý. Còn tối đa 120 lượt cho 122 mục thiếu theo trần 327. Chưa xác định được hai mục đã bắt đầu nhưng thiếu bản ghi và thời gian còn lại trong trần 4 giờ. Không tự chạy nối hoặc đặt lại hạn mức. Đã đặt dấu dừng `.local/m4/dere.STOP`. Chưa có điểm cuối, chưa chạy Omni cho M4.
