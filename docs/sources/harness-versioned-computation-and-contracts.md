# Tiến độ, phép tính có phiên bản và hợp đồng thay thế năng lực

**Phạm vi đọc ngày 2026-12-07.** Bài gốc và bản tác giả. Xem [phân tích ứng dụng](../topics/harness/README.md) để phân biệt cơ chế gốc với đề xuất cho Safeguard.

## Dẫn xuất đổi theo đầu vào

- **McSherry, Murray, Isaacs và Isard, CIDR 2013, mục 3–4.** Differential computation biểu diễn một bộ sưu tập bằng các sai phân có trọng số tại những phiên bản có thứ tự bộ phận. Trạng thái tại một phiên bản bằng tổng sai phân của những phiên bản đứng trước hoặc bằng nó. Tách tiến độ cập nhật đầu vào khỏi vòng lặp giúp tái dùng công từ nhiều phiên bản tiền nhiệm. Các toán tử giữ hoặc tra lịch sử sai phân có chỉ mục để cập nhật kết quả. Bài cũng nêu việc gộp lịch sử khi tiến độ cho phép. Việc gộp này phục vụ biểu diễn trạng thái và chi phí, không xác nhận xóa dữ liệu trong mọi bản sao. [Differential Dataflow](https://www.cidrdb.org/cidr2013/Papers/CIDR13_Paper111.pdf).
- **Murray và cộng sự, SOSP 2013, mục 2.3 và 3.3.** Naiad theo dõi việc đang chờ theo cặp thời gian logic và vị trí trong đồ thị. Quan hệ có thể sinh thông điệp tiếp giúp xác định biên tiến độ và khi nào có thể báo đã xử lý một mốc. Bảo đảm dựa vào công việc mà hệ đang hạch toán và cách nguồn tiến mốc. [Naiad: A Timely Dataflow System](https://www.cl.cam.ac.uk/~ey204/teaching/ACS/R244_2021_2022/papers/murray_SOSP_2013.pdf).
- **Akidau và cộng sự, PVLDB 2015, mục 2–3 và ví dụ ở mục 3.** Bài tách thời gian sự kiện khỏi lúc hệ xử lý, dùng cửa sổ, trigger và các chế độ tích lũy hoặc rút lại kết quả để xử lý sự kiện đến muộn. Ví dụ watermark dựa trên ước lượng vẫn có dữ liệu đến sau mốc. Điều đó khác việc hạch toán tiến độ công việc nội bộ. [The Dataflow Model](https://www.vldb.org/pvldb/vol8/p1792-Akidau.pdf).
- **Akidau và cộng sự, PVLDB 2013, mục 4 và 5.** MillWheel giữ trạng thái theo khóa, ghi lại việc xử lý theo ranh giới nguyên tử, và dùng nhận diện bản ghi để chặn trùng trong phạm vi framework. Bài phân biệt bảo đảm này với tác động lên hệ ngoài. [MillWheel](https://www.vldb.org/pvldb/vol6/p1033-akidau.pdf).

**Suy luận cho Safeguard.** Dùng thay đổi có dấu để rà kết quả dẫn xuất xác định, giữ mốc tham chiếu để kiểm tương đương. Một phép rút quan hệ khỏi tập dùng được, việc xóa vật liệu lưu và việc cập nhật cảnh báo bên nền tảng có ba điều kiện hoàn tất riêng.

## Quyền và thay thế hành vi

- **Pang và cộng sự, USENIX ATC 2019, mục 2.2–2.4.** Zanzibar mô tả lỗi ghép nội dung mới với quyền cũ. Hệ gắn mã mốc với phiên bản nội dung để yêu cầu phép kiểm quyền dùng ảnh chụp đủ mới. Điều kiện nhất quán đó áp dụng cho phạm vi hệ của bài, không chứng minh một tác vụ đang chạy hoặc một thông báo tới nền tảng có thể bị thu hồi nguyên tử. [Zanzibar](https://www.usenix.org/system/files/atc19-pang.pdf).
- **Liskov và Wing, TOPLAS 1994, tóm tắt và mục 2–3.** Thay thế theo hành vi đòi thuộc tính đã hứa cho kiểu chung vẫn đúng khi đối tượng cụ thể được thay. Đặc tả bao gồm điều kiện gọi, kết quả và thuộc tính qua lịch sử trạng thái. Áp dụng cho năng lực là phép suy rộng: khớp dạng trường dữ liệu mới là bước đầu, còn phải xét ý nghĩa, lỗi, tác động phụ và các ràng buộc thời gian mà bên gọi dựa vào. [A Behavioral Notion of Subtyping](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf).

**Giới hạn.** Không đối chiếu số hiệu năng của các hệ nguồn với tải Safeguard. Chưa xác lập kiểu phiên bản, quy tắc nhất quán, phạm vi lưu hoặc kế hoạch thực nghiệm. Các cơ chế thu hồi dẫn xuất đã đọc ở đợt trước được dẫn lại tại [ghi chú duy trì phụ thuộc](incremental-maintenance-and-truth-maintenance.md).
