# Ghi chú nguồn: cơ chế diễn ngôn, đồng tham chiếu và ngữ dụng

Tóm tắt: các nguồn cho cơ chế đạt L2, L5 và L6: lý thuyết biểu diễn diễn ngôn (khả tiếp cận), đồng tham chiếu theo xếp hạng tiền đề có lựa chọn "không có tiền đề", mô hình RSA cho hàm ý, và mô hình nền chung của khẳng định. Dùng cho [cơ chế hiểu ngữ nghĩa và suy luận](../topics/reasoning/understanding-and-inference-mechanisms.md). Đọc ngày 2026-12-07 qua công cụ đọc trang. Phần nguyên văn thường là khoảng 40.000 ký tự đầu của mỗi trang; phần sau chỉ có tóm tắt do công cụ sinh và **không** được dùng làm căn cứ, trừ khi ghi rõ.

## Đã đọc

- **SEP "Discourse Representation Theory"** (sửa lớn 11/07/2024). [Trang](https://plato.stanford.edu/entries/discourse-representation-theory/). Đọc nguyên văn §1–3 và một phần §4.
  - §3.1: cấu trúc biểu diễn diễn ngôn là biểu diễn mà người nghe dựng dần trong lúc diễn ngôn diễn ra, gồm tập thực thể diễn ngôn và các điều kiện.
  - §3.1: với "Pedro doesn't have a donkey", thực thể của cụm bất định bị giới hạn trong phạm vi phủ định, nên đại từ ở câu sau không trỏ tới được. Trong câu điều kiện, thực thể ở vế điều kiện khả tiếp cận với vế kết quả.
  - §4.2: đại từ phải được đồng nhất với một thực thể diễn ngôn khả tiếp cận. Tính khả tiếp cận suy ra từ ngữ nghĩa của ngôn ngữ biểu diễn, không phải quy định thêm.
  - Chưa đọc nguyên văn: §5 (thì, tiền giả định), §6 (SDRT, quan hệ tu từ), tên tác giả.
- **Lee, He, Lewis, Zettlemoyer, "End-to-end Neural Coreference Resolution"**, EMNLP 2017. [arXiv](https://arxiv.org/abs/1707.07045). Đọc nguyên văn §1–9.2.
  - §3: mỗi đoạn chọn tiền đề trong {ε, các đoạn trước}. ε dùng khi đoạn không phải lần nhắc thực thể, hoặc không đồng tham chiếu với đoạn nào trước.
  - §4: điểm của ε cố định bằng 0. Mô hình chọn tiền đề có điểm cao nhất nếu có điểm dương, và "kiêng" nếu mọi điểm đều âm.
  - §5: chỉ giữ một số đoạn có điểm lần nhắc cao nhất (cắt tỉa).
  - §8.1: CoNLL-2012, F1 trung bình 67,2 với một mô hình, 68,8 với ensemble.
  - §8.3: cho sẵn lần nhắc chuẩn làm F1 trên tập dev tăng 17,5 điểm.
  - Chưa kiểm nguyên văn §9.4 "Weaknesses". Tóm tắt của công cụ nêu liên kết nhầm do độ tương tự embedding và nhu cầu tri thức thế giới; chưa dùng làm căn cứ.
- **Scontras, Tessler, Franke, "Probabilistic language understanding: An introduction to the Rational Speech Act framework"**, chương 1 (sách trực tuyến, không ghi ngày sửa). [Trang](https://www.problang.org/chapters/01-introduction.html). Đọc toàn chương.
  - Người nghe theo nghĩa đen: `L0(s|u) ∝ [[u]](s)·P(s)`.
  - Người nói: `S1(u|s) ∝ exp(α·U(u;s))`, trong đó `U = log L0(s|u) − C(u)` và α > 0.
  - Người nghe ngữ dụng: `L1(s|u) ∝ S1(u|s)·P(s)`.
  - Người nghe suy luận về một người nói hợp tác. Tập phát ngôn cố định. Ví dụ là trò chơi tham chiếu ba vật của Frank và Goodman (2012); chi phí bằng nhau trong mã ví dụ.
  - Chương 1 không có ví dụ hàm ý thang độ ("some").
- **SEP "Assertion"** (sửa lớn 26/06/2025). [Trang](https://plato.stanford.edu/entries/assertion/). Đọc nguyên văn §1–3 và một phần §4.
  - §3.2: theo Stalnaker, khi một khẳng định được chấp nhận, nội dung của nó được thêm vào nền chung, mô hình hóa bằng tập ngữ cảnh. Điều được thêm chỉ cần được chấp nhận, không cần được tin.
  - Chưa đọc nguyên văn: mô hình cam kết của Brandom và MacFarlane, quy tắc rút lại (§5–6 theo tóm tắt của công cụ), "scorekeeping" của Lewis (theo tóm tắt, chỉ có trong danh mục tài liệu).

**Giới hạn chung.** Không nguồn nào xét hội thoại lừa đảo, tiếng Việt hay hội thoại đa phương thức. Lee chỉ xét văn bản tiếng Anh. RSA ở chương 1 là mô hình cho trò chơi nhỏ có tập phát ngôn đóng.
