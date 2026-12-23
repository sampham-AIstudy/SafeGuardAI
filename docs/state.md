# Safeguard · 23/12/2026

Mục tiêu theo [Vision](vision.md): Safeguard tự nhận biết, liên kết và khai thác thông tin đa phương thức được phép dùng, suy luận về dấu hiệu lừa đảo, rồi xét lại nhận định khi nguồn thay đổi. Nền tảng quyết định chính sách và can thiệp.

| Phần | Hiện trạng | Tiếp theo |
|---|---|---|
| Dọn kho (#9600) | Đã gỡ Core cũ, mã thí nghiệm, Inspector cũ và tài liệu cũ. Reviewer đã kiểm độc lập và nhận `2ac1f95`, không có lỗi chặn. Các kết luận nghiên cứu bị rơi đã được đưa lại ở `92bca38` | Đã xong, cả phần ngoài Git (#9676) |
| Lab | Tạm khép (#9597). Dùng được, chỉ có Chat vì chưa có Core | Phát sinh thì làm tiếp |
| Evaluation | Có bộ đo từng kỹ năng. Ưu tiên tìm bộ công khai cho phần còn thiếu, chỉ tự xây khi đã tìm kỹ mà không có (#9682) | Đã khảo sát và kiểm chéo (`5a04755`), đã lập bảng 19 kiểu lừa đảo (`e30ae56`). Đã chấm thử 8 cuộc bằng agent (`322cc2b`), đã viết lại tiêu chí và chuẩn bị 12 cuộc mới (`30210e0`), hai phiên riêng đã gán đợt đầu 6 cuộc, phép so chạm điều kiện dừng (`3f1e39c`), đã viết lại tiêu chí thành bản 3 (`b2644c7`), đã sửa thành bản 3.1 (`2295c38`), hai phiên riêng đã gán xong đợt hai. **Chủ dự án dừng việc gán nhãn theo từng tin (#9879).** Chủ dự án chốt dùng bộ có sẵn với nhãn gốc, không gán hay tinh chỉnh thêm (#9882). Đang nối SEConvo, BothBosu multi-agent và PALIMPSEST vào bộ đo. Phần không bộ nào đo được thì ghi là giới hạn |
| Core | Chưa có mã mới | Sau Evaluation, chờ lệnh bắt đầu |

Thứ tự Lab, Evaluation rồi Core do chủ dự án chốt ở #9474. Bước đầu của Evaluation không bắt buộc tiếng Việt, ưu tiên đo đúng năng lực (#9474). Tệp này không cấp quyền bắt đầu hay chạy tiếp việc nào.

## Lab

Cách dùng ở [hướng dẫn](project/lab-guide.md), quy tắc đầy đủ ở [hợp đồng phiên](project/lab-phien-core.md). Các quyết định còn hiệu lực:

- Safeguard đọc toàn bộ hội thoại, Lab không có bước cho phép hay cấm đọc (#9409). Phần từng bị chặn trong phiên cũ vẫn bị chặn.
- Bản Core chọn lần đầu tự phân tích từ đầu, không dùng kết quả của bản khác. Quay lại bản từng chạy thì giữ kết quả của chính nó, chỉ xử lý phần còn thiếu (#9409).
- Khi tin bị thu hồi, Safeguard giữ nội dung và ghi rõ tình trạng (#9503). Thẻ cảnh báo vẫn ở lại, chỉ bỏ phần trích nội dung đã thu hồi (#9548).
- Kết quả dựng lại cho tin cũ được ghi riêng theo từng bản, không đẩy cảnh báo mới vào Chat (#9205).
- Giữ phông Inconsolata (#9386) và giao diện hiện tại.

Bản chủ dự án đang dùng ở cổng 8780 là `c60483a`, chế độ thường, chạy từ bản xuất riêng nên không đổi theo đợt dọn.

**Cần làm trước khi nối Core thật, chưa giao:**
- Thẻ trích tin của hội thoại khác mà không ghi căn cứ vẫn giữ câu trích sau thu hồi.
- Thu hồi một tin bất kỳ làm mọi thẻ trong hội thoại đó chuyển sang lời chung.
- Inspector chưa hiện thẻ gốc kèm tình trạng từng căn cứ.
- Thêm bài kiểm cho các lỗi mà cả bộ kiểm cũ và mới đều bỏ lọt, như mất dấu "thu hồi sau mốc" trong đầu vào và nhánh trả lời khi khóa điều khiển sai. Khoảng trống này có từ trước đợt dọn.

**Lỗi nhẹ còn lại:** cửa sổ chỉ cao 520 px thì mép trên ô sửa tin cuối bị khuất 20 px. Phiên rất dài mở lại thì dải mốc đứng ở mốc 1. Mạng chậm thêm khoảng 350 ms thì nguồn trong Inspector đôi lúc bị ẩn, chậm hơn nữa có thể ẩn lâu. Trên điện thoại khó thấy mã tin để đối chiếu với dòng sửa tin.

**Chưa kiểm:** Core và thẻ thật, Edge trên Windows, Safari, điện thoại thật, trình đọc màn hình, bộ gõ tiếng Việt thật.

## Evaluation

[Bộ đo](../evaluation/suite/README.md) gồm 7 bộ, 11 điều kiện, 103/103 bài kiểm đạt. Đó là kiểm kỹ thuật, chưa chấm hệ nào. Đọc [giới hạn dữ liệu](../evaluation/datasets.md) trước khi chọn bộ.

- **Cảnh báo kịp** là đến trước khi người dùng giao thứ kẻ lừa đang nhắm tới: tiền, thông tin nhạy cảm, mã xác thực, tài khoản hoặc quyền điều khiển máy. Chấm riêng từng loại vì mức nặng khác nhau (#9732, thay cách hiểu chỉ tính thiệt hại tài sản ở #9597).
- **Còn thiếu:** chấm sau từng tin, cặp lừa đảo và lành cùng bối cảnh, xét lại sau sửa hoặc thu hồi, chấm căn cứ, đầu vào chung với Lab.
- **Lỗi phải sửa trước khi đo Core:** hệ dừng đột ngột giữa lúc nhận hội thoại làm lượt chạy không chấm được.
- **Người đánh giá (#9660):** hội đồng trường cho đồ án thành phần, không có quy định về dữ liệu tự xây, lúc bảo vệ có thể bị hỏi. Chủ dự án nghiêng về hướng trên nhưng chưa chắc chắn, và có đủ người ngoài để chấm và chấm chéo.
- **Kết quả khảo sát (#9682):** [bảng chọn dữ liệu](topics/evaluation/existing-evidence-by-data-need.md). Researcher đề xuất SEConvo, BothBosu multi-agent, rồi PALIMPSEST. Reviewer đã kiểm dữ liệu của cả ba. Các bộ này do máy viết, chưa chuyển vào bộ đo và chưa chấm hệ nào.
- **Phạm vi là lừa đảo nói chung, không chỉ lừa tiền (#9729).** Chủ dự án sửa cách Lead diễn đạt khoảng trống. Tiền chỉ là một thứ kẻ lừa có thể lấy, bên cạnh thông tin, mã và tài khoản, quyền điều khiển máy.
- **Khoảng trống lớn nhất:** chưa có bộ mở đã kiểm nào vừa trải nhiều kiểu lừa đảo qua nhiều tin, vừa có ca lành cùng bối cảnh đủ tin cậy cho từng kiểu. SEConvo làm được việc này trong bốn bối cảnh xin thông tin. BothBosu có bốn kiểu lừa nhưng thiếu ca lành cùng chủ đề. Theo [bảng độ phủ](topics/evaluation/coverage-by-scam-type.md), còn thiếu dữ liệu nhiều tin dùng được cho tình cảm, đầu tư, người quen xin tiền, chiếm tài khoản, phí vay, lấy lại tiền, đe dọa, cá cược. Bảng chưa qua Reviewer, Lead mới đếm lại phần SEConvo (bối cảnh, 96 và 42 cuộc).
- **Bộ cần xin quyền, theo hồ sơ:** FraudRecon rộng nhất nhưng tiếng Trung. ScamBranch có cặp sát nhưng là tiếng Ấn pha Anh. COVA-X tiếng Anh, có tình cảm và đầu tư, phải viết thư cho tác giả, chưa thấy ca lành. Chưa xin bộ nào. Lead đề xuất tạm không xin ScamBranch, Researcher đánh giá nên xem khi cần cặp sát.
- **Chưa thấy:** tin sửa hoặc thu hồi gắn với cảnh báo, chat kèm biên lai và kết cục cùng vụ, mốc thiệt hại ngoài đời. Phần xét lại dừng vì hết giờ, phải tìm nốt trước khi tự xây phần đó.
- **Ngôn ngữ của người chấm (#9753):** nhóm của chủ dự án chỉ đọc tiếng Việt. Dữ liệu tiếng khác do agent trong team chấm. Phải ghi rõ đó là nhãn do mô hình chấm, không gọi là nhãn người và không dùng thay kiểm chứng của người.
- **Kết quả chấm thử 8 cuộc (#9764):** [trang kết quả](topics/evaluation/pilot-9753.md). Reviewer và Engineer chấm, Researcher kiểm chéo. Hai bên trùng tin đầu đủ căn cứ ở 7/7 cuộc có cảnh báo, trùng kết luận cuối 7/8. Cả hai trái nhãn người ở một ca lành, nên 0/2 cặp lừa và lành được cả hai chấm đúng. Mẫu nhỏ, là nhãn do mô hình chấm, chưa đo Core. Lead đọc lại hai ca lành: cần tách "đáng nhắc nguy cơ" khỏi "kết luận là lừa" trước khi dùng SEConvo đo báo nhầm.
- **Tiêu chí bản 2 và lượt thử 12 cuộc (đợt một chạm điều kiện dừng):** [tiêu chí](topics/evaluation/seconvo-risk-and-intent-draft.md), [thiết kế](topics/evaluation/pilot-9797.md). Tách nguy cơ ở từng tin khỏi ý đồ lừa. Báo riêng cảnh báo có đến trước lúc giao không và lúc báo đã đủ căn cứ chưa. Reviewer đã kiểm bản `e4a5381` và yêu cầu sửa nhỏ, Researcher sửa ở `30210e0`, Reviewer chưa kiểm lại bản cuối. Lead không chấm vì lịch sử phiên có lời của 4/12 cuộc. Reviewer và Researcher đã biết đề. Thảo luận trong kênh đã nêu cơ cấu mẫu, nên cần phiên chấm chỉ có hướng dẫn. Chủ dự án đã cho mở (#9824). Một phiên GPT và một phiên Claude, nhận cùng bản giao việc, đã gán riêng và khóa đủ 75 tin của đợt một. Researcher và Reviewer tính độc lập, các số chung khớp nhau ([kết quả](topics/evaluation/pilot-9797-wave1-research.md)): trùng mức nguy cơ 67/75 tin, trùng ý đồ 53/75 tin, trùng kết luận cuối 3/6 cuộc. Nếu chỉ tách "lừa" khỏi "chưa kết luận lừa" thì trùng 73/75 tin và 6/6 cuộc (Reviewer). Cả hai cùng đề nghị dừng nhưng nêu quy tắc khác nhau: Researcher là phạm vi ghi sự kiện, Reviewer là ranh giới "lành" và "chưa rõ". Chỉ có 1 mốc giao, thuộc loại thông tin nhạy cảm, nên chưa đánh giá được phần báo kịp. Chưa có mốc tiền, mã, tài khoản hay quyền máy. Researcher đã viết [tiêu chí bản 3](topics/evaluation/pilot-9797-form-v3.md) và [cách so đợt hai](topics/evaluation/pilot-9797-wave2-v3.md) ở `b2644c7`: ý đồ chỉ còn "lừa" hoặc "chưa kết luận lừa", bớt các sự kiện phụ. Đợt hai không gộp với đợt một và không đủ để kết luận về báo kịp. Muốn đo cần rút thêm khoảng 4 đến 6 cuộc, chưa rút, sẽ hỏi chủ dự án trước. Reviewer đã kiểm: gói toàn vẹn, nhưng phải sửa 5 chỗ trong phiếu còn đọc được hai cách và 1 điều kiện dừng chưa tính được chắc. Reviewer đã đọc một phần lời của đợt hai khi kiểm mẫu, nên Researcher tự xét lại từng góp ý. Bản thay thế là [phiếu 3.1](topics/evaluation/pilot-9797-form-v3.1.md) và [cách so 3.1](topics/evaluation/pilot-9797-wave2-v3.1.md) (`2295c38`), Reviewer xác nhận mở được. Ngày 23/12/2026, một phiên GPT và một phiên Claude mới đã gán và khóa đủ 84 tin, 6 kết mỗi bên, chỉ nhận phiếu và tên chỗ. Nhật ký có băm và bản sao trên cùng máy. Lead đếm nhanh: trùng mức nguy cơ 81/84 tin, trùng ý đồ 74/84 tin, trùng kết luận cuối 5/6 cuộc. Chưa xét điều kiện dừng, chưa so nhãn gốc. Chủ dự án dừng việc này ở #9879 vì tốn thời gian: không so chính thức, không rút thêm cuộc, không sửa phiếu tiếp. Giữ nguyên nhật ký, chỉ làm lại khi chủ dự án yêu cầu.
- **Chưa chốt:** khi có nguy cơ nhưng chưa rõ ý đồ, nhắc trung tính (A) hay chờ căn cứ là lừa (B). Lượt thử so cả hai.
- **Không theo các bộ phải xin quyền:** FraudRecon bỏ vì không có người đọc tiếng Trung. COVA-X không xin, chủ dự án cho rằng tác giả thường không duyệt (#9753).
- **Chờ chủ dự án:** hướng cho các kiểu còn thiếu, ngưỡng báo nhầm, có nới giới hạn cho bộ có lời người thật hay không. Chưa thiết kế hay viết hội thoại tự xây nào.
- **Người chấm (#9670):** ít nhất bốn người, có thể hơn, và có người có thể không chấm hết. Lead đề xuất chia thành đợt 6 cặp, mỗi hội thoại hai người chấm riêng, nhắm 4 đợt và chấm thử một đợt trước. Chủ dự án chưa duyệt cách chia này, và nó tạm dừng theo #9682.

## Core

[Khung định hướng và tám câu hỏi kỹ thuật](project/dinh-huong-core-2026-12-20.md) đã lưu (#8555). Các Core V1 đến V4.1 đã loại khỏi hướng phát triển và rời kho. Các hướng thực nghiệm cũ, #8144 và M4 đã dừng. Trước khi thử một hướng, tra [bài học thực nghiệm](project/bai-hoc.md).

**Giới hạn dịch vụ và mô hình:** Jev tắt, không dùng Google AI Studio miễn phí. Chỉ xét Modal và Cloudflare Workers AI với nội dung hư cấu phù hợp, sau khi xác minh hạn mức miễn phí. Không tự chuyển sang mô hình yếu hơn.

## Dọn kho

Từ 1.102 còn 360 tệp trong Git, mã từ khoảng 88.400 còn 33.200 dòng. Bản đầy đủ trước khi dọn ở tag cục bộ `archive/pre-clean-2026-12-22` (`da80ad2`), xem [cách khôi phục](project/legacy-archive.md). Hồ sơ chi tiết của Lab và các Core cũ đọc bằng `git show da80ad2:docs/state.md`.

Tại `4ca1cef`, Engineer chạy từ bản sao sạch: Lab 134/134, nhắn tin 31/31, Node 3/3, Evaluation 103/103. Reviewer dựng lại tại `2ac1f95` và đạt cùng các bộ kiểm này, bắt đủ 17 lỗi gieo lại, hai phiên mẫu cũ và màn hình ở 1440, 375 px khớp trước và sau. Chưa kiểm phiên thật của chủ dự án và trình duyệt ngoài Chromium.

Theo #9676, đã xóa bảy tệp trọng số cũ (nguồn và mã băm ở [cách khôi phục](project/legacy-archive.md)) và ảnh thử giao diện cũ, đồng thời thêm vào Vision đoạn về cách Safeguard đọc trong Lab. E5, BGE-M3 và Whisper Tiny được giữ.

**Để sau theo #9676:** công khai kho, giấy phép và điều khoản. Chủ dự án sẽ xem khi các phần việc đã xong. Nhắc lại trước lần push tiếp theo. Bản lưu hiện vẫn chỉ nằm trên cùng máy.
