# V3 trong Lab · 18/12/2026

[Trải nghiệm](../project/lab-guide.md#trải-nghiệm-v3) · [Vision §5](../vision.md#5-định-hướng-nghiên-cứu) · [Trạng thái](../state.md)

**Câu hỏi.** Khi một yêu cầu thay đổi, có thể xem được chi tiết nào gắn hai thành phần, nguồn nào được tìm lại, mô hình có đối chiếu đúng hay không và kết luận nào còn hiệu lực? V3 là ứng viên nghiên cứu. V2 vẫn là mốc tích hợp. Nền tảng quyết định can thiệp.

## Lựa chọn có thể thay đổi

- [Liên kết](../../simulator/lab/v3_association.py) dùng mô hình nhận ảnh gốc và chữ để đề xuất quan hệ, kể cả giữa hai nguồn cũ, có hướng, giả thuyết và căn cứ riêng. Mỗi lần thay trọn lô sau kiểm quyền, kể cả lô rỗng. Không lấy kết luận trước để tạo liên kết. [Clef](https://developers.cloudflare.com/workers-ai/models/clef-omni/) chấm cặp cho trước, nên dùng làm đối chứng riêng. [Kết quả cũ](../../experiments/clef_quy_chieu/ket-qua.md) cho thấy cần đo cả khả năng giữ ngỏ.
- [Bộ nhớ](../../simulator/lab/v3_memory.py) giữ nút theo tin và phần, theo dõi đổi nội dung riêng với đổi mã phiên bản, cập nhật chỉ mục từ vựng, dựng lại quan hệ cấu trúc. Quan hệ tìm kiếm đi được hai chiều nhưng giữ hướng diễn giải. Bổ sung nguồn trung gian khi dùng đường ngữ nghĩa. Phân biệt đường tìm nguồn với căn cứ đánh giá theo [EXP-012](EXP-012-late-linking/results.md). Không dùng lối thêm dồn add_links cho lô System 1. Trong V3, rút nhận định mỗi khi hình chiếu đổi, đánh giá mới kể cả sau khi cấp lại quyền. Chưa lưu đồ thị qua khởi động lại. Chưa phân biệt rút tin với mất quyền khi thành phần biến mất. Thử tiếp truy xuất theo thời điểm như [Zep](https://arxiv.org/abs/2501.13956) và xếp hạng nhiều đường như [HippoRAG](https://arxiv.org/abs/2405.14831) nếu đường mạnh nhất bỏ sót.
- [Suy luận](../../simulator/lab/v3_agent.py) bắt đầu ở tin cập nhật gần nhất, có thể đặt truy vấn mới trong hội thoại, chọn ID, xem lại ảnh và giả thuyết. Dừng tìm khi truy vấn trống, lặp nguyên văn hoặc hết số vòng. Lượt cuối xem cả nguồn rời để tìm phản chứng. Chưa tự kiểm được truy vấn tương đương về nghĩa. Truy vấn đòi xác minh bên ngoài không được thực hiện ngoài hội thoại. Nếu vượt khả năng mô hình, báo lỗi thay vì tự cắt nguồn. Phải phân biệt kết luận có trích dẫn hợp lệ với kết luận đúng.
- [Qwen3-Omni Thinking](https://arxiv.org/abs/2509.17765) là ứng viên thử suy luận đa phương thức, có đường so với [M3](m1-m3.md). Chưa có bằng chứng đây là mô hình tốt nhất. Qwen3.5-35B-A3B và [InternVL3.5](https://arxiv.org/abs/2508.18265) là ứng viên so tiếp. Qwen3-VL-4B Q4 giữ vai trò đối chứng với V2.1. Ở đối chứng cục bộ, yêu cầu mô hình nêu đối chiếu trước khi xuất liên kết vì cách hỏi ban đầu trả lô rỗng. Khác biệt lời nhắc, ràng buộc JSON, mô hình và bộ chạy ngăn quy kết hiệu ứng cho riêng mô hình.

## Kiểm kỹ thuật

Engineer và Reviewer tái hiện riêng trên 41bf8cb bằng bốn ảnh. Khi chung tin, cùng điểm tối đa nên f1 bị bỏ dù khớp truy vấn, không có lượt gửi thứ hai. [Bản sửa](../../simulator/lab/v2_agent.py) xếp theo từng thành phần trước khi dùng ngữ cảnh tin. [Kiểm độc lập](../../simulator/lab/test_component_identity.py) đối chiếu ID với byte của ảnh thật sự gửi, kể cả đích f2 trong năm ảnh. Bản gốc trượt hai trong sáu ca, bản sửa đạt cả sáu.

[Kiểm V3](../../simulator/lab/test_v3_agent.py) đi qua HTTP, chặn phiên cũ, thử rút quyền khi chờ, thay lô rỗng, hai hướng, giả thuyết song song, nguồn trung gian, bốn ảnh cùng tin và thứ tự sửa. Trang V3 chỉ lấy thông tin mở cửa sổ khi tạo phiên và đọc đường /v3. Không dùng trạng thái đầy đủ của Inspector gốc. Đã quan sát qua trình duyệt một chú thích và ảnh chung tin. Quyền được kiểm lúc gửi và công bố. Không thể thu lại byte đã gửi. Trình duyệt có độ trễ thăm dò.

Các lệnh từ gốc kho, chỉ chạy lệnh Modal sau kiểm quyền và hạn mức của lần chạy đó.

```bash
LAB_V21=0 LAB_V2_LIVE=1 python3 -B -m unittest discover -s simulator/lab -t .
LAB_V21=1 LAB_V2_LIVE=1 python3 -B -m unittest discover -s simulator/lab -t .
python3 -B -m simulator.lab.v3_probe --local-model Qwen3VL-4B-Instruct-Q4_K_M
python3 -B -m simulator.lab.v3_probe --modal
```

Môi trường Modal dùng Python của modal-client, SDK 1.7.0. [Bộ chạy](../../experiments/v3_modal.py) dùng H200, BF16, vLLM 0.14.1, seed 0, nhiệt độ 0, một yêu cầu mỗi lần, trọng số ghim theo M3. [Chương trình](../../simulator/lab/v3_probe.py) chỉ tạo phiên trong RAM với ảnh hóa đơn hư cấu trong kho, yêu cầu chuyển và bản sửa hủy. Không có cổng nhận dữ liệu người dùng. Tối đa 14 yêu cầu, cửa sổ 900 giây, hai ảnh mỗi yêu cầu trong phép kiểm này. Đây là giới hạn phép thử, không phải trần của lõi. Không khởi động M4.

## Kết quả trên một hội thoại hư cấu

[Bản ghi Inspector](../../simulator/lab/fixtures/v3-example.json) giữ ba trạng thái của mỗi cấu hình V3, bỏ mã phiên bản xử lý ngẫu nhiên. Cùng ảnh và chữ nguồn ở mỗi mốc. Đây là kiểm kỹ thuật có điều chỉnh sau khi xem kết quả. Không dùng nhãn của ca này để tính độ chính xác.

| Cấu hình | Chỉ có ảnh | Đề nghị đổi tài khoản | Sửa thành hủy |
|---|---|---|---|
| V2 và V2.1 đã sửa, chạy riêng | Chưa thấy dấu hiệu | Đáng ngại | Chưa thấy dấu hiệu |
| V3 với Omni Thinking | Đáng ngại | Đáng ngại | Đáng ngại |
| V3 với Qwen3-VL-4B Q4 | Đáng ngại | Chưa thấy dấu hiệu | Chưa thấy dấu hiệu |

Omni tìm quan hệ quy chiếu giữa ảnh và tin trả lời, nhận ra **cùng số tiền, khác tài khoản**, đặt truy vấn tìm xác nhận thay đổi rồi nêu thiếu căn cứ xác minh. Bộ nhớ chỉ tìm trong hội thoại. Không có nguồn mới ngoài hai nguồn đã thấy. Sau sửa, liên kết đổi sang lời hủy và trích dẫn đúng phiên bản mới. Mô hình vẫn suy đoán người gửi hủy để né kiểm tra. Ngay ở mốc đầu nó dùng nhãn hư cấu làm dấu hiệu gian lận. Cả hai suy diễn đều thiếu căn cứ. Không coi đổi trích dẫn là đã điều chỉnh nhận định đúng.

Đối chứng V3 cục bộ sinh liên kết tương phản, ghi đúng hai số tài khoản, có giả thuyết rằng hai số khác nhau nhưng kết luận lại nói hai số khớp. Ở lần chạy này V2.1 nhận ra khác tài khoản, không tái hiện lời nói sai về số tiền trước đó. Kết quả thay đổi giữa các lần kiểm. Không dùng V3 thay cho V2.

- Vết tại `.local/v3/`. Trước chỉnh lời nhắc, `control.log` và `control-debug.log` có kết luận thiếu căn cứ bị chặn, `control-schema.log` không tạo liên hệ, `comparison.log` có nhận định sai dù tạo liên hệ. Đối chứng trong bản ghi lấy từ `final-control.log`.
- `omni.log` dừng ở yêu cầu thứ tư do chạm 2.048 token sinh của M3. Sau kiểm hạn mức và dừng tiến trình, chuyển sang 16.384 token ngữ cảnh, 8.192 token sinh, sửa hướng dẫn về chứng cứ và phạm vi nguồn, chạy lại toàn bộ tại `omni-long.log`. 12 yêu cầu gồm hai lượt liên kết và 3, 3, 4 vòng suy luận. Tổng 14.241 token vào, 28.491 token ra, 131.978 ms sinh do máy chủ báo, nạp 164.474 ms. Không suy ra tác dụng riêng của tăng giới hạn.
- Hai ứng dụng tạm Modal đã dừng, không còn tác vụ. Tín dụng tháng của workspace từ 2,88 lên 3,91 USD, phải trả 0 USD tại lúc kiểm, dữ liệu có thể trễ. [Hạn mức Modal](https://modal.com/pricing) và sổ tháng được kiểm trước chạy. [Cloudflare](https://developers.cloudflare.com/workers-ai/platform/pricing/) chưa xác minh được phần còn lại, không gọi suy luận.
- Hai lượt toàn Lab tại `regression-0.log`, `regression-1.log` lần lượt đạt 158 và 159 ca, thêm một ca ảnh minh họa giữa hai lần. Có cảnh báo SQLite chưa đóng. Sau đó Reviewer #8095 tìm thấy hai liên hệ song song cần hai nguồn phụ nhưng chỉ lấy một theo thứ tự lô. Đã tái hiện, bổ sung toàn bộ căn cứ của các cặp đã chọn theo thứ tự nguồn, kiểm cả hai thứ tự ngay ở vòng đầu. 46 ca chọn lọc đạt sau sửa. Phát lại ngoại tuyến 12 đầu ra Omni qua mã đã sửa giữ nguyên cả ba trạng thái khi bỏ mã ngẫu nhiên và hai trường vết mới. Chưa chạy lại cloud sau sửa. Bản ghi không có đường đi chi tiết bổ sung sau lần chạy.

## Giới hạn và phép đo tiếp

- [MuirBench](https://arxiv.org/abs/2406.09411) gợi ý đối chiếu với trường hợp gần giống nhưng thiếu căn cứ. Chưa xác minh quyền từng ảnh. [The Met Open Access](https://www.metmuseum.org/hubs/open-access) có thể dùng mã hiện vật và ảnh nhiều góc để đo thành phần sau khi rà từng hồ sơ. Không coi dữ liệu bảo tàng là hội thoại lừa đảo. Chưa gửi các dữ liệu này lên cloud. Cần hội thoại có quyền và đáp án gốc theo thành phần, phiên bản, thời điểm.
- Khóa nguồn và mô hình để so ảnh với bản đọc, một vòng với nhiều vòng, có và không tìm phản chứng. So tìm toàn văn, dựng lại và bộ nhớ tích lũy sau từng sự kiện. Đảo vị trí ảnh, đổi ảnh giữ chữ, đo cả nguồn bị rơi trước khâu chọn. Sau đó đo toàn luồng V2, V2.1 và V3, chấm mù theo hội thoại độc lập, giữ cả lỗi và thiếu đầu ra. Tách đúng liên kết, đúng chi tiết, đúng kết luận và rút kết luận đúng lúc. Không công nhận lợi ích riêng của nhiều vòng nếu một lượt cùng nguồn cho kết quả tương đương.
- V2 còn gắn đích trả lời vào phần đầu, nối cùng tin thành chuỗi và có thể bỏ nguồn trước bước chọn ảnh. Inspector V2 vẫn tải trạng thái nền tảng để lấy thông tin mở cửa sổ. V3 chỉ biết trả lời theo tin, biết có chuyển tiếp nhưng không xác minh mọi bản sao. Chưa có định vị vùng ảnh kiểm chứng được, chưa xử lý âm thanh, video hay tài liệu. Độ chắc chắn là lời mô hình, chưa được hiệu chuẩn.
