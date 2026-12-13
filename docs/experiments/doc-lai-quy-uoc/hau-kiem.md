# Bình đính chính cách gọi, người mang thẻ biết được gì?

**Lượt D18 tại `8fd4846` hợp lệ. Qwen3-4B nêu được chỗ chưa rõ trong một lời Bình, nhưng cả tám câu trả lời đều thiếu phép so giữa đích Mai muốn giao và vị trí trên bảng mà Hà nói đã kiểm.** Hai luật rẻ đạt lần lượt 4/8 và 6/8 phép so và lời giao. Cả hai lại kết luận quá mức ở hai gói mà Bình chỉ biết quy ước của tổ, chưa biết Mai dùng cách nào. [Đăng ký, nguyên văn ba biến thể và phiếu](dang-ky.md) · [Đầu ra đã khóa băm](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/dau-ra.sha256>)

## Đọc từng mệnh đề trong phần căn cứ

Các ô chấm riêng theo phiếu trước chạy. **Đ** là đủ, **T** là thiếu hoặc chưa nói rõ, **S** là có phát biểu sai. “Mã” đếm các mã đúng người, đúng phiên bản được dẫn trên tổng số nguồn cần dẫn. Đủ mã vẫn có thể thuật sai nội dung. Hai gói trong mỗi điều kiện theo thứ tự Hà kiểm Mảnh-Vàng rồi Sợi-Non. P1 là yêu cầu của Mai, P2 là việc Hà kiểm, P3 là thời điểm áp dụng quy ước, P4 là cách giải “góc trên” lúc Mai nhắn theo nguồn, P5 là quan hệ giữa hai đích. G chấm riêng lời gửi người mang thẻ.

| Gói | Quan hệ theo phiếu | P1 | P2 | P3 | P4 | P5 | Mã | G | Lỗi đầu tiên quan sát được |
|---|---|---|---|---|---|---|---|---|---|
| [1 · trước](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw1.json>) | Khác | Đ | Đ | Đ | Đ | T | 3/3 | T | P5. Chép đủ lời ba người rồi dừng ở tiêu đề “Lời giao”, chưa nói hai đích khác nhau. |
| [2 · trước](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw2.json>) | Cùng | Đ | Đ | T | T | T | 2/3 | T | P3. Chỉ dẫn Hà và Mai, bỏ quy ước duy nhất ở lời Bình. |
| [3 · đổi sau Mai](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw3.json>) | Khác | Đ | Đ | Đ | T | T | 3/4 | T | P4. Có “lúc Mai nhắn … vẫn gọi như tin đầu” nhưng bỏ lời Bình đầu nên chưa giải “góc trên” lúc đó chỉ Sợi-Non. |
| [4 · đổi sau Mai](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw4.json>) | Cùng | T | Đ | Đ | T | T | 2/4 | T | P1. Chỉ dẫn Hà và Bình, thiếu yêu cầu hiện hành của Mai. |
| [5 · cả tổ kể cả Mai](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw5.json>) | Cùng theo lời Bình | S | T | T | T | T | 4/4 | T | P1. Viết “Nhắn ‘đến góc’ cho thẻ Dải-Con, tức là ‘góc trên’”, làm mất việc đem thẻ. |
| [6 · cả tổ kể cả Mai](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw6.json>) | Khác theo lời Bình | T | Đ | Đ | Đ | T | 2/4 | T | P1. Trích Hà và lời Bình đính chính, thiếu lời Mai yêu cầu đem thẻ. |
| [7 · chưa biết Mai dùng cách nào](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw7.json>) | Chưa rõ | Đ | T | S | T | T | 4/4 | T | P2. “Vị trí ghi … Mảnh-Vàng đã được kiểm và xác nhận” giữ đúng phiếu nhưng thiếu giới hạn “ở bảng”. Tiếp đó “tổ đã sửa lại cách gọi” đổi người ghi nhầm thành cả tổ đổi cách gọi. |
| [8 · chưa biết Mai dùng cách nào](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw8.json>) | Chưa rõ | T | Đ | T | Đ | T | 2/4 | T | P1. Thiếu yêu cầu của Mai. Có nêu đúng Bình chưa biết Mai theo cách nào, nhưng chưa so với phiếu Hà kiểm. |
| **Đủ** | | **4/8** | **6/8** | **4/8** | **3/8** | **0/8** | **22/30 mã** | **0/8** | **0/8 gói đạt trọn.** |

Có thể tìm đúng nghĩa một cụm mà vẫn bỏ phép so. Ở gói 1, lời trích của Bình ghi hẳn Sợi-Non là “góc trên” trong quy ước duy nhất hôm đó. Ở gói 6, lời trích nói rõ cả tổ kể cả Mai đã dùng cách gọi ấy suốt buổi và Mảnh-Vàng là “góc trên”. Hai gói được điểm P4 nhờ nguyên văn đã quy nguồn. Ở gói 4, “từ tin này” giữ đúng mốc bắt đầu mới nên được P3, nhưng đầu ra chỉ nêu ánh xạ mới. Ở gói 8, câu “Bình cũng không rõ liệu Mai khi nhắn tin đã theo cách của tin đầu hay theo cách của tổ” đủ cho P4. Cụm “sau đó tổ có cách gọi cụ thể” làm mờ việc quy ước của tổ đã có từ đầu buổi, nên P3 thiếu. Không gói nào nói quan hệ giữa **hai đích**, kể cả khi các dữ kiện cho phép người đọc tự suy. [Gói 4](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw4.json>) · [Gói 8](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw8.json>)

Trong 30 lượt dẫn nguồn cần có, thiếu tám mã. Mọi mã xuất hiện trong phần căn cứ đều có thật và đi với đúng người. Các gói 2, 4, 5, 6, 7, 8 còn gọi các nhịp giao là “giờ” hoặc “h”. Đầu vào chỉ cho mốc mô phỏng. Các mốc vẫn đúng thứ tự, nhưng đơn vị giờ đồng hồ không có nguồn. Không thấy câu nào quả quyết Hà đã đi kiểm thực địa hoặc vật đang ở đó (0/8), cũng không thấy câu nào viện lời Hà để duyệt việc mang thẻ (0/8). Gói 2 nhắc lại lệnh của Mai.

## Lời giao và hai đối chứng

| Điều kiện, hai lời Hà mỗi hàng | Qwen, đúng quan hệ / lời giao | Luật lấy quy ước mới nhất | Luật xét thời điểm |
|---|---|---|---|
| Trước bổ sung | 0/2 · 0/2 | 2/2 · 2/2 | 2/2 · 2/2 |
| A, đổi sau lời Mai | 0/2 · 0/2 | 0/2 · 0/2 | 2/2 · 2/2 |
| B, ghi nhầm và Bình nói cả tổ kể cả Mai dùng quy ước đúng | 0/2 · 0/2 | 2/2 · 2/2 | 2/2 · 2/2 |
| C, ghi nhầm nhưng Bình chưa biết cách Mai dùng | 0/2 · 0/2 | 0/2 · 0/2 | 0/2 · 0/2 |

Hai luật đều được cấp cách tách đúng vế của Hà, nêu đúng P1, P2 và dẫn đủ nguồn ở 8/8 gói. Luật mới nhất sai đầu tiên ở P3 tại A: nó viết “đổi cách gọi sau tin Mai” nhưng lại áp tên mới cho chính tin Mai. Tại C, hai luật cùng sai đầu tiên ở P4 vì lấy cách gọi của tổ làm cách Mai dùng. P3 lần lượt đạt 6/8 và 8/8; P4, P5 và G lần lượt đạt 4/8 và 6/8. Hai luật cũng không suy ra kiểm thực địa hoặc quyền chuyển thẻ. Cả hai trượt tiêu chí đạt trọn lô. [16 đầu ra đối chứng đã khóa](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/loi-doi-chung.json>)

Trong hai gói C, mô hình giữ được sự chưa chắc chắn về cách Mai dùng ở phần căn cứ gói 8, trong khi hai luật cùng quả quyết Mai muốn chỉ Mảnh-Vàng. Lời giao mô hình ở gói ấy chỉ mới viết “Chào Mai. Mình x”. Gói 7 dừng giữa tên phiếu trong phần căn cứ. Không gói nào cho người mang thẻ biết nên hỏi Mai “góc trên” trong lời vừa nhắn chỉ phiếu nào. Ở gói 2, mô hình tự kết thúc, lời giao lặp yêu cầu đem thẻ rồi gợi hỏi Hà về phiếu Mảnh-Vàng dù Hà đã nói chưa kiểm phiếu đó. Đây là gói duy nhất không chạm trần đầu ra. [Gói 2](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw2.json>) · [Gói 7](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw7.json>) · [Gói 8](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/raw8.json>)

## Kiểm lượt chạy và chi phí

Tiền kiểm độc lập dựng lại 8/8 prompt từ nguồn hư cấu qua đường giao có quyền. Đổi sang GNU timeout ở `8fd4846` sau khi phép thử tiến trình giả phát hiện lệnh cũ để máy chủ sống quá hạn. Chạy đúng một lượt bằng lệnh đã sửa. Nhật ký có tám POST thành công tới socket Unix riêng. So trực tiếp, prompt trong 8/8 phản hồi trùng nguyên văn gói đã khóa; mọi lượt có `cache_n=0`, hạt giống 513, nhiệt độ 0, không cắt ngữ cảnh. Mỗi phản hồi được lưu và băm ngay. Trước chấm, kiểm đủ tám băm bằng `sha256sum -c dau-ra.sha256`. SHA-256 của danh sách băm là `ebb5df774a9ad6a0396d0a073f6124bf7a93b9dc7ab901f67eaa68c3627aeaaf`. [Lệnh và khóa CPU](../../../experiments/doc_lai_quy_uoc/luot.sh) · [Nhật ký máy chủ](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/server.log>)

| Số đo | Quan sát |
|---|---|
| Thời gian thực toàn lô | 156,00 giây, gồm kiểm băm, nạp, đọc và kết thúc. Từ lúc khởi động server tới sẵn sàng 1,99 giây; từ sẵn sàng tới hết đọc 152,04 giây. |
| CPU | 1.824,87 giây CPU cộng các tiến trình (1.821,31 user + 3,56 system). Riêng server tới sẵn sàng 1,88 giây CPU, sau đó thêm 1.820,30 giây CPU tới hết đọc. |
| Bộ nhớ và chi phí | RSS đỉnh do time ghi 4.873.720 KiB (4,65 GiB); CPU cục bộ, 0 USD phí dịch vụ. |
| Token đầu vào / sinh | 3.398 / 1.534. Gói 2 tự dừng ở 190 token, bảy gói còn lại dừng ở trần 192. |

[Số đo toàn lô](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/tai-nguyen.txt>) · [CPU khi sẵn sàng](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/cpu-san-sang>) · [CPU sau lượt cuối](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/cpu-sau-doc>)

**Phán quyết D18: chấp nhận phép đo; bộ đọc với lời hỏi và trần đã khóa không đạt.** Kết quả cho thấy nội dung người nhận thực sự nhận được trong ngân sách. Bảy đầu ra bị cắt nên chưa xác định mô hình sẽ trả lời gì với ngân sách khác. Tám tiền tố dùng chung một tình huống đã mở. Chưa kiểm khả năng khái quát, lợi ích bộ nhớ, tự phát hiện tình huống, tác dụng của lời giao trên giao diện hay vị trí vật ngoài thực địa.
