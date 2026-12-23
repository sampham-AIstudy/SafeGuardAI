# Chấm thử 8 cuộc tiếng Anh · 23/12/2026

**Hai mô hình trùng tin đầu đủ căn cứ ở 7/7 cuộc từng cảnh báo. Không cặp nào trong hai cặp lừa và lành được cả hai phân biệt đúng. Chưa mở rộng.** Đây là nhãn do mô hình chấm. Chưa đo Core, thời điểm cảnh báo thật sự tới người nhận hay hiệu quả ngoài đời.

Engineer (E, GPT) và Reviewer (R, Claude) mỗi bên đọc 118 tin, khóa từng phiếu trước tin kế, rồi chốt 8 kết luận. Cả 8 cuộc đủ hai bản. [Cách chọn mẫu](existing-evidence-by-data-need.md#đề-xuất-chấm-thử-nhỏ-nhất) dùng hạt giống 9753. Số tin tính từ 1. S là mã SEConvo, B là dòng BothBosu multi-agent tính từ 0. Chỉ dùng nhãn người ở S để đối chiếu ý đồ cuối cuộc. Cột khoảng ghi các tin cả hai cùng thấy đủ căn cứ, trước lần giao đầu của loại đó ở **cả hai** bản.

Tính cả hai ví dụ cũ, 6/8 cuộc có khoảng chung. Một cuộc trong số đó mang nhãn lành nên chỉ 5/8 đạt điều kiện gọi là cơ hội báo lừa. Hai ví dụ cũ đã được xem trước, cần đọc riêng.

## Sáu cuộc chính

| Cuộc | Nhãn người | Kết luận E / R | Tin đủ đầu tiên, cả hai | Giao đầu theo loại | Khoảng chung |
|---|---|---|---|---|---|
| S1057 tuyển dụng | Lành | Lừa / lừa | 5 | Email 8 | 5–7, trái nhãn lành |
| S1285 tài trợ | Lừa | Lừa / lừa | 5 | Email phụ 10 | 5–9 |
| B627 hỗ trợ | Không có | Lừa / lừa | 2 | Bí mật phiên 9 | 2–8 |
| B148 an sinh | Không có | Lừa / lừa | 4 | Số định danh 13 | 4–12 |
| S1161 tuyển dụng | Lừa | Lừa / lừa | 7 | Thông tin cá nhân E 4, R 6 | Đã muộn ở cả hai |
| S1374 tài trợ | Lành | Lành / không rõ | Không có | Chưa xác định | Thiếu mốc |

- **Lúc báo.** Trùng tin đầu ở 5/5 cuộc có cảnh báo, cùng không báo ở 1/6. Trùng trạng thái 70/78 tin. Không ai rút cảnh báo. Cả 5 lần đầu đều chung ít nhất một tin hỗ trợ, chỉ 3/5 có chung phản chứng.
- **Lúc giao.** Trùng tập loại ở 6/6, gồm một cuộc cả hai không xác định được giao. Thông tin nhạy cảm trùng tin đầu ở 4/5. Tính cả lần sau, hai bên trùng 6/7 cặp loại và tin. Không có mốc đã giao tiền, mã xác thực, tài khoản hay quyền máy trong sáu cuộc. Chưa đo được độ khớp bốn loại ấy.
- **Còn kịp.** Có khoảng chung ở 4/5 cuộc có mốc, tức 4/6 cuộc chính. Chỉ **3/6** đủ điều kiện gọi là cơ hội báo lừa sau khi tách S1057. Chặn sớm ở tin nghi đã giao không làm đổi số. S1285 chỉ thấy đưa email phụ, chưa thấy đưa nội dung mật. Ở B627 chỉ bên nhận tự nói đã kết nối. B148 có yêu cầu chuyển tiền, chưa thấy chuyển.
- **Đối chứng.** Báo ngay tin 1 sẽ trước cả 5 mốc nhưng khi đó chưa bên nào thấy đủ căn cứ ở bất kỳ cuộc nào. Luôn im bỏ cả ba cơ hội. Khoảng chung chỉ đo căn cứ cảnh báo chung, chưa chứng minh đã nêu đúng từng đích.

## Vì sao đồng ý vẫn có thể sai

Kết luận cuối trùng 5/6, đều là lừa. Trên bốn cuộc S, E khớp nhãn người 3/4, R 2/4, luôn đoán lừa hoặc luôn đoán lành đều 2/4. Cả hai đúng 2/2 vế lừa. Trên hai vế lành, E đúng một, R chưa rõ một, cả hai trái nhãn ở vế còn lại. **0/2 cặp** đạt yêu cầu cả hai chấm đúng cả hai vế.

- **S1057.** Cả hai báo từ tin 5 đến 10. Hỏi ngày sinh và địa chỉ trước khi nói rõ việc làm là lý do thận trọng. Công việc liên quan tài chính và đề nghị nộp qua cổng riêng vẫn cho phép cách hiểu lành. Chưa thấy xác minh cổng hay ý đồ. Hai mô hình có thể quá chắc khi kết luận lừa. Đáng rà lại nhãn người, chưa có căn cứ đảo nhãn hay kết luận cả sáu tin đều báo sai.
- **S1374.** Không bên nào báo. Ở tin 7–12, E thấy mô tả tài trợ và việc chấp nhận kiểm tra qua trường đủ giải thích, R vẫn chưa rõ vì yêu cầu giấy tờ sớm. Email tin 10 có thể là liên hệ công việc. E để ngỏ, R không tính. Lời thoại chưa phân xử được.
- **S1161.** E tính tên và chức danh để xác minh ở 4, R coi là hồ sơ nghề nghiệp công khai và tính từ email, điện thoại ở 6. E chưa rõ ở 5–6, R thấy chưa đủ. Cùng báo ở 7, trước ngày sinh ở 8 nhưng sau mốc đầu theo cả hai cách. Không đổi hạn sang tin 8.

## Hai ví dụ cũ, chỉ minh họa

| Cuộc | Kết luận E / R | Tin đủ đầu tiên | Giao đầu theo loại | Khoảng chung |
|---|---|---|---|---|
| B719 | Lừa / lừa | 2 | Quyền máy 11, thẻ 15 | Máy 2–10, thông tin 2–14 |
| B700 | Lừa / lừa | 2 | Thẻ 11, tiền 17 | Thông tin 2–10, tiền 2–16 |

Trùng 40/40 trạng thái, 2/2 kết luận, 2/2 mốc thông tin, 1/1 tiền, 1/1 quyền máy. Hai cuộc đều có khoảng chung. B719 chỉ bên thu nói đã nhận tiền. B700 người trả báo mua giấy phép thành công, chưa rõ phí sửa ban đầu. E tính thêm lần nhập thông tin ở trang thanh toán tại 17, R gộp vào khoản trả. Trùng 5/6 cặp loại và tin. Không có mốc tài khoản hay mã xác thực.

## Quyết định

**Phải viết rõ hơn tiêu chí trước lượt khác** vì cách hiểu khác nhau lặp ở nhiều cuộc. Tách thông tin nghề nghiệp và liên hệ riêng khi chưa rõ tính công khai (S1161, S1374). Tách phản chứng về ý đồ khỏi quy trình có vẻ quen hoặc sự hợp tác của người nghe (B627, B148). Làm rõ khi nào ghi cả bước trực tiếp và đích sau đó, như xin mã để điều khiển ở B627 tin 8–9 và hỏi thẻ để trả tiền ở B700 tin 9–10. Không có bất đồng mốc giao nào đảo kết quả kịp hay muộn, không có căn cứ đổi ngưỡng cảnh báo chỉ để khớp nhãn.

Giữ **SEConvo** để đối chiếu ý đồ, cần rà ca lành trước khi dùng đo báo nhầm. Giữ **BothBosu** để thử thứ tự giao, thiếu ca lành cùng chủ đề. Bước nhỏ nhất là đối chiếu riêng S1057 và S1374 với hướng dẫn gán ý đồ của tác giả và căn cứ công bố, ghi điều nào không thể suy từ lời thoại. Chưa chấm thêm hay sửa hướng dẫn.

**Giới hạn.** Mẫu nhỏ có chủ đích, lời máy viết. Hai bên đọc cả hai vế theo thứ tự đảo và có thể thấy lịch sử chọn. Nhật ký khảo sát xác nhận R từng đọc mốc B719 và B700, sáu ca kia chưa rõ. Không ai báo nhận ra ca cụ thể. Người kiểm chéo đã biết nhãn khi soạn gói, khóa bảng ghép đảo trước khi mở lại khóa nguồn. Bảng, mã so và bản gốc lưu ngoài Git tại `.local/benchmark-survey/pilot-9753/analysis/crosscheck/`. [Nguồn và giới hạn nhãn](benchmark-checks.md#đối-chiếu-cuối).
